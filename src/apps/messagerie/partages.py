"""Ce que les élèves s'échangent en plus du texte (04/12/2026, choix de Natsu) : cartes construites par le SERVEUR à
partir des vrais objets (jamais d'un texte envoyé par le navigateur), défis entre amis et résultats.

- Partage : un contenu (leçon, exercice, devoir), une question précise d'un contenu (énoncé en texte avec ses
  formules $…$, lien vers la question), un théorème, une astuce.
- Défi : le défi du jour, ou un quiz par chapitre. La carte montre où en est chaque membre ; le détail (essais,
  score) d'un autre n'est visible qu'une fois qu'on a soi-même fini : on ne voit pas la note d'un ami avant de jouer.
- Résultat : seulement ce que l'élève choisit d'envoyer, relu dans ses données (pas de chiffre venu du navigateur).
"""
import html
import re

from apps.caracteristics.hubs import hub_url
from apps.caracteristics.models import Chapter, ClassLevel, Theorem
from apps.discussions.presenters import content_tag
from apps.things.models import Content

from .services import Refus

EXTRAIT_MAX = 420
TYPES_QUIZ = ('cours', 'approfondissement')


def _texte(h):
    """HTML de l'éditeur → texte avec ses formules $…$, espaces simples."""
    h = re.sub(r'<img[^>]*>', ' [figure] ', h or '', flags=re.I)
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', h)).split())


def coupe(texte, n=EXTRAIT_MAX):
    """Coupe un texte sans couper une formule $…$ en deux."""
    if len(texte) <= n:
        return texte
    t = texte[:n]
    if t.count('$') % 2:
        t = t[:t.rfind('$')]
    return t.rstrip(' ,;:') + ' …'


def _ancre(path):
    """Même ancre que le site (ExerciseRenderer.questionAnchor, astuces._ancre)."""
    return 'question-' + ''.join(c if c.isalnum() or c in '_-' else '-' for c in path)


def _lettre(i):
    return chr(ord('a') + i) if i < 26 else str(i + 1)


def _question(structure, ancre):
    """(numéro affiché, texte) de la question repérée par son ancre, ou None. Numérotation du site : questions
    numérotées dans chaque partie d'un devoir, sous-questions en lettres (« Partie 2, question 1. b) »)."""
    partie, parties, q = None, 0, 0
    for b in (structure or {}).get('blocks') or []:
        if b.get('type') == 'section':
            parties += 1
            partie, q = parties, 0
            continue
        if b.get('type') != 'question':
            continue
        q += 1
        enonce = _texte((b.get('content') or {}).get('html'))
        prefixe = f'Partie {partie}, question' if partie else 'Question'
        subs = [s for s in b.get('subQuestions') or [] if s.get('id')]
        if _ancre(str(b.get('id'))) == ancre and not subs:
            return f'{prefixe} {q}', enonce
        for i, s in enumerate(subs):
            if _ancre(f"{b.get('id')}.{s.get('id')}") == ancre:
                texte = _texte((s.get('content') or {}).get('html'))
                return f'{prefixe} {q}. {_lettre(i)})', (f'{enonce} {texte}' if enonce and i == 0 else texte)
        if subs and _ancre(str(b.get('id'))) == ancre:
            return f'{prefixe} {q}', enonce
    return None


def _contenu(cid):
    try:
        return Content.objects.prefetch_related('class_levels', 'chapters').get(pk=int(cid))
    except (Content.DoesNotExist, TypeError, ValueError):
        raise Refus('Contenu introuvable.', 'introuvable', 404)


def _niveau_chapitre(objet):
    levels = sorted(objet.class_levels.all(), key=lambda lv: lv.order)
    chapters = list(objet.chapters.all())
    return (levels[0] if levels else None), (chapters[0] if chapters else None)


