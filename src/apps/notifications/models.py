from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Notification(models.Model):
    """Notification d'un membre (élève, enseignant ou admin), affichée sous la cloche de la barre du haut.

    - « comment » : nouveau commentaire sur un contenu avec lequel il a interagi (voir services.py) ;
    - « reply » : réponse à l'un de ses commentaires ;
    - « report » : son signalement d'erreur a été traité, avec la réponse de l'administrateur (`message`).
    - « quiz » (13/10/2026) : le quiz d'un chapitre de son niveau vient d'être mis en ligne (skilliq/annonces.py).
    - « copie » (15/10/2026) : son professeur a publié sa copie corrigée (apps/copies).
    - « message » (21/10/2026) : message de l'équipe Fidni (equipe.py), lu en entier dans l'onglet Messages du profil.
    - Espace Discussions (08/11/2026, apps/discussions/services.py), cible « discussion:<id> », `comment_id` = la
      réponse : « discussion » (nouvelle discussion où il peut aider), « reponse » (réponse dans une discussion qu'il
      suit), « mention » (il est cité avec @pseudo).
    - Communauté (09/11/2026, apps/communaute/services.py) : « abonne » (nouvel abonné), « demande » (demande
      d'abonnement à valider), « accepte » (sa demande a été acceptée), « badge » (palier de badge gagné).
    - Entre amis (04/12/2026, apps/messagerie/amis.py) : « envoi » (un ami lui envoie un contenu ou une question),
      « defi_ami » (un ami le défie), « releve » (un ami a fini un défi commun), « salle » (invitation à faire un
      sujet ensemble, « Avec des amis »).
    Tant qu'il ne l'a pas lue, les nouveaux commentaires du même contenu s'ajoutent à la même notification
    (`count`) au lieu d'en créer une par commentaire.
    """
    KIND_COMMENT = 'comment'
    KIND_REPLY = 'reply'
    KIND_REPORT = 'report'
    KIND_QUIZ = 'quiz'
    KIND_COPIE = 'copie'
    KIND_MESSAGE = 'message'
    KIND_DISCUSSION = 'discussion'
    KIND_REPONSE = 'reponse'
    KIND_MENTION = 'mention'
    KIND_ABONNE = 'abonne'
    KIND_DEMANDE = 'demande'
    KIND_ACCEPTE = 'accepte'
    KIND_BADGE = 'badge'
    KIND_ENVOI = 'envoi'
    KIND_DEFI_AMI = 'defi_ami'
    KIND_RELEVE = 'releve'
    KIND_SALLE = 'salle'
    KIND_CHOICES = [(KIND_COMMENT, 'Nouveau commentaire'), (KIND_REPLY, 'Réponse à son commentaire'),
                    (KIND_REPORT, 'Signalement traité'), (KIND_QUIZ, 'Nouveau quiz de chapitre'),
                    (KIND_COPIE, 'Copie corrigée'), (KIND_MESSAGE, 'Message de l’équipe'),
                    (KIND_DISCUSSION, 'Nouvelle discussion'), (KIND_REPONSE, 'Réponse dans une discussion suivie'),
                    (KIND_MENTION, 'Mention dans une discussion'), (KIND_ABONNE, 'Nouvel abonné'),
                    (KIND_DEMANDE, 'Demande d’abonnement'), (KIND_ACCEPTE, 'Demande d’abonnement acceptée'),
                    (KIND_BADGE, 'Badge gagné'), (KIND_ENVOI, 'Envoyé par un ami'),
                    (KIND_DEFI_AMI, 'Défi d’un ami'), (KIND_RELEVE, 'Défi relevé par un ami'),
                    (KIND_SALLE, 'Invitation à faire un sujet ensemble')]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    # Contenu commenté, pour regrouper : « content:12 », « concours-exam:3 », « concours-tip:5 ».
    target = models.CharField(max_length=40)
    title = models.CharField(max_length=200)
    link = models.CharField(max_length=200, help_text='Adresse de la page sur le site')
    comment_id = models.PositiveIntegerField(null=True, blank=True, help_text='Dernier commentaire regroupé')
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='+')
    excerpt = models.CharField(max_length=200, blank=True)
    # Texte complet (réponse à un signalement) ; `excerpt` n'en garde que le début.
    message = models.TextField(blank=True, default='')
    count = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(default=timezone.now)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = 'notifications'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['recipient', 'read_at'], name='notif_recipient_read'),
            models.Index(fields=['recipient', '-updated_at'], name='notif_recipient_recent'),
            models.Index(fields=['target'], name='notif_target'),
        ]

    def __str__(self):
        return f'{self.recipient_id} · {self.kind} · {self.target} ×{self.count}'
