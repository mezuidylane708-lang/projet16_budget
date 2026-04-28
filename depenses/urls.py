from django.urls import path
from . import views

urlpatterns = [
    # Accueil
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Auth
    path('auth/login/', views.connexion, name='connexion'),
    path('auth/inscription/', views.inscription, name='inscription'),
    path('auth/logout/', views.deconnexion, name='deconnexion'),

    # Dépenses
    path('depenses/', views.liste_depenses, name='liste_depenses'),
    path('depenses/ajouter/', views.ajouter_depense, name='ajouter_depense'),
    path('depenses/<int:pk>/modifier/', views.modifier_depense, name='modifier_depense'),
    path('depenses/<int:pk>/supprimer/', views.supprimer_depense, name='supprimer_depense'),
    path('depenses/export-csv/', views.export_csv, name='export_csv'),

    # Catégories
    path('categories/', views.liste_categories, name='liste_categories'),
    path('categories/ajouter/', views.ajouter_categorie, name='ajouter_categorie'),
    path('categories/<int:pk>/modifier/', views.modifier_categorie, name='modifier_categorie'),
    path('categories/<int:pk>/supprimer/', views.supprimer_categorie, name='supprimer_categorie'),

    # Budget Global
    path('budget/', views.budget_global, name='budget_global'),
    path('budget/definir/', views.definir_budget, name='definir_budget'),
    path('budget/<int:pk>/modifier/', views.modifier_budget, name='modifier_budget'),
    path('budget/<int:pk>/supprimer/', views.supprimer_budget, name='supprimer_budget'),
]