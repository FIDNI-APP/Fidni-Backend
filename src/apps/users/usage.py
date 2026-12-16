"""Mesure d'usage : pages vues et quelques actions sans autre trace en base (Pilotage › Usage).

POST /api/usage/  {kind: "page", name: "/exercises/:id"}  ou  {kind: "action", name: "imprimer"}
                  ou  {kind: "filtre", name: "exercise:difficulte:hard"}  (valeur d'un filtre des listes)

Le navigateur n'envoie que le motif de la route (jamais l'adresse exacte ni le contenu) ; les robots et les
comptes maison ne sont pas comptés. Une même personne n'est comptée qu'une fois par jour dans `visitors`.
Les visiteurs non connectés sont aussi comptés à part (anon_count, anon_visitors), et chaque page vue alimente
la ligne du jour « site / visites » (personnes distinctes sur tout le site).
Depuis le 09/11/2026, les pages et gestes d'un membre connecté sont aussi gardés à son nom (UsageMember, 6 mois),
pour son journal dans Pilotage › Membres ; les filtres et les visiteurs non connectés restent anonymes.
"""
import hashlib
import re

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

from apps.users.models import UsageDaily, UsageMember

# « ? » : segment facultatif d'un motif (« /exercises/niveau/:level/:chapter? ») ; sans lui, les pages de niveau et de
# chapitre n'étaient jamais comptées (refusées en 400) depuis le 06/10/2026.
PAGE_RE = re.compile(r'^/[a-z0-9/:_?-]{0,78}$')
# Actions mesurées côté navigateur : le reste (auto-évaluations, j'aime, commentaires…) se compte en base.
ACTIONS = {
    'voir-solution',      # « Voir la solution » d'une question
    'voir-indication',    # « Indication » d'une question (la méthode, avant la solution)
    'vue-sujet-feuille', 'vue-sujet-detaillee',  # vue d'un sujet choisie (27/11/2026)
    'plein-ecran',        # sujet ou exercice ouvert en plein écran
    'lecon-interactive',  # graphique d'une leçon ouvert ou manipulé
    'astuce-ouverte',     # astuce dépliée (bêta, équipe)
    'toutes-solutions',   # « Voir les solutions » de tout l'exercice
    'tout-reussi',        # « Tout réussi »
    'trouve-apres-solution',  # « Tu avais trouvé ? » sous une solution ouverte : réponse donnée
    'rattrapage-liste',   # « Réussi » / « À revoir » depuis le bandeau de rattrapage de la liste
    'imprimer',           # impression / PDF d'un contenu, d'une liste, d'un cahier
    'visite-guidee',      # visite guidée lancée (bouton ?)
    'recherche',          # recherche lancée
    'onglet-solutions',   # onglet « Solutions des élèves » ouvert
    'mode-sombre',        # bouton lune / soleil de la barre du haut
    'langue-ar',          # interface passée en arabe (bouton « ع »)
    'langue-fr',          # interface repassée en français
    # Audit du 10/10/2026 : gestes jusqu'ici invisibles.
    'partager',           # « Partager » d'un contenu
    'chrono-demarre',     # chrono d'un exercice lancé (seule la sauvegarde laissait une trace)
    'epreuve-demarree', 'epreuve-terminee',  # épreuve chronométrée d'un examen
    'similaire',          # clic dans « Pour continuer »
    'suivant-apres-resultat',  # « Exercice suivant » proposé après Réussi / À revoir
    'ressenti',           # « C'était : plus facile / comme annoncé / plus dur »
    'cloche',             # cloche des notifications ouverte
    'retour-liste',       # bouton retour d'un contenu vers la liste
    'sommaire-lecon',     # sommaire d'une leçon utilisé
    'affichage-enonces',  # liste passée en mode « Énoncés »
    'charger-plus',       # « Charger plus » dans une liste
    'recherche-vide',     # recherche sans résultat
    'accueil-reprendre', 'accueil-pour-toi', 'annoncer-ds',  # accueil connecté
    'defi-repondu', 'defi-trouve', 'defi-indice', 'defi-solution', 'defi-archives',  # défi du jour
    'prog-entrainer',     # Ma progression › chapitre : « S'entraîner »
    'prog-chapitre',      # Ma progression : détail d'un chapitre ouvert
    # Retirés le 16/10/2026 (plus jamais envoyés : onglet Activité, anciens boutons de Ma progression) :
    # onglet-activite, prog-cours, prog-quiz, prog-objectif, prog-objectif-exercice, prog-fiche,
    # prog-chapitre-action, prog-calcul, prog-activite-detail.
    'accueil-objectif', 'accueil-progression',  # accueil : bloc « Où j'en suis »
    'quiz-refait',        # quiz de chapitre repassé
    'quiz-dernier-resultat',  # dernier résultat d'un quiz rouvert (correction comprise)
    'quiz-repris',        # quiz commencé, repris là où on s'était arrêté
    'quiz-bandeau',       # accueil : « Essayer » du bandeau « Nouveau · Quiz par chapitre »
    'prog-periode',       # Ma progression (tableau de bord) : période choisie
    'prog-tuile',         # Ma progression : tuile choisie (graphique affiché)
    'prog-jour',          # Ma progression : détail d'un jour ouvert
    'prog-temps-detail',  # Ma progression : « Mon temps » déplié (chapitre ou contenu)
    'prog-point-faible',  # Ma progression : un point faible ouvert (questions à refaire) ou « S'entraîner »
    'prog-onglet',        # Ma progression : onglet choisi (points faibles, chapitres, temps)
    'quiz-decouvert',     # première ouverture de la page des quiz (sur cet appareil)
    'nouveautes-vue',     # fenêtre « Nouveautés » (Ma progression) montrée à la connexion
    'nouveautes-finie',   # fenêtre « Nouveautés » : dernière étape atteinte
    'nouveautes-cta',     # fenêtre « Nouveautés » : « Voir ma progression »
    'nouveautes-passee',  # fenêtre « Nouveautés » : fermée avant la dernière étape
    'mode-revision',      # liste de révision ouverte en mode révision
    # 15/11/2026 : séries d'exercices, bouton « Progression » des listes, graphique de l'accueil
    'serie-ordre', 'serie-existante', 'liste-progression', 'accueil-courbe',
    'barre-mobile',       # barre d'onglets en bas sur téléphone
    'visite-auto', 'visite-passee', 'visite-finie',  # visites guidées
    'signaler-ouvert',    # fenêtre « Signaler une erreur » ouverte (envoyée ou non)
    'auth-ouverte',       # fenêtre de connexion / inscription ouverte
    'connexion-google',   # bouton « Continuer avec Google » utilisé
    # Dossiers des listes (10/10/2026) : Maths › niveau › chapitre, Bac national par année.
    'dossier-niveau', 'dossier-chapitre', 'dossier-annee',
    # Bac national par filière (15/12/2026) : filière ouverte ou changée, une année, un intervalle d'années.
    'dossier-filiere', 'bac-filiere', 'bac-annee', 'bac-periode', 'bac-synthese',
    # Devoirs par semestre et par numéro (16/11/2026) : dossier ouvert, rangement choisi sur la page d'un niveau.
    'dossier-devoir', 'devoirs-par-numero', 'devoirs-par-chapitre', 'recherche-liste',
    # Filtres des listes (exercices, examens, leçons) : un filtre ajouté, le tri, « Tout effacer ».
    'filtre-niveau', 'filtre-matiere', 'filtre-sous-domaine', 'filtre-chapitre', 'filtre-theoreme',
    'filtre-difficulte', 'filtre-statut', 'filtre-national', 'filtre-date', 'filtre-effacer', 'tri',
    # Enseignants (14/11/2026) : filtre « Enseignant », clic sur son nom dans une carte ou sur la page d'un contenu.
    'filtre-enseignant', 'enseignant-carte', 'enseignant-page',
}


