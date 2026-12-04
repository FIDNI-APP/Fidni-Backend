"""Entre amis, sans messagerie (04/12/2026, Natsu : « pas besoin de messagerie réelle ni d'appels vidéo, WhatsApp et
Instagram font mieux »). Il reste trois gestes, tous entre **abonnés mutuels** (regles.peut_ecrire) et tous annoncés
par une notification de la cloche, sans conversation à lire :

- **Envoyer à un ami** un contenu ou une question précise : notification « envoi » qui mène au contenu, à la
  question (ancre). La carte (titre, numéro de la question) est construite par le serveur (partages.carte).
- **Défier des amis** sur le défi du jour ou le quiz d'un chapitre : un `DefiAmis`, notification « defi_ami » vers
  Membres › Défis, où chacun voit où en sont les autres (détail caché tant qu'on n'a pas fini soi-même). Quand un
  participant finit, les autres reçoivent « releve » (une fois par personne, signals.py).
- **Avec des amis** sur un sujet : la salle de travail (groupe lié au contenu, views._creer) ; les invités reçoivent
  « salle », qui ouvre le sujet avec la salle.
"""
from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Q
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from apps.discussions.presenters import author
from apps.notifications.models import Notification

from . import partages, regles
from .models import DefiAmis
from .services import Refus, membres_par_noms

AMIS_MAX = 5              # destinataires d'un envoi ou d'un défi
ENVOIS_PAR_JOUR = 40      # notifications « envoi » qu'un membre peut faire partir en 24 h
DEFIS_PAR_JOUR = 10
DEFIS_LISTE_JOURS = 30


class AmisThrottle(UserRateThrottle):
    scope = 'messagerie'


def _refus(e):
    return Response({'detail': e.message, 'code': e.code}, status=e.status)


def amis_choisis(user, noms):
    """Les membres choisis, tous abonnés mutuels de `user` (sinon Refus). 1 à AMIS_MAX."""
    if not isinstance(noms, list):
        raise Refus('Choisis au moins un ami.', 'vide')
    noms = list(dict.fromkeys(str(n).strip() for n in noms if str(n).strip()))
    if not noms:
        raise Refus('Choisis au moins un ami.', 'vide')
    if len(noms) > AMIS_MAX:
        raise Refus(f'{AMIS_MAX} amis au plus.', 'trop')
    membres = membres_par_noms(noms)
    for u in membres:
        if not regles.peut_ecrire(user, u):
            raise Refus('Vous devez vous suivre tous les deux.', 'pas_mutuels', 403)
    return membres


def _notifier(destinataires, kind, *, target, title, link, actor, excerpt=''):
    now = timezone.now()
    Notification.objects.bulk_create([
        Notification(recipient=u, kind=kind, target=target[:40], title=str(title)[:200], link=link[:200], actor=actor,
                     excerpt=str(excerpt or '')[:200], updated_at=now)
        for u in destinataires
    ])


def _depuis_24h(user, kind):
    return Notification.objects.filter(actor=user, kind=kind, created_at__gte=timezone.now() - timedelta(days=1)).count()


# ── Envoyer à un ami ─────────────────────────────────────────────────────────────────────────────────────────────

def envoyer(user, noms, genre, ident, ancre=''):
    if genre not in ('contenu', 'question'):
        raise Refus('Envoi inconnu.', 'genre')
    amis = amis_choisis(user, noms)
    if _depuis_24h(user, Notification.KIND_ENVOI) + len(amis) > ENVOIS_PAR_JOUR:
        raise Refus('Tu as déjà beaucoup envoyé aujourd’hui. Réessaie demain.', 'trop', 429)
    c = partages.carte(user, genre, ident, ancre)
    contenu = c['contenu']
    _notifier(amis, Notification.KIND_ENVOI, target=f"envoi:{contenu['id']}", title=contenu['title'],
              link=contenu['url'], actor=user, excerpt=c.get('numero') or '')
    return len(amis)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AmisThrottle])
def envoyer_vue(request):
    d = request.data
    try:
        n = envoyer(request.user, d.get('a'), str(d.get('genre') or ''), d.get('id'), str(d.get('ancre') or ''))
    except Refus as e:
        return _refus(e)
    return Response({'envoyes': n}, status=201)


# ── Défis entre amis ────────────────────────────────────────────────────────────────────────────────────────────

def titre_defi(donnees):
    if donnees.get('genre') == 'jour':
        return 'Défi du jour' + (f" : {donnees['titre']}" if donnees.get('titre') else '')
    quiz = 'Quiz d’approfondissement' if donnees.get('type') == 'approfondissement' else 'Quiz'
    return f"{quiz} : {(donnees.get('chapitre') or {}).get('nom', '')}"


