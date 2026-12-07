"""Entre amis (04/12/2026, Natsu : « pas besoin de messagerie réelle ni d'appels vidéo, WhatsApp et Instagram font
mieux », puis le soir même : « une interface qui ressemble à de la messagerie, où l'on ne peut pas écrire », pour
garder l'historique). Tout se passe entre **abonnés mutuels** (regles.peut_ecrire) et s'écrit comme une carte dans la
conversation directe avec chaque ami (_dans_le_fil) ; le texte libre est fermé (regles.ecriture_libre) :

- **Envoyer à un ami** un contenu ou une question précise : message « partage » (carte construite par le serveur,
  partages.carte) dans le fil de chaque ami.
- **Défier des amis** sur le défi du jour ou le quiz d'un chapitre : un `DefiAmis` (Membres › Défis, où chacun voit où
  en sont les autres, détail caché tant qu'on n'a pas fini soi-même) et un message « defi » dans le fil de chaque ami
  (`donnees.defi_amis`). Quand un participant finit, les autres reçoivent « releve » dans la cloche (une fois par
  personne, signals.py).
- **Avec des amis** sur un sujet : la salle de travail (groupe lié au contenu, views._creer, son invitation dans le fil
  du groupe) ; les invités reçoivent aussi « salle » dans la cloche, qui ouvre le sujet avec la salle.
Les notifications « envoi » et « defi_ami » ne partent plus (le fil et son compteur de non-lus les remplacent) ; les
anciennes s'affichent toujours.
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

from . import partages, regles, services
from .models import DefiAmis, Message
from .services import Refus, membres_par_noms

AMIS_MAX = 5              # destinataires d'un envoi ou d'un défi
ENVOIS_PAR_JOUR = 40      # cartes « partage » qu'un membre peut envoyer en 24 h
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


# ── Envoyer à un ami ─────────────────────────────────────────────────────────────────────────────────────────────

def _dans_le_fil(user, ami, type_, donnees):
    """Écrit la carte dans la conversation directe avec cet ami (créée au besoin) : c'est l'historique des échanges
    (Natsu, 04/12/2026 : « retrouver ce qui lui a été envoyé il y a 5 mois »). Renvoie la conversation."""
    conv = services.directe(user, ami)
    services.ecrire(conv, user, '', type=type_, donnees=donnees)
    return conv


def envoyer(user, noms, genre, ident, ancre=''):
    """Renvoie les ids des conversations où la carte a été écrite (une par ami)."""
    if genre not in ('contenu', 'question', 'liste'):
        raise Refus('Envoi inconnu.', 'genre')
    amis = amis_choisis(user, noms)
    recents = Message.objects.filter(auteur=user, type=Message.PARTAGE,
                                     created_at__gte=timezone.now() - timedelta(days=1)).count()
    if recents + len(amis) > ENVOIS_PAR_JOUR:
        raise Refus('Tu as déjà beaucoup envoyé aujourd’hui. Réessaie demain.', 'trop', 429)
    c = partages.carte(user, genre, ident, ancre)
    return [_dans_le_fil(user, ami, Message.PARTAGE, c).id for ami in amis]


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AmisThrottle])
def envoyer_vue(request):
    d = request.data
    try:
        convs = envoyer(request.user, d.get('a'), str(d.get('genre') or ''), d.get('id'), str(d.get('ancre') or ''))
    except Refus as e:
        return _refus(e)
    return Response({'envoyes': len(convs), 'conversations': convs}, status=201)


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
    for ami in amis:
        _dans_le_fil(user, ami, Message.DEFI, {**donnees, 'defi_amis': defi.id})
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