# Valeur d'un filtre : « <liste>:<filtre>:<valeur> » (identifiant, difficulté, tri…), traduite au Pilotage.
FILTER_RE = re.compile(
    r'^(exercise|exam|lesson):(niveau|matiere|sous-domaine|chapitre|theoreme|enseignant|difficulte|statut|national|date|tri)'
    r':[A-Za-z0-9_-]{1,40}$'
    # Porte d'entrée de la fenêtre d'inscription (10/10/2026) : « auth:porte:vote », « auth:porte:bandeau »…
    r'|^auth:porte:[a-z0-9-]{1,30}$'
    # « Ce diagnostic te semble juste ? » de Ma progression (13/10/2026) : « prog:avis:a_consolider:oui »,
    # « prog:avis:objectif-verifier:non » (état d'un chapitre ou type d'objectif).
    r'|^prog:avis:[a-z_-]{1,30}:(oui|non)$'
    # Fenêtres « Nouveautés » (15/10/2026), geste par fenêtre : « nouveautes:mode-sombre-2026-10:cta ».
    r'|^nouveautes:[a-z0-9-]{1,40}:(vue|finie|cta|passee)$')


# Recherches tapées (18/11/2026, Natsu : « le top des recherches faites ») : champ « Numéro ou mot » d'une liste
# (lieu « liste ») et page de recherche du site (« site ») ; « -vide » : sans résultat. Seuls les mots sont gardés,
# normalisés (minuscules, sans accents, 60 caractères), en totaux par jour : jamais qui les a tapés.
LIEUX_RECHERCHE = ('liste', 'liste-vide', 'site', 'site-vide')
_HORS_RECHERCHE = re.compile(r"[^a-z0-9 #°'.,+=()/-]")


