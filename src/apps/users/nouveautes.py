"""
Fenêtres « Nouveautés » (14/10/2026) : à la connexion, le front présente une nouveauté du site dans une fenêtre
centrée (animations, étapes). Le serveur décide QUI la voit et retient qu'elle a été vue, une fois par compte
(`UserProfile.nouveautes_vues`, pas le localStorage : elle ne revient pas sur un autre appareil).

La liste `a_voir(user)` voyage avec le compte (champ `nouveautes` de `UserSerializer` pour son titulaire : réponse de
connexion, `GET /api/auth/user/`) ; `POST /api/nouveautes/<id>/vue/` la marque vue. Le contenu des fenêtres est côté
front (`components/nouveautes/registre.ts`, même id).
"""
from datetime import date, datetime, timezone as dt_timezone

from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

# Pour qui : les comptes inscrits AVANT la nouveauté (pour les autres, ce n'en est pas une), jusqu'à une date.
# Les profs ne voient pas celles des élèves (`profs: False`) ; l'équipe, si.
NOUVEAUTES = {
    # Tableau de bord « Ma progression », en ligne le 13/10/2026 vers 21 h UTC.
    'progression-2026-10': {
        'inscrits_avant': datetime(2026, 10, 13, 21, 0, tzinfo=dt_timezone.utc),
        'jusqu_au': date(2026, 12, 31),
        'profs': False,
    },
    # Mode sombre (bouton lune / soleil), en ligne le 15/10/2026 vers 1 h 30 UTC : pour tout le monde, profs compris.
    'mode-sombre-2026-10': {
        'inscrits_avant': datetime(2026, 10, 15, 1, 30, tzinfo=dt_timezone.utc),
        'jusqu_au': date(2026, 12, 31),
        'profs': True,
    },
    # Vidéo de présentation sur YouTube (15/10/2026) : une annonce, pas une nouveauté du site. Pour tous les comptes,
    # nouveaux inscrits compris (`inscrits_avant: None`), et montrée avant les autres (`prioritaire`).
    'video-presentation-2026-10': {
        'inscrits_avant': None,
        'depuis': date(2026, 10, 15),
        'jusqu_au': date(2026, 12, 31),
        'profs': True,
        'prioritaire': True,
    },
    # Récompense (28/11/2026, Natsu) : 3 corrections « Corriger ma copie » offertes aux élèves qui ont le plus
    # travaillé (top 5 du temps par niveau), qui ont écrit sur le forum ou sous un contenu, ou dont un signalement a été
    # corrigé. Seulement pour eux (`pour`) : l'accès porte la note « Récompense … » (Pilotage › Corriger ma copie).
    'recompense-correction-2026-11': {
        'inscrits_avant': None,
        'depuis': date(2026, 11, 28),
        'jusqu_au': date(2027, 3, 31),
        'profs': False,
        'prioritaire': 2,  # avant la vidéo : c'est pour eux seuls, et une seule fenêtre s'ouvre par 12 h
        'pour': lambda user: _recompense(user),
    },
}


def _recompense(user):
    from apps.copies.models import AccesCorrection
    return AccesCorrection.objects.filter(user=user, actif=True, note__startswith='Récompense').exists()

# Gestes mesurés par fenêtre (UsageDaily kind « filtre », « nouveautes:<id>:<geste> », bloc `nouveautes` du Pilotage).
GESTES = ('vue', 'finie', 'cta', 'passee')


def a_voir(user, maintenant=None):
    """Ids des nouveautés à montrer à ce compte (pas encore vues, encore d'actualité, pour lui)."""
    if not user or not user.is_authenticated:
        return []
    profile = getattr(user, 'profile', None)
    vues = (profile.nouveautes_vues if profile else None) or {}
    prof = bool(profile and profile.user_type == 'teacher')
    maintenant = maintenant or timezone.now()
    jour = timezone.localdate(maintenant)
    ids = [
        nid for nid, n in NOUVEAUTES.items()
        if nid not in vues
        and jour <= n['jusqu_au']
        and (n['inscrits_avant'] is None or user.date_joined < n['inscrits_avant'])
        and (n['profs'] or not prof)
        and (not n.get('pour') or n['pour'](user))  # fenêtre ciblée : seulement les comptes concernés
    ]
    # Priorité la plus haute d'abord (True = 1, la récompense = 2) ; tri stable : sinon l'ordre du registre.
    return sorted(ids, key=lambda nid: -int(NOUVEAUTES[nid].get('prioritaire') or 0))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def vue(request, nid):
    """La fenêtre a été montrée : elle ne revient plus pour ce compte (idempotent)."""
    if nid not in NOUVEAUTES:
        return Response({'detail': 'Nouveauté inconnue.'}, status=404)
    profile = request.user.profile
    vues = dict(profile.nouveautes_vues or {})
    if nid not in vues:
        vues[nid] = timezone.now().isoformat()
        profile.nouveautes_vues = vues
        profile.save(update_fields=['nouveautes_vues'])
    return Response({'a_voir': a_voir(request.user)})
