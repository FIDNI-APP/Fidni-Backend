from django.urls import path

from . import amis, views

urlpatterns = [
    # Entre amis, sans messagerie (04/12/2026) : envoyer, défier (amis.py).
    path('amis/envoyer/', amis.envoyer_vue, name='amis-envoyer'),
    path('amis/defis/', amis.defis_vue, name='amis-defis'),
    path('messagerie/conversations/', views.conversations, name='messagerie-conversations'),
    path('messagerie/conversations/<int:pk>/', views.conversation, name='messagerie-conversation'),
    path('messagerie/conversations/<int:pk>/messages/', views.messages, name='messagerie-messages'),
    path('messagerie/conversations/<int:pk>/lu/', views.lu, name='messagerie-lu'),
    path('messagerie/conversations/<int:pk>/membres/', views.membres, name='messagerie-membres'),
    path('messagerie/conversations/<int:pk>/quitter/', views.quitter, name='messagerie-quitter'),
    path('messagerie/conversations/<int:pk>/inviter/', views.inviter, name='messagerie-inviter'),
    path('messagerie/conversations/<int:pk>/fichier/', views.fichier, name='messagerie-fichier'),
    path('messagerie/conversations/<int:pk>/partager/', views.partager, name='messagerie-partager'),
    path('messagerie/conversations/<int:pk>/defi/', views.lancer_defi, name='messagerie-defi'),
    path('messagerie/conversations/<int:pk>/resultat/', views.partager_resultat, name='messagerie-resultat'),
    path('messagerie/conversations/<int:pk>/minuteur/', views.minuteur, name='messagerie-minuteur'),
    path('messagerie/messages/<int:pk>/', views.message, name='messagerie-message'),
    path('messagerie/messages/<int:pk>/reaction/', views.reaction, name='messagerie-reaction'),
    path('messagerie/messages/<int:pk>/defi/', views.resultats_defi, name='messagerie-defi-resultats'),
    path('messagerie/messages/<int:pk>/liste/', views.liste_recue, name='messagerie-liste'),
    path('messagerie/messages/<int:pk>/liste/ajouter/', views.ajouter_liste, name='messagerie-liste-ajouter'),
    path('messagerie/fichiers/<int:pk>/', views.fichier_message, name='messagerie-fichier-message'),
    path('messagerie/mes-resultats/', views.mes_resultats, name='messagerie-mes-resultats'),
    path('messagerie/messages/<int:pk>/signaler/', views.signaler, name='messagerie-signaler'),
    path('messagerie/non-lus/', views.non_lus, name='messagerie-non-lus'),
    path('messagerie/contacts/', views.contacts, name='messagerie-contacts'),
    path('messagerie/avec/<str:username>/', views.avec, name='messagerie-avec'),
    path('messagerie/ticket/', views.ticket, name='messagerie-ticket'),
    path('messagerie/ice/', views.ice, name='messagerie-ice'),
    path('messagerie/signalements/', views.signalements, name='messagerie-signalements'),
    path('messagerie/signalements/<int:pk>/traiter/', views.traiter_signalement, name='messagerie-traiter'),
]