def nom_recherche(name):
    """« liste:Exercice  N° 48 » → « liste:exercice n° 48 » ; None si le lieu ou les mots ne vont pas."""
    from apps.things.search_text import normalize
    lieu, _, mots = str(name).partition(':')
    if lieu not in LIEUX_RECHERCHE:
        return None
    mots = ' '.join(_HORS_RECHERCHE.sub(' ', normalize(mots)).split())[:60].strip()
    return f'{lieu}:{mots}' if mots else None


# Appareil du visiteur (14/11/2026), lu dans le navigateur annoncé (User-Agent) : téléphone, tablette ou ordinateur.
# Rien n'est gardé par personne : seulement des totaux par jour (UsageDaily « site » / « appareil-telephone »…).
# Limite connue : un iPad récent s'annonce comme un Mac et compte donc comme un ordinateur.
APPAREILS = ('telephone', 'tablette', 'ordinateur')
_TABLETTE = re.compile(r'iPad|Tablet|Kindle|Silk/|PlayBook|SM-T\d|SM-X\d|Lenovo TB', re.I)
_TELEPHONE = re.compile(r'Mobi|iPhone|iPod|Android|Windows Phone|Opera Mini|BlackBerry|webOS', re.I)
_ANDROID = re.compile(r'Android', re.I)
_MOBI = re.compile(r'Mobi', re.I)


def appareil(ua):
    # Une tablette Android n'annonce pas « Mobile » (convention de Chrome et Firefox).
    if _TABLETTE.search(ua) or (_ANDROID.search(ua) and not _MOBI.search(ua)):
        return 'tablette'
    if _TELEPHONE.search(ua):
        return 'telephone'
    return 'ordinateur'


class UsageAnonThrottle(AnonRateThrottle):
    rate = '240/hour'


class UsageUserThrottle(UserRateThrottle):
    rate = '600/hour'


def _bump(day, kind, name, new_visitor, anon):
    inc = {'count': F('count') + 1}
    if new_visitor:
        inc['visitors'] = F('visitors') + 1
    if anon:
        inc['anon_count'] = F('anon_count') + 1
        if new_visitor:
            inc['anon_visitors'] = F('anon_visitors') + 1
    if UsageDaily.objects.filter(date=day, kind=kind, name=name).update(**inc):
        return
    try:
        with transaction.atomic():
            UsageDaily.objects.create(date=day, kind=kind, name=name, count=1, visitors=1 if new_visitor else 0,
                                      anon_count=1 if anon else 0, anon_visitors=1 if anon and new_visitor else 0)
    except IntegrityError:
        UsageDaily.objects.filter(date=day, kind=kind, name=name).update(**inc)


