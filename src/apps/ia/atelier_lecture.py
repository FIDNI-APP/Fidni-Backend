"""Lecture de Fidni par l'Atelier (24/12/2026) : contenus, brouillons et résultats des élèves, en lecture seule.

Natsu : « j'aimerais qu'il puisse avoir accès à la base de données, en lecture seule […] aux résultats des élèves, au
contenu aussi […] voir si un brouillon existe déjà ». Claude, dans l'atelier de M. Haddar, n'a pas de SQL : quatre
questions fixes, dont la réponse est un texte prêt à lire (il peut évoluer ici sans réinstaller l'atelier).

    GET /api/atelier/lecture/chercher/   q, niveau, chapitre, type, etat, page   contenus publiés et brouillons
    GET /api/atelier/lecture/contenu/    id | brouillon, solutions, page         un énoncé entier, réussite par question
    GET /api/atelier/lecture/resultats/  niveau, chapitre                        ce que les élèves réussissent ou ratent
    GET /api/atelier/lecture/panorama/   niveau                                  chapitres : contenus, élèves, réussite

- Écriture impossible : la transaction est en lecture seule dans PostgreSQL (SET TRANSACTION READ ONLY).
- Aucune donnée personnelle : des taux et des nombres d'élèves, jamais un nom, un compte, un message ni une copie ;
  rien sous MIN_ELEVES élèves. Comptes maison et auteur du contenu exclus (skilliq/constats.py).
"""
import html as html_lib
import re
from collections import defaultdict
from functools import wraps

from django.db import connection, transaction
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response

from apps.users.admin_dashboard import IsSuperuser
from .atelier import SessionAtelier

PAGE = 32000          # caractères d'une réponse : au-delà, page suivante
RESULTATS = 30        # contenus par page de recherche
MIN_ELEVES = 3
TYPES = {'exercice': 'exercise', 'devoir': 'exam', 'lecon': 'lesson'}
NOMS_TYPES = {'exercise': 'Exercice', 'exam': 'Devoir', 'lesson': 'Leçon', 'exercice': 'Exercice', 'examen': 'Devoir', 'lecon': 'Leçon'}
CHEMINS = {'exercise': 'exercises', 'exam': 'exams', 'lesson': 'lessons'}
DIFFICULTES = {'easy': 'facile', 'medium': 'moyen', 'hard': 'difficile', 'very_hard': 'très difficile'}


class Demande(ValueError):
    """Demande à préciser : le message dit à Claude quoi corriger."""


def lecture_seule(fonction):
    @wraps(fonction)
    def enveloppe(*args, **kwargs):
        with transaction.atomic():
            if connection.vendor == 'postgresql':
                with connection.cursor() as cursor:
                    cursor.execute('SET TRANSACTION READ ONLY')
            return fonction(*args, **kwargs)
    return enveloppe


# ── Mise en texte ──
def lisible(html):
    """HTML d'un contenu → texte (formules `$…$` gardées, figures décrites, une ligne par paragraphe)."""
    t = re.sub(r'<(?:/p|/li|br ?/?|/h\d|/tr|/div)>', '\n', html or '')
    t = re.sub(r'<img[^>]*?alt="([^"]*)"[^>]*>', r'[figure : \1]', t)
    t = re.sub(r'<img[^>]*>', '[figure]', t)
    t = html_lib.unescape(re.sub(r'<[^>]+>', '', t)).replace('\xa0', ' ')
    return re.sub(r'\s*\n\s*', '\n', re.sub(r'[ \t]+', ' ', t)).strip()


def _html(objet, champ='content'):
    return lisible(((objet or {}).get(champ) or {}).get('html'))


def _nombre(x):
    return f'{x:g}'.replace('.', ',')


def _pluriel(n, mot):
    return f'{n} {mot}{"s" if n > 1 else ""}'


def _question(q, repere, solutions, reussite):
    meta = q.get('meta') or {}
    details = [x for x in (f"{_nombre(q['points'])} pt" if q.get('points') else '', DIFFICULTES.get(meta.get('difficulty'), ''),
                           reussite) if x]
    lignes = [f"{repere} {'(' + ' ; '.join(details) + ') ' if details else ''}{_html(q)}".rstrip()]
    if meta.get('theorems'):
        lignes.append('   Théorèmes : ' + ' ; '.join(meta['theorems']))
    if solutions:
        for champ, nom in (('hint', 'Indication'), ('solution', 'Solution')):
            if _html(q, champ):
                lignes.append(f'   {nom} : ' + _html(q, champ))
    return '\n'.join(lignes)


