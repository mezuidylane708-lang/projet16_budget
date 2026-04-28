from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Depense, Categorie, BudgetGlobal
import datetime


class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")
    first_name = forms.CharField(max_length=50, label="Prénom")
    last_name = forms.CharField(max_length=50, label="Nom")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name',
                  'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class ConnexionForm(AuthenticationForm):
    username = forms.CharField(label="Nom d'utilisateur")
    password = forms.CharField(
        label="Mot de passe", widget=forms.PasswordInput)


class DepenseForm(forms.ModelForm):
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Date",
        initial=datetime.date.today
    )

    class Meta:
        model = Depense
        fields = ['categorie', 'montant', 'description', 'date']
        labels = {
            'montant': 'Montant (FCFA)',
            'description': 'Description',
            'categorie': 'Catégorie',
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['categorie'].queryset = \
                Categorie.objects.filter(utilisateur=user)


class CategorieForm(forms.ModelForm):
    couleur = forms.CharField(
        widget=forms.TextInput(attrs={'type': 'color'}),
        label="Couleur"
    )

    class Meta:
        model = Categorie
        fields = ['nom', 'couleur', 'icone']
        labels = {
            'nom': 'Nom de la catégorie',
            'icone': 'Icône',
        }


class BudgetGlobalForm(forms.Form):
    MOIS_CHOICES = [
        (1, 'Janvier'), (2, 'Février'), (3, 'Mars'),
        (4, 'Avril'), (5, 'Mai'), (6, 'Juin'),
        (7, 'Juillet'), (8, 'Août'), (9, 'Septembre'),
        (10, 'Octobre'), (11, 'Novembre'), (12, 'Décembre'),
    ]
    montant_global = forms.DecimalField(
        label="Budget global du mois (FCFA)",
        max_digits=10,
        decimal_places=2,
        min_value=0
    )
    mois = forms.ChoiceField(
        choices=MOIS_CHOICES,
        label="Mois"
    )
    annee = forms.IntegerField(
        label="Année",
        initial=datetime.date.today().year
    )