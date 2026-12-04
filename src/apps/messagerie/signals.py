"""Un blocage fait quitter au membre bloqué les groupes qu'il partage avec celui qui l'a bloqué (regles.py) ; la fin
d'un défi du jour ou d'un quiz prévient les autres participants des défis entre amis (amis.py)."""
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.communaute.models import Blocage


@receiver(post_save, sender=Blocage)
def blocage_quitte_groupes(sender, instance, created, **kwargs):
    if not created:
        return
    from . import services
    from .models import Conversation, Participant
    communs = (Participant.objects.filter(user_id=instance.auteur_id, parti_le__isnull=True,
                                          conversation__type=Conversation.GROUPE)
               .values_list('conversation_id', flat=True))
    for conv in Conversation.objects.filter(id__in=list(communs), participants__user_id=instance.bloque_id,
                                            participants__parti_le__isnull=True).distinct():
        services.quitter(conv, instance.bloque)


@receiver(post_delete, sender='messagerie.Message')
def message_efface_fichier(sender, instance, **kwargs):
    """Photo ou note vocale effacée avec son message (purge des 12 mois, conversation supprimée, compte supprimé)."""
    from . import fichiers
    fichiers.effacer((instance.donnees or {}).get('fichier'))


# ── Défis entre amis (amis.py) : prévenir les autres quand un participant a fini ─────────────────────────────────

def _defi_fini(user_id, genre, cle):
    from .amis import annoncer_fin
    annoncer_fin(user_id, genre, cle)


@receiver(post_save, sender='defis.TentativeDefi')
def defi_du_jour_fini(sender, instance, **kwargs):
    from apps.communaute.services import later
    if instance.statut != 'en_cours':
        later(_defi_fini, instance.user_id, 'jour', instance.defi.date.isoformat())


@receiver(post_save, sender='skilliq.SkillAssessment')
def quiz_fini(sender, instance, **kwargs):
    from apps.communaute.services import later
    if instance.completed_at:
        later(_defi_fini, instance.user_id, 'quiz',
              (instance.chapter_id, instance.class_level_id, getattr(instance, 'type', None) or 'cours'))
