from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Categorie(models.Model):
    ICONES = [
        ('bi-cart', 'Alimentation'),
        ('bi-house', 'Logement'),
        ('bi-car-front', 'Transport'),
        ('bi-heart-pulse', 'Santé'),
        ('bi-mortarboard', 'Éducation'),
        ('bi-film', 'Loisirs'),
        ('bi-phone', 'Téléphonie'),
        ('bi-lightning', 'Électricité/Eau'),
    ]
    nom = models.CharField(max_length=100)
    couleur = models.CharField(max_length=7, default='#3B82F6')
    icone = models.CharField(max_length=50, choices=ICONES,
                             default='bi-cart')
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE,
                                    related_name='categories')

    def __str__(self):
        return self.nom


class BudgetGlobal(models.Model):
    """Budget mensuel global pour toutes les catégories"""
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE,
                                    related_name='budgets_globaux')
    montant_global = models.DecimalField(max_digits=10, decimal_places=2)
    mois = models.IntegerField()
    annee = models.IntegerField()

    class Meta:
        unique_together = ['utilisateur', 'mois', 'annee']
        ordering = ['-annee', '-mois']

    def __str__(self):
        return f"Budget {self.mois}/{self.annee} — {self.montant_global} FCFA"

    @property
    def montant_consomme(self):
        return Depense.objects.filter(
            utilisateur=self.utilisateur,
            date__month=self.mois,
            date__year=self.annee
        ).aggregate(
            total=models.Sum('montant'))['total'] or 0

    @property
    def montant_restant(self):
        return self.montant_global - self.montant_consomme

    @property
    def pourcentage_consomme(self):
        if self.montant_global == 0:
            return 0
        pct = (self.montant_consomme / self.montant_global) * 100
        return min(round(float(pct), 1), 100)

    @property
    def statut(self):
        pct = self.pourcentage_consomme
        if pct >= 100:
            return 'danger'
        elif pct >= 75:
            return 'warning'
        return 'success'


class Depense(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE,
                                    related_name='depenses')
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE,
                                  related_name='depenses')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.description} — {self.montant} FCFA"