def _bump_membre(user, day, kind, name):
    """Même page ou geste, rattaché au membre (UsageMember) : son journal dans Pilotage › Membres (09/11/2026)."""
    now = timezone.now()
    q = UsageMember.objects.filter(user=user, date=day, kind=kind, name=name)
    if q.update(count=F('count') + 1, last_at=now):
        return
    try:
        with transaction.atomic():
            UsageMember.objects.create(user=user, date=day, kind=kind, name=name, count=1, first_at=now, last_at=now)
    except IntegrityError:
        q.update(count=F('count') + 1, last_at=now)


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([UsageAnonThrottle, UsageUserThrottle])
def record(request):
    from apps.things.views import BOT_UA
    from apps.users.admin_dashboard import _house_filter

    kind = request.data.get('kind')
    name = str(request.data.get('name') or '')
    # fullmatch : « $ » seul laisserait passer un saut de ligne final, stocké tel quel dans le nom.
    if kind == UsageDaily.KIND_PAGE:
        if not PAGE_RE.fullmatch(name):
            return Response({'counted': False}, status=400)
    elif kind == UsageDaily.KIND_ACTION:
        if name not in ACTIONS:
            return Response({'counted': False}, status=400)
    elif kind == UsageDaily.KIND_FILTER:
        if not FILTER_RE.fullmatch(name):
            return Response({'counted': False}, status=400)
    elif kind == UsageDaily.KIND_SEARCH:
        name = nom_recherche(name)
        if not name:
            return Response({'counted': False}, status=400)
    else:
        return Response({'counted': False}, status=400)

    ua = request.META.get('HTTP_USER_AGENT', '')
    if not ua or BOT_UA.search(ua):
        return Response({'counted': False})
    user = request.user if (request.user and request.user.is_authenticated) else None
    if user is not None and User.objects.filter(pk=user.pk).filter(_house_filter()).exists():
        return Response({'counted': False})

    if user is not None:
        who = f'u{user.pk}'
    else:
        ip = request.META.get('HTTP_CF_CONNECTING_IP', '').strip() or request.META.get('REMOTE_ADDR', '')
        who = hashlib.sha256(f'{ip}|{ua}'.encode()).hexdigest()[:32]
    day = timezone.localdate()
    tag = hashlib.sha256(f'{kind}|{name}'.encode()).hexdigest()[:16]
    # Double envoi (rechargement, double rendu) dans les 5 secondes : compté une fois.
    if not cache.add(f'usage:recent:{tag}:{who}', 1, 5):
        return Response({'counted': False})
    new_visitor = cache.add(f'usage:jour:{day.isoformat()}:{tag}:{who}', 1, 26 * 3600)
    anon = user is None
    _bump(day, kind, name, new_visitor, anon)
    if user is not None and kind in (UsageDaily.KIND_PAGE, UsageDaily.KIND_ACTION):
        _bump_membre(user, day, kind, name)
    if kind == UsageDaily.KIND_PAGE:
        # Personnes distinctes sur tout le site ce jour-là (membres et visiteurs non connectés).
        new_on_site = cache.add(f'usage:site:{day.isoformat()}:{who}', 1, 26 * 3600)
        _bump(day, UsageDaily.KIND_SITE, 'visites', new_on_site, anon)
        # Même chose par appareil : une personne passée du téléphone à l'ordinateur compte dans les deux.
        dev = appareil(ua)
        new_on_dev = cache.add(f'usage:appareil:{day.isoformat()}:{dev}:{who}', 1, 26 * 3600)
        _bump(day, UsageDaily.KIND_SITE, f'appareil-{dev}', new_on_dev, anon)
    return Response({'counted': True})