def carte(user, genre, ident, ancre=''):
    """Données d'un message « partage »."""
    if genre == 'contenu':
        return {'genre': 'contenu', 'contenu': content_tag(_contenu(ident), {})}
    if genre == 'question':
        c = _contenu(ident)
        q = _question(c.json_content, str(ancre or ''))
        if q is None:
            raise Refus('Question introuvable.', 'introuvable', 404)
        tag = content_tag(c, {})
        return {'genre': 'question', 'contenu': {**tag, 'url': f"{tag['url']}#{ancre}"}, 'numero': q[0],
                'extrait': coupe(q[1])}
    if genre == 'theoreme':
        try:
            t = Theorem.objects.prefetch_related('class_levels', 'chapters').get(pk=int(ident))
        except (Theorem.DoesNotExist, TypeError, ValueError):
            raise Refus('Théorème introuvable.', 'introuvable', 404)
        niveau, chapitre = _niveau_chapitre(t)
        return {'genre': 'theoreme', 'theoreme': {
            'id': t.id, 'nom': t.name, 'niveau': niveau.name if niveau else None,
            'chapitre': chapitre.name if chapitre else None,
            'url': hub_url('lessons', niveau, chapitre) if niveau else '/lessons'}}
    if genre == 'astuce':
        from urllib.parse import urlencode
        from apps.astuces.models import Astuce
        a = Astuce.objects.select_related('niveau', 'chapitre').filter(slug=str(ident), publie=True).first()
        if a is None:
            raise Refus('Astuce introuvable.', 'introuvable', 404)
        return {'genre': 'astuce', 'astuce': {
            'slug': a.slug, 'titre': a.titre, 'resume': coupe(a.resume, 200), 'niveau': a.niveau.name,
            'chapitre': a.chapitre.name, 'url': '/astuces?' + urlencode({'chapitre': a.chapitre.name, 'q': a.titre})}}
    if genre == 'liste':
        return carte_liste(user, ident)
    raise Refus('Partage inconnu.', 'genre')


# ── Listes de révision (08/12/2026, Natsu : « s'envoyer les listes de révision, les imprimer directement, les
# rajouter dans sa propre liste ») ────────────────────────────────────────────────────────────────────────────────

LISTE_MAX = 60   # exercices gardés dans une liste envoyée


def carte_liste(user, ident):
    """Une liste de révision de l'élève (jamais celle d'un autre), FIGÉE au moment de l'envoi : ce que l'ami reçoit
    ne change pas si l'élève modifie sa liste ensuite. Seuls les exercices et devoirs encore en ligne sont gardés."""
    from apps.interactions.models import RevisionList
    try:
        rl = RevisionList.objects.get(pk=int(ident), user=user)
    except (RevisionList.DoesNotExist, TypeError, ValueError):
        raise Refus('Liste introuvable.', 'introuvable', 404)
    ids = list(rl.items.order_by('position', 'added_at', 'id').values_list('object_id', flat=True))
    vivants = {c.id: c for c in Content.objects.filter(id__in=ids, type__in=('exercise', 'exam'))
               .prefetch_related('chapters')}
    gardes = [i for i in dict.fromkeys(ids) if i in vivants][:LISTE_MAX]
    if not gardes:
        raise Refus('Cette liste est vide.', 'vide')
    chapitres = []
    for i in gardes:
        for ch in vivants[i].chapters.all():
            if ch.name not in chapitres:
                chapitres.append(ch.name)
    return {'genre': 'liste', 'liste': {
        'nom': rl.name[:120], 'description': coupe(rl.description or '', 200), 'nb': len(gardes),
        'devoirs': sum(vivants[i].type == 'exam' for i in gardes),
        'contenus': gardes, 'apercu': [vivants[i].title for i in gardes[:3]], 'chapitres': chapitres[:4]}}


def liste_recue(message):
    """(données de la liste, contenus en ligne dans l'ordre) d'un message « partage » de liste, sinon Refus."""
    d = (message.donnees or {}).get('liste') if (message.donnees or {}).get('genre') == 'liste' else None
    if not d:
        raise Refus('Liste introuvable.', 'introuvable', 404)
    ids = [i for i in d.get('contenus') or [] if isinstance(i, int)]
    par_id = {c.id: c for c in Content.objects.filter(id__in=ids, type__in=('exercise', 'exam'))}
    return d, [par_id[i] for i in ids if i in par_id]


# ── Défis entre amis ──────────────────────────────────────────────────────────────────────────────────────────────

def defi(genre, chapitre=None, niveau=None, type_quiz='cours'):
    """Données d'un message « defi » : le défi du jour, ou le quiz d'un chapitre."""
    if genre == 'jour':
        from apps.defis.views import _publies, aujourdhui
        d = _publies().filter(date=aujourdhui()).first()
        if d is None:
            raise Refus('Pas de défi du jour aujourd’hui.', 'introuvable', 404)
        return {'genre': 'jour', 'date': d.date.isoformat(), 'titre': d.titre, 'theme': d.get_theme_display(),
                'difficulte': d.difficulte, 'url': '/defis'}
    if genre == 'quiz':
        type_quiz = type_quiz if type_quiz in TYPES_QUIZ else 'cours'
        try:
            ch = Chapter.objects.get(pk=int(chapitre))
            nv = ClassLevel.objects.get(pk=int(niveau)) if niveau else None
        except (Chapter.DoesNotExist, ClassLevel.DoesNotExist, TypeError, ValueError):
            raise Refus('Chapitre introuvable.', 'introuvable', 404)
        url = f'/skill-iq?chapitre={ch.id}' + (f'&niveau={nv.id}' if nv else '')
        if type_quiz != 'cours':
            url += f'&type={type_quiz}'
        return {'genre': 'quiz', 'chapitre': {'id': ch.id, 'nom': ch.name},
                'niveau': {'id': nv.id, 'nom': nv.name} if nv else None, 'type': type_quiz, 'url': url}
    raise Refus('Défi inconnu.', 'genre')


