from django.contrib import admin
from .models import Depense, Categorie, BudgetGlobal

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'couleur', 'icone', 'utilisateur']

@admin.register(Depense)
class DepenseAdmin(admin.ModelAdmin):
    list_display = ['description', 'montant', 'categorie', 'date']

@admin.register(BudgetGlobal)
class BudgetGlobalAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'montant_global', 'mois', 'annee']