def lien_defi(defi):
    return f'/membres?onglet=defis#defi-{defi.id}'


def lancer_defi(user, noms, genre, chapitre=None, niveau=None, type_quiz='cours'):
    amis = amis_choisis(user, noms)
    if DefiAmis.objects.filter(lanceur=user, created_at__gte=timezone.now() - timedelta(days=1)).count() >= DEFIS_PAR_JOUR:
        raise Refus('Tu as déjà lancé beaucoup de défis aujourd’hui. Réessaie demain.', 'trop', 429)
    donnees = partages.defi(genre, chapitre, niveau, type_quiz)
    defi = DefiAmis.objects.create(lanceur=user, donnees=donnees)
    defi.participants.set(amis)
    _notifier(amis, Notification.KIND_DEFI_AMI, target=f'defi-ami:{defi.id}', title=titre_defi(donnees),
              link=lien_defi(defi), actor=user)
    return defi


def defi_dict(defi, viewer, request):
    membres = [defi.lanceur] + [u for u in defi.participants.all() if u.id != defi.lanceur_id]
    res = partages.resultats_defi(defi, membres, viewer)
    d = defi.donnees or {}
    termine = d.get('genre') == 'jour' and d.get('date') and d['date'] < _aujourdhui()
    return {'id': defi.id, 'titre': titre_defi(d), 'donnees': d, 'created_at': defi.created_at.isoformat(),
            'lanceur': defi.lanceur_id, 'membres': [author(u, request) for u in membres],
            'termine': bool(termine), **res}


def _aujourdhui():
    from apps.defis.views import aujourdhui
    return aujourdhui().isoformat()


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AmisThrottle])
def defis_vue(request):
    if request.method == 'POST':
        d = request.data
        try:
            defi = lancer_defi(request.user, d.get('a'), str(d.get('genre') or ''), d.get('chapitre'),
                               d.get('niveau'), str(d.get('type') or 'cours'))
        except Refus as e:
            return _refus(e)
        return Response(defi_dict(defi, request.user, request), status=201)
    depuis = timezone.now() - timedelta(days=DEFIS_LISTE_JOURS)
    qs = (DefiAmis.objects.filter(Q(lanceur=request.user) | Q(participants=request.user), created_at__gte=depuis)
          .distinct().select_related('lanceur', 'lanceur__profile')
          .prefetch_related('participants', 'participants__profile').order_by('-created_at')[:30])
    return Response({'results': [defi_dict(x, request.user, request) for x in qs],
                     'quiz': partages.quiz_possibles(request.user)})


# ── Fin d'un défi : prévenir les autres (signals.py) ────────────────────────────────────────────────────────────

def annoncer_fin(user_id, genre, cle):
    """`user_id` vient de finir le défi du jour (cle = date ISO) ou un quiz (cle = (chapitre, niveau, type)) : les
    défis entre amis récents qui le concernent préviennent les autres participants, une fois par personne."""
    user = User.objects.filter(id=user_id, is_active=True).first()
    if user is None:
        return
    depuis = timezone.now() - timedelta(days=DEFIS_LISTE_JOURS)
    qs = (DefiAmis.objects.filter(Q(lanceur_id=user_id) | Q(participants__id=user_id), created_at__gte=depuis)
          .distinct().prefetch_related('participants'))
    for defi in qs:
        d = defi.donnees or {}
        if d.get('genre') != genre or user_id in (defi.finis or []):
            continue
        if genre == 'jour' and d.get('date') != cle:
            continue
        if genre == 'quiz':
            chapitre, niveau, type_quiz = cle
            if ((d.get('chapitre') or {}).get('id') != chapitre or (d.get('type') or 'cours') != type_quiz
                    or (d.get('niveau') and d['niveau'].get('id') != niveau)):
                continue
        defi.finis = list(defi.finis or []) + [user_id]
        defi.save(update_fields=['finis'])
        autres = [u for u in [defi.lanceur] + list(defi.participants.all()) if u.id != user_id and u.is_active]
        _notifier(autres, Notification.KIND_RELEVE, target=f'defi-ami:{defi.id}', title=titre_defi(d),
                  link=lien_defi(defi), actor=user)


# ── Avec des amis : invitation à la salle de travail ────────────────────────────────────────────────────────────

def inviter_salle(conversation, createur, invites, contenu_tag):
    _notifier(invites, Notification.KIND_SALLE, target=f'salle:{conversation.id}', title=contenu_tag['title'],
              link=f"{contenu_tag['url']}?salle={conversation.id}", actor=createur)
