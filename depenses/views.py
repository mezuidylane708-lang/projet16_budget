from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.utils import timezone

from .models import Depense, Categorie, BudgetGlobal
from .forms import (
    InscriptionForm, ConnexionForm, DepenseForm,
    CategorieForm, BudgetGlobalForm
)

import csv
import json


# ─── AUTH ───────────────────────────────

def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            _creer_categories_defaut(user)
            login(request, user)
            messages.success(request, "Compte créé avec succès !")
            return redirect('dashboard')
    else:
        form = InscriptionForm()
    return render(request, 'auth/inscription.html', {'form': form})


def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Bienvenue {user.username} !")
            return redirect('dashboard')
        else:
            messages.error(request, "Identifiants incorrects.")
    else:
        form = ConnexionForm()
    return render(request, 'auth/connexion.html', {'form': form})


def deconnexion(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('connexion')


def _creer_categories_defaut(user):
    categories = [
        ('Alimentation', '#EF4444', 'bi-cart'),
        ('Logement', '#3B82F6', 'bi-house'),
        ('Transport', '#F59E0B', 'bi-car-front'),
        ('Santé', '#10B981', 'bi-heart-pulse'),
        ('Éducation', '#6366F1', 'bi-mortarboard'),
        ('Loisirs', '#EC4899', 'bi-film'),
        ('Téléphonie', '#14B8A6', 'bi-phone'),
        ('Électricité/Eau', '#F97316', 'bi-lightning'),
    ]
    for nom, couleur, icone in categories:
        Categorie.objects.get_or_create(
            nom=nom, utilisateur=user,
            defaults={'couleur': couleur, 'icone': icone}
        )


# ─── DASHBOARD ──────────────────────────

@login_required
def dashboard(request):
    now = timezone.now()
    mois = int(request.GET.get('mois', now.month))
    annee = int(request.GET.get('annee', now.year))

    depenses_mois = Depense.objects.filter(
        utilisateur=request.user,
        date__month=mois, date__year=annee
    )
    total_mois = depenses_mois.aggregate(
        t=Sum('montant'))['t'] or 0

    # Budget global du mois
    budget = BudgetGlobal.objects.filter(
        utilisateur=request.user,
        mois=mois, annee=annee
    ).first()

    # Dépenses par catégorie pour graphique
    par_categorie = depenses_mois.values(
        'categorie__nom', 'categorie__couleur'
    ).annotate(total=Sum('montant')).order_by('-total')

    dernieres_depenses = Depense.objects.filter(
        utilisateur=request.user
    ).select_related('categorie')[:5]

    labels_cat = [i['categorie__nom'] for i in par_categorie]
    data_cat = [float(i['total']) for i in par_categorie]
    colors_cat = [i['categorie__couleur'] for i in par_categorie]

    context = {
        'mois': mois,
        'annee': annee,
        'total_mois': total_mois,
        'nb_depenses': depenses_mois.count(),
        'budget': budget,
        'dernieres_depenses': dernieres_depenses,
        'labels_cat': json.dumps(labels_cat),
        'data_cat': json.dumps(data_cat),
        'colors_cat': json.dumps(colors_cat),
        'nb_categories': Categorie.objects.filter(
            utilisateur=request.user).count(),
    }
    return render(request, 'depenses/dashboard.html', context)


# ─── DÉPENSES ───────────────────────────

@login_required
def liste_depenses(request):
    qs = Depense.objects.filter(
        utilisateur=request.user
    ).select_related('categorie')
    recherche = request.GET.get('recherche', '')
    if recherche:
        qs = qs.filter(description__icontains=recherche)
    total = qs.aggregate(t=Sum('montant'))['t'] or 0
    paginator = Paginator(qs, 10)
    page = request.GET.get('page', 1)
    depenses = paginator.get_page(page)
    return render(request, 'depenses/liste_depenses.html', {
        'depenses': depenses,
        'total': total,
        'recherche': recherche,
    })


@login_required
def ajouter_depense(request):
    if request.method == 'POST':
        form = DepenseForm(user=request.user, data=request.POST)
        if form.is_valid():
            depense = form.save(commit=False)
            depense.utilisateur = request.user
            depense.save()
            messages.success(request, "Dépense ajoutée !")
            return redirect('liste_depenses')
    else:
        form = DepenseForm(user=request.user)
    return render(request, 'depenses/form_depense.html', {
        'form': form, 'titre': 'Nouvelle dépense', 'action': 'Ajouter'
    })


@login_required
def modifier_depense(request, pk):
    depense = get_object_or_404(
        Depense, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = DepenseForm(
            user=request.user, data=request.POST, instance=depense)
        if form.is_valid():
            form.save()
            messages.success(request, "Dépense modifiée !")
            return redirect('liste_depenses')
    else:
        form = DepenseForm(user=request.user, instance=depense)
    return render(request, 'depenses/form_depense.html', {
        'form': form, 'titre': 'Modifier', 'action': 'Enregistrer'
    })


@login_required
def supprimer_depense(request, pk):
    depense = get_object_or_404(
        Depense, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        depense.delete()
        messages.success(request, "Dépense supprimée !")
        return redirect('liste_depenses')
    return render(request, 'depenses/confirmer_suppression.html', {
        'objet': depense, 'type': 'dépense'
    })


# ─── CATÉGORIES ─────────────────────────

@login_required
def liste_categories(request):
    categories = Categorie.objects.filter(utilisateur=request.user)
    return render(request, 'depenses/liste_categories.html', {
        'categories': categories
    })


@login_required
def ajouter_categorie(request):
    if request.method == 'POST':
        form = CategorieForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.utilisateur = request.user
            cat.save()
            messages.success(request, "Catégorie créée !")
            return redirect('liste_categories')
    else:
        form = CategorieForm()
    return render(request, 'depenses/form_categorie.html', {
        'form': form, 'titre': 'Nouvelle catégorie', 'action': 'Créer'
    })


@login_required
def modifier_categorie(request, pk):
    cat = get_object_or_404(
        Categorie, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = CategorieForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie modifiée !")
            return redirect('liste_categories')
    else:
        form = CategorieForm(instance=cat)
    return render(request, 'depenses/form_categorie.html', {
        'form': form, 'titre': 'Modifier', 'action': 'Enregistrer'
    })


@login_required
def supprimer_categorie(request, pk):
    cat = get_object_or_404(
        Categorie, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        cat.delete()
        messages.success(request, "Catégorie supprimée !")
        return redirect('liste_categories')
    return render(request, 'depenses/confirmer_suppression.html', {
        'objet': cat, 'type': 'catégorie'
    })


# ─── BUDGET GLOBAL ──────────────────────

@login_required
def budget_global(request):
    now = timezone.now()
    mois = int(request.GET.get('mois', now.month))
    annee = int(request.GET.get('annee', now.year))
    budget = BudgetGlobal.objects.filter(
        utilisateur=request.user,
        mois=mois, annee=annee
    ).first()
    return render(request, 'depenses/budget_global.html', {
        'budget': budget, 'mois': mois, 'annee': annee
    })


@login_required
def definir_budget(request):
    if request.method == 'POST':
        form = BudgetGlobalForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.utilisateur = request.user
            # Vérifier si un budget existe déjà ce mois
            existant = BudgetGlobal.objects.filter(
                utilisateur=request.user,
                mois=budget.mois,
                annee=budget.annee
            ).first()
            if existant:
                existant.montant_global = budget.montant_global
                existant.save()
                messages.success(request, "Budget mis à jour !")
            else:
                budget.save()
                messages.success(request, "Budget défini !")
            return redirect('budget_global')
    else:
        form = BudgetGlobalForm()
    return render(request, 'depenses/form_budget_global.html', {
        'form': form, 'titre': 'Définir le budget du mois',
        'action': 'Enregistrer'
    })


@login_required
def modifier_budget(request, pk):
    budget = get_object_or_404(
        BudgetGlobal, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = BudgetGlobalForm(request.POST, instance=budget)
        if form.is_valid():
            form.save()
            messages.success(request, "Budget modifié !")
            return redirect('budget_global')
    else:
        form = BudgetGlobalForm(instance=budget)
    return render(request, 'depenses/form_budget_global.html', {
        'form': form, 'titre': 'Modifier le budget',
        'action': 'Enregistrer'
    })


@login_required
def supprimer_budget(request, pk):
    budget = get_object_or_404(
        BudgetGlobal, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        budget.delete()
        messages.success(request, "Budget supprimé !")
        return redirect('budget_global')
    return render(request, 'depenses/confirmer_suppression.html', {
        'objet': budget, 'type': 'budget'
    })


# ─── EXPORT CSV ─────────────────────────

@login_required
def export_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = \
        'attachment; filename="depenses.csv"'
    response.write('\ufeff')
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Date', 'Description', 'Catégorie', 'Montant'])
    for dep in Depense.objects.filter(
            utilisateur=request.user).select_related('categorie'):
        writer.writerow([
            dep.date, dep.description,
            dep.categorie.nom, dep.montant
        ])
    return response