def resultats_defi(message, membres, viewer):
    """Où en est chaque membre sur ce défi : [{user, etat: 'pas_encore'|'en_cours'|'fini', ...}]."""
    d = message.donnees or {}
    ids = [u.id for u in membres]
    lignes = {}
    if d.get('genre') == 'jour':
        from apps.defis.models import TentativeDefi
        for t in TentativeDefi.objects.filter(defi__date=d.get('date'), user_id__in=ids):
            fini = t.statut != TentativeDefi.EN_COURS
            lignes[t.user_id] = {'etat': 'fini' if fini else 'en_cours', 'trouve': t.statut == TentativeDefi.TROUVE,
                                 'essais': t.essais, 'indices': t.indices_vus}
    elif d.get('genre') == 'quiz':
        from apps.skilliq.models import SkillAssessment
        qs = SkillAssessment.objects.filter(chapter_id=(d.get('chapitre') or {}).get('id'), user_id__in=ids,
                                            type=d.get('type') or 'cours', completed_at__gte=message.created_at)
        if d.get('niveau'):
            qs = qs.filter(class_level_id=d['niveau'].get('id'))
        for a in qs:
            lignes[a.user_id] = {'etat': 'fini', 'score': a.score, 'max': a.max_score}
    moi_fini = (lignes.get(viewer.id) or {}).get('etat') == 'fini'
    out = []
    for uid in ids:
        ligne = {'user': uid, 'etat': 'pas_encore', **lignes.get(uid, {})}
        if uid != viewer.id and not moi_fini:   # pas de détail avant d'avoir joué soi-même
            ligne = {'user': uid, 'etat': ligne['etat'], 'cache': ligne['etat'] == 'fini'}
        out.append(ligne)
    return {'resultats': out, 'moi_fini': moi_fini}


# ── Résultats que l'élève choisit de partager ────────────────────────────────────────────────────────────────────

def mes_resultats(user):
    """Ce que l'élève peut envoyer : défi du jour trouvé, série en cours, derniers quiz."""
    from apps.defis.models import TentativeDefi
    from apps.defis.views import aujourdhui, serie
    from apps.skilliq.models import SkillAssessment
    out = []
    t = (TentativeDefi.objects.select_related('defi')
         .filter(user=user, statut=TentativeDefi.TROUVE, defi__date=aujourdhui()).first())
    if t:
        out.append({'genre': 'defi', 'id': t.defi.date.isoformat(), 'titre': t.defi.titre, 'essais': t.essais})
    n = serie(user)
    if n >= 2:
        out.append({'genre': 'serie', 'id': '', 'jours': n})
    for a in (SkillAssessment.objects.select_related('chapter').filter(user=user, max_score__gt=0)
              .order_by('-completed_at')[:6]):
        out.append({'genre': 'quiz', 'id': a.id, 'chapitre': a.chapter.name, 'type': a.type, 'score': a.score,
                    'max': a.max_score})
    return out


def resultat(user, genre, ident):
    """Données d'un message « resultat », relues dans les données de l'élève."""
    for r in mes_resultats(user):
        if r['genre'] == genre and str(r['id']) == str(ident or ''):
            return r
    raise Refus('Résultat introuvable.', 'introuvable', 404)


def quiz_possibles(user):
    """Chapitres du niveau de l'élève qui ont un quiz du cours (pour lancer un défi sur un quiz)."""
    from apps.skilliq.models import SkillQuestion
    niveau = getattr(getattr(user, 'profile', None), 'class_level', None)
    if niveau is None:
        return []
    ids = set(SkillQuestion.objects.filter(is_active=True, a_relire=False, class_level=niveau, type='cours')
              .values_list('chapter_id', flat=True))
    return [{'id': c.id, 'nom': c.name, 'niveau': niveau.id}
            for c in Chapter.objects.filter(id__in=ids).order_by('id')]