def en_texte(structure, solutions=False, reussites=None):
    """json_content → texte numéroté comme sur le site (la numérotation repart à chaque partie)."""
    reussites, out, n = reussites or {}, [], 0
    for s in (structure or {}).get('sections') or []:
        out.append(f"## {s.get('title', '')}\n{_html(s)}")
        out += [f"### {ss.get('title', '')}\n{_html(ss)}" for ss in s.get('subSections') or []]
    for b in (structure or {}).get('blocks') or []:
        if b.get('type') == 'section':
            n = 0
            out.append(f"## {_html(b)}" + (f" ({_nombre(b['points'])} pt)" if b.get('points') else ''))
        elif b.get('type') == 'question':
            n += 1
            subs = b.get('subQuestions') or []
            out.append(_question(b, f'{n}.', solutions, '' if subs else reussites.get(str(b.get('id')), '')))
            for k, s in enumerate(subs):
                out.append(_question(s, f'   {chr(97 + k % 26)})', solutions, reussites.get(f"{b.get('id')}.{s.get('id')}", '')))
        elif _html(b):
            out.append(_html(b))
    return '\n'.join(out)


def _paginer(texte, page):
    pages, reste = [], texte
    while len(reste) > PAGE:
        coupe = reste.rfind('\n', PAGE // 2, PAGE)
        coupe = PAGE if coupe < 0 else coupe
        pages.append(reste[:coupe])
        reste = reste[coupe:].lstrip('\n')
    pages.append(reste)
    if page > len(pages):
        raise Demande(f'Il n’y a que {_pluriel(len(pages), "page")}.')
    suite = f'\n\n[Page {page} sur {len(pages)}. Suite : page={page + 1}.]' if page < len(pages) else ''
    return pages[page - 1] + suite


# ── Paramètres ──
def _cle(nom):
    from apps.things.search_text import normalize
    return normalize(nom)


def _choisir(nom, objets, quoi):
    """L'objet dont le nom correspond (accents et casse ignorés ; un morceau du nom suffit s'il est sans ambiguïté)."""
    cle = _cle(nom)
    exacts = [o for o in objets if _cle(o.name) == cle]
    proches = exacts or [o for o in objets if cle in _cle(o.name)]
    if len(proches) != 1:
        raise Demande(f'{quoi} « {nom} » : choisis parmi : ' + ' ; '.join(o.name for o in (proches or objets)) + '.')
    return proches[0]


def _niveau(p, obligatoire=False):
    from apps.caracteristics.models import ClassLevel
    from apps.caracteristics.programme import PROGRAMME, nom_niveau_actuel
    nom = (p.get('niveau') or '').strip()
    niveaux = list(ClassLevel.objects.filter(name__in=list(PROGRAMME)).order_by('id'))
    if nom:
        return _choisir(nom_niveau_actuel(nom), niveaux, 'Niveau')
    if obligatoire:
        raise Demande('Précise le niveau : ' + ' ; '.join(x.name for x in niveaux) + '.')
    return None


def _chapitres(p, niveau):
    """Chapitres demandés : un seul si le niveau est donné, sinon tous ceux de ce nom."""
    from apps.caracteristics.models import Chapter
    from apps.caracteristics.programme import chapitres_du_niveau
    nom = (p.get('chapitre') or '').strip()
    if not nom:
        return []
    if niveau is not None:
        return [_choisir(nom, chapitres_du_niveau(niveau), f'Chapitre ({niveau.name})')]
    trouves = [c for c in Chapter.objects.all() if _cle(nom) in _cle(c.name)]
    if not trouves:
        raise Demande(f'Aucun chapitre ne s’appelle « {nom} ». Précise le niveau pour voir ses chapitres.')
    return trouves


def _entier(p, nom, defaut=None):
    v = str(p.get(nom) or '').strip()
    if not v:
        return defaut
    if not v.isdigit() or not 0 < int(v) < 2 ** 31:
        raise Demande(f'« {nom} » : un nombre entier.')
    return int(v)


# ── Résultats ──
def _taux(q):
    return round(q['score'] / q['n'] * 100)


def _resume(q):
    return f"{_taux(q)} % de réussite, {len(q['eleves'])} élèves" if len(q['eleves']) >= MIN_ELEVES else ''


# ── Brouillons ──
def _brouillons():
    """Brouillons à valider et rejetés, sans leurs figures : (id, état, fiche, version modifiée à la main ou None)."""
    from .models import IAJob
    etats = {IAJob.PRET: 'à valider', IAJob.ERREUR: 'à valider', IAJob.EN_ATTENTE: 'en préparation',
             IAJob.EN_COURS: 'en préparation', IAJob.REJETE: 'rejeté'}
    for pk, statut, fiches, editions in (IAJob.objects.filter(kind=IAJob.IMPORT, status__in=list(etats)).order_by('-id')
                                         .values_list('id', 'status', 'result__fiches', 'result__editions')):
        for f in fiches if isinstance(fiches, list) else []:
            if isinstance(f, dict) and f.get('type') in ('exercice', 'examen', 'lecon'):
                e = editions.get(f.get('cle')) if isinstance(editions, dict) else None
                yield pk, etats[statut], f, e if isinstance(e, dict) else None


def _structure_fiche(f, edition):
    from apps.things.importing import to_structure
    if edition and edition.get('json_content'):
        return edition['json_content']
    try:
        return to_structure(f)
    except Exception:  # brouillon mal formé (en erreur) : le dire plutôt que d'échouer
        raise Demande('Ce brouillon est incomplet : il ne peut pas être lu.')


def _infos_fiche(f, e):
    from .pipeline import DIFF_FICHE
    e = e or {}
    return {'titre': e.get('title') or f.get('titre') or '', 'niveaux': e.get('niveaux') or f.get('niveaux') or [],
            'chapitres': e.get('chapitres') or f.get('chapitres') or [],
            'difficulte': DIFF_FICHE.get(e.get('difficulty')) or f.get('difficulte') or ''}


def _chercher_brouillons(mots, niveau, chapitres, genre):
    from apps.things.search_text import build_search_text
    noms = {_cle(c.name) for c in chapitres}
    lignes = []
    for pk, etat, f, e in _brouillons():
        i = _infos_fiche(f, e)
        if genre and {'exercice': 'exercise', 'examen': 'exam', 'lecon': 'lesson'}[f['type']] != genre:
            continue
        if niveau is not None and niveau.name not in i['niveaux'] or noms and not noms & {_cle(c) for c in i['chapitres']}:
            continue
        corps = (e or {}).get('json_content') or {k: f.get(k) for k in ('blocs', 'sections')}
        texte = build_search_text(i['titre'], corps) + ' ' + _cle(' '.join(i['niveaux'] + i['chapitres'] + [f.get('credit') or '']))
        if all(m in texte for m in mots):
            lignes.append(f"- brouillon={pk} · {NOMS_TYPES[f['type']]} « {i['titre']} » · {', '.join(i['niveaux'])} · "
                          f"{', '.join(i['chapitres'])} · {i['difficulte'] or 'sans difficulté'} · {etat}"
                          + (' · modifié à la main' if e else ''))
    return lignes


# ── Les quatre questions ──
def chercher(p):
    from apps.things.models import Content
    from apps.things.numeros import contenus_numero, numero_cherche
    from apps.things.search_text import normalize
    from apps.things.views import _search
    q = (p.get('q') or '').strip()[:150]
    niveau, page = _niveau(p), _entier(p, 'page', 1)
    chapitres = _chapitres(p, niveau)
    genre = (p.get('type') or '').strip()
    if genre and genre not in TYPES:
        raise Demande('« type » : exercice, devoir ou lecon.')
    genre = TYPES.get(genre)
    etat = p.get('etat') or 'tous'
    if etat not in ('tous', 'publies', 'brouillons'):
        raise Demande('« etat » : tous, publies ou brouillons.')
    parties = []
    if etat != 'brouillons':
        qs = Content.objects.all()
        if genre:
            qs = qs.filter(type=genre)
        if niveau is not None:
            qs = qs.filter(class_levels=niveau)
        if chapitres:
            qs = qs.filter(chapters__in=chapitres)
        numero = numero_cherche(q) if q else None
        numerotes = contenus_numero(numero, genre, [niveau.id] if niveau else (), [c.id for c in chapitres]) if numero else None
        if numerotes is not None and numerotes.exists():
            qs = qs.filter(pk__in=numerotes).order_by('-id')
        elif q:
            qs = _search(qs, q).order_by('_search_rank', '-id')
        else:
            qs = qs.order_by('-id')
        ids = list(dict.fromkeys(qs.values_list('id', flat=True)))
        ici = ids[(page - 1) * RESULTATS:page * RESULTATS]
        objets = {c.id: c for c in Content.objects.filter(pk__in=ici).defer('json_content', 'search_text')
                  .prefetch_related('class_levels', 'chapters', 'enseignants', 'numeros__chapter')}
        lignes = []
        for c in (objets[i] for i in ici):
            numeros = ', '.join(sorted({f'n° {n.numero}' for n in c.numeros.all()}))
            lignes.append(' · '.join(x for x in (
                f'- id={c.id}', f"{NOMS_TYPES[c.type]} {numeros}".strip() + f' « {c.title} »',
                ', '.join(x.name for x in c.class_levels.all()), ', '.join(x.name for x in c.chapters.all()),
                DIFFICULTES.get(c.difficulty, ''), ', '.join(e.nom_affiche for e in c.enseignants.all()),
                'examen national' if c.is_national_exam else '') if x))
        suite = f' (page {page} ; suite : page={page + 1})' if len(ids) > page * RESULTATS else ''
        parties.append(f'## Publiés : {len(ids)}{suite}\n' + ('\n'.join(lignes) or 'Aucun.'))
    if etat != 'publies' and page == 1:
        lignes = _chercher_brouillons(normalize(q).split()[:6], niveau, chapitres, genre)
        plus = f'\n… et {len(lignes) - 60} autres : précise la recherche.' if len(lignes) > 60 else ''
        parties.append(f'## Brouillons, pas en ligne : {len(lignes)}\n' + ('\n'.join(lignes[:60]) or 'Aucun.') + plus)
    if q:
        parties.append('Tous les mots doivent être présents : si rien ne correspond, essaie moins de mots ou seulement le chapitre.')
    return '\n\n'.join(parties)


def contenu(p):
    from apps.things.models import Content
    from apps.skilliq.constats import par_question
    pk, brouillon, solutions = _entier(p, 'id'), _entier(p, 'brouillon'), p.get('solutions') == '1'
    if (pk is None) == (brouillon is None):
        raise Demande('Donne « id » (contenu publié) ou « brouillon », tels que la recherche les affiche.')
    if brouillon is not None:
        parties = []
        for numero, etat, f, e in _brouillons():
            if numero == brouillon:
                i = _infos_fiche(f, e)
                parties.append(f"# {i['titre']}\nBrouillon {etat}{', modifié à la main par le professeur' if e else ''} · "
                               f"{NOMS_TYPES[f['type']]} · {', '.join(i['niveaux'])} · {', '.join(i['chapitres'])} · {i['difficulte']}\n\n"
                               + en_texte(_structure_fiche(f, e), solutions))
        if not parties:
            raise Demande('Brouillon introuvable (peut-être déjà publié : cherche-le par son titre).')
        return '\n\n'.join(parties)
    c = Content.objects.filter(pk=pk).prefetch_related('class_levels', 'chapters', 'enseignants').first()
    if c is None:
        raise Demande('Contenu introuvable.')
    questions, eleves = par_question({c.id: c})
    tete = [f'# {c.title}', ' · '.join(x for x in (
        NOMS_TYPES[c.type], ', '.join(x.name for x in c.class_levels.all()), ', '.join(x.name for x in c.chapters.all()),
        DIFFICULTES.get(c.difficulty, ''), f'{c.duration_minutes} min' if c.duration_minutes else '',
        ', '.join(e.nom_affiche for e in c.enseignants.all())) if x),
        f'En ligne : https://fidni.fr/{CHEMINS[c.type]}/{c.id} · {_pluriel(c.view_count or 0, "vue")}'
        + (f' · {len(eleves)} élèves ont évalué leurs réponses' if len(eleves) >= MIN_ELEVES else '')]
    return '\n'.join(tete) + '\n\n' + en_texte(c.json_content, solutions, {chemin: _resume(q) for (_, chemin), q in questions.items()})


def resultats(p):
    from apps.skilliq.constats import constats
    niveau = _niveau(p, True)
    if not (p.get('chapitre') or '').strip():
        raise Demande('Précise le chapitre (« panorama » donne tout le niveau).')
    chapitre = _chapitres(p, niveau)[0]
    c = constats(chapitre, niveau, MIN_ELEVES)
    out = [f'# {chapitre.name} — {niveau.name}', f"{_pluriel(c['eleves'], 'élève')} ont évalué des questions de ce chapitre."
           if c['eleves'] >= MIN_ELEVES else 'Trop peu d’élèves ont travaillé ce chapitre pour en tirer une conclusion.']
    if c['questions']:
        out.append('\n## Questions les moins réussies')
        for q in c['questions']:
            out.append(f"- {q['reussite']} % ({q['eleves']} élèves"
                       + (f", solution « pas comprise » {q['incompris']} fois" if q['incompris'] else '')
                       + f") · id={q['id']} « {q['titre']} »\n  {q['enonce']}"
                       + (f"\n  Théorèmes : {' ; '.join(q['theoremes'])}" if q['theoremes'] else ''))
    if c['theoremes']:
        out.append('\n## Théorèmes les moins réussis')
        out += [f"- {t['reussite']} % ({t['eleves']} élèves) : {t['theoreme']}" for t in c['theoremes']]
    for cle, titre in (('quiz', 'Quiz du cours : questions les plus ratées'),
                       ('approfondissement', 'Quiz d’approfondissement : questions les plus ratées')):
        if c[cle]:
            out.append(f'\n## {titre}')
            out += [f"- {q['reussite']} % sur {q['eleves']} passages : {q['question']}\n  Bonne réponse : « {q['bonne']} »"
                    + (f" ; erreur la plus fréquente : « {q['piege']} »" if q['piege'] else '') for q in c[cle]]
    if c['eleves'] >= MIN_ELEVES and len(out) == 2:
        out.append('Aucune question sous 70 % de réussite pour l’instant.')
    return '\n'.join(out)


def panorama(p):
    from apps.caracteristics.programme import chapitres_du_niveau
    from apps.skilliq.constats import par_question
    from apps.things.models import Content
    niveau = _niveau(p, True)
    contenus = {c.id: c for c in Content.objects.filter(class_levels=niveau).prefetch_related('chapters')
                .only('id', 'type', 'title', 'author_id', 'json_content')}
    enonces = {}
    questions, eleves = par_question(contenus, enonces)
    neuf = lambda: {'n': 0.0, 'score': 0.0, 'eleves': set()}
    par_chapitre, theoremes = defaultdict(neuf), defaultdict(neuf)
    chapitres_de = {pk: {c.id for c in contenu_.chapters.all()} for pk, contenu_ in contenus.items()}
    nombres = defaultdict(lambda: defaultdict(int))
    for pk, ids in chapitres_de.items():
        for ch in ids:
            nombres[ch][contenus[pk].type] += 1
    for (pk, chemin), q in questions.items():
        cibles = [par_chapitre[ch] for ch in chapitres_de[pk]] + [theoremes[t] for t in enonces[pk][chemin][1]]
        for cible in cibles:
            cible['n'] += q['n']
            cible['score'] += q['score']
            cible['eleves'] |= q['eleves']
    attente = defaultdict(int)
    for _, etat, f, e in _brouillons():
        i = _infos_fiche(f, e)
        if etat != 'rejeté' and niveau.name in i['niveaux']:
            for nom in i['chapitres']:
                attente[_cle(nom)] += 1
    out = [f'# {niveau.name} : {_pluriel(len(contenus), "contenu")} en ligne',
           f"{_pluriel(len(eleves), 'élève')} ont évalué des questions." if len(eleves) >= MIN_ELEVES else 'Presque aucun résultat d’élève.',
           '', '| Chapitre (ordre du programme) | Leçons | Exercices | Devoirs | Brouillons | Élèves | Réussite |', '|---|---|---|---|---|---|---|']
    for ch in chapitres_du_niveau(niveau):
        r, n = par_chapitre[ch.id], nombres[ch.id]
        assez = len(r['eleves']) >= MIN_ELEVES
        out.append(f"| {ch.name} | {n['lesson']} | {n['exercise']} | {n['exam']} | {attente[_cle(ch.name)]} | "
                   f"{len(r['eleves']) if assez else '—'} | {f'{_taux(r)} %' if assez else '—'} |")
    faibles = sorted(((_taux(t), len(t['eleves']), nom) for nom, t in theoremes.items() if len(t['eleves']) >= MIN_ELEVES))[:12]
    if faibles:
        out += ['', '## Théorèmes, en commençant par les moins réussis', *(f'- {r} % ({n} élèves) : {nom}' for r, n, nom in faibles)]
    out += ['', 'Un devoir est compté dans le dernier chapitre dont il a besoin. La réussite vient des auto-évaluations des '
            'élèves (réussi, en partie, à revoir), pas d’une note.']
    return '\n'.join(out)


QUESTIONS = {'chercher': chercher, 'contenu': contenu, 'resultats': resultats, 'panorama': panorama}


@api_view(['GET'])
@authentication_classes([SessionAtelier])
@permission_classes([IsSuperuser])
def lecture(request, question):
    if question not in QUESTIONS:
        return Response(status=404)
    p = request.query_params
    try:
        texte = lecture_seule(QUESTIONS[question])(p)
        if question != 'chercher':
            texte = _paginer(texte, _entier(p, 'page', 1))
    except Demande as exc:
        return Response({'detail': str(exc)}, status=400)
    return Response({'texte': texte}, headers={'Cache-Control': 'no-store'})
