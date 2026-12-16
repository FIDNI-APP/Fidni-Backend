"""Pages par niveau et par chapitre (apps/caracteristics/hubs.py) : API, page pré-remplie, sitemap, liens."""
import json
import os
import re
import sys
import tempfile

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BACKEND + '/src')
sys.path.insert(0, BACKEND)
DB = os.path.join(tempfile.gettempdir(), 'fidni-hubs.sqlite3')
os.environ.update({'DJANGO_SETTINGS_MODULE': 'config.settings', 'DJANGO_ENV': 'development', 'DB_ENGINE': 'sqlite',
                   'SQLITE_PATH': DB, 'AWS_STORAGE_ENABLED': 'false'})
if os.path.exists(DB):
    os.remove(DB)
import django  # noqa: E402
django.setup()
from django.core.management import call_command  # noqa: E402
call_command('migrate', verbosity=0)
import runpy  # noqa: E402
runpy.run_path(os.path.join(BACKEND, 'tests', 'base_tables.py'))
from django.conf import settings  # noqa: E402
from django.contrib.auth.models import User  # noqa: E402
from django.test import Client  # noqa: E402
from apps.caracteristics.models import Chapter, ClassLevel, Subject  # noqa: E402
from apps.things.models import Content  # noqa: E402
import config.seo as seo  # noqa: E402

settings.ALLOWED_HOSTS = ['*']
settings.FRONTEND_URL = 'https://fidni.fr'
results = []


def check(name, ok, detail=''):
    results.append(bool(ok))
    print(('OK   ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail and not ok else ''))


INDEX = ('<!doctype html><html lang="fr"><head><title>Fidni</title><meta name="title" content="Fidni" />'
         '<meta name="description" content="Générique" /><meta name="robots" content="index, follow" />'
         '<meta name="googlebot" content="index, follow" /></head><body><div id="root"></div></body></html>')
seo._index_cache.update(html=INDEX, at=10 ** 12)

u = User.objects.create_user('auteur', 'a@x.fr', 'x')
sm2 = ClassLevel.objects.get(name='2ème Bac SM')
pc2 = ClassLevel.objects.get(name='2ème Bac PC/SVT')
maths = Subject.objects.get(name='Mathématiques')
lim = Chapter.objects.get(name='Limites et continuité', class_levels=sm2)
suites = Chapter.objects.filter(class_levels=sm2, name__icontains='suites').first()


def make(kind, title, chapter):
    c = Content.objects.create(type=kind, title=title, author=u, subject=maths, json_content={'version': '2.1', 'blocks': []})
    c.class_levels.add(sm2)
    c.chapters.add(chapter)
    return c


e1, e2 = make('exercise', 'Prolongement par continuité', lim), make('exercise', 'Théorème des valeurs intermédiaires', lim)
e3 = make('exercise', 'Suite récurrente', suites)
lesson = make('lesson', 'Cours : limites et continuité', lim)
cl = Client()

# ── API
r = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm'})
check('API niveau : 200', r.status_code == 200, r.status_code)
d = r.json()
check('niveau : compte et textes', d['count'] == 3 and d['h1'] == 'Exercices corrigés de maths – 2ème Bac SM'
      and '2 Bac SM' in d['title'] and d['indexable'], d)
# Ordre du programme officiel du niveau (apps/caracteristics/programme.py), pas l'ordre des id.
from apps.caracteristics.programme import rang  # noqa: E402
RANG_SM2 = rang('2ème Bac SM')
check('niveau : chapitres avec contenu seulement, comptés, dans l’ordre du programme',
      [(c['name'], c['count']) for c in d['chapters']] == sorted([(lim.name, 2), (suites.name, 1)], key=lambda x: RANG_SM2[x[0]]), d['chapters'])
check('niveau : lien vers les cours du même niveau', [x['url'] for x in d['related']] == ['/lessons/niveau/2eme-bac-sm'], d['related'])

r = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm', 'chapter': 'limites-et-continuite'})
d = r.json()
check('chapitre : 2 exercices, titre de recherche', r.status_code == 200 and d['count'] == 2
      and d['title'].startswith('Limites et continuité – Exercices corrigés 2ème Bac SM'), d)
check('chapitre : identifiants pour filtrer la liste', d['level']['id'] == sm2.id and d['chapter']['id'] == lim.id)
check('chapitre : lien vers le cours du chapitre', d['related'] == [
    {'section': 'lessons', 'label': 'Cours', 'count': 1, 'url': '/lessons/niveau/2eme-bac-sm/limites-et-continuite'}], d['related'])
check('niveau inconnu : 404', cl.get('/api/hubs/', {'section': 'exercises', 'level': 'cm2'}).status_code == 404)
check('chapitre inconnu : 404', cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm', 'chapter': 'zzz'}).status_code == 404)
d = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-pc-svt'}).json()
check('niveau sans contenu : consultable mais non indexable', d['count'] == 0 and not d['indexable'], d)
# « 2ème Bac PC » renommé « 2ème Bac PC/SVT » (12/10/2026) : le « / » sépare les mots, l'ancienne adresse redirige.
check('niveau PC/SVT : nom et adresse', d['level']['name'] == '2ème Bac PC/SVT' and d['level']['slug'] == '2eme-bac-pc-svt'
      and '2 Bac PC/SVT' in d['title'], (d.get('level'), d.get('title')))
r = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-pc'})
check('ancienne adresse du niveau PC : redirect seul vers PC/SVT',
      r.status_code == 200 and r.json() == {'redirect': '/exercises/niveau/2eme-bac-pc-svt'}, (r.status_code, r.content[:200]))
r = cl.get('/api/hubs/', {'section': 'lessons', 'level': '2eme-bac-pc', 'chapter': 'limites-et-continuite'})
check('ancienne adresse d’un chapitre du PC : même chapitre au niveau PC/SVT',
      r.json() == {'redirect': '/lessons/niveau/2eme-bac-pc-svt/limites-et-continuite'}, r.content[:200])
r = cl.get('/seo/hub/exercises/2eme-bac-pc/')
check('page pré-remplie de l’ancienne adresse du PC : 301',
      r.status_code == 301 and r['Location'].endswith('/exercises/niveau/2eme-bac-pc-svt'), (r.status_code, r.get('Location')))

# ── Pages pré-remplies
r = cl.get('/seo/hub/exercises/2eme-bac-sm/limites-et-continuite/')
page = r.content.decode()
check('page chapitre : 200', r.status_code == 200, r.status_code)
check('page chapitre : titre, canonique, H1', '<title>Limites et continuité – Exercices corrigés 2ème Bac SM (2 Bac SM) | Fidni</title>' in page
      and 'href="https://fidni.fr/exercises/niveau/2eme-bac-sm/limites-et-continuite"' in page
      and '<h1 style="font-size:28px">Limites et continuité : exercices corrigés – 2ème Bac SM</h1>' in page, page[:900])
check('page chapitre : liens vers chaque exercice', f'href="/exercises/{e1.id}"' in page and f'href="/exercises/{e2.id}"' in page
      and f'href="/exercises/{e3.id}"' not in page)
check('page chapitre : autres chapitres et cours', 'href="/exercises/niveau/2eme-bac-sm/' + suites.name.lower().replace(' ', '-').replace('é', 'e') in page
      or '/exercises/niveau/2eme-bac-sm/' in page.split('Autres chapitres')[1], 'Autres chapitres')
check('page chapitre : fil d’Ariane schema.org', '"@type": "BreadcrumbList"' in page and '"@type": "CollectionPage"' in page)
r = cl.get('/seo/hub/exercises/2eme-bac-pc-svt/')
check('page sans contenu : noindex', r.status_code == 200 and 'content="noindex"' in r.content.decode())
check('page inconnue : 404', cl.get('/seo/hub/exercises/cm2/').status_code == 404)

# ── Page d'exercice : fil d'Ariane en liens et exercices voisins
page = cl.get(f'/seo/exercises/{e1.id}/').content.decode()
check('exercice : fil d’Ariane vers niveau et chapitre', 'href="/exercises/niveau/2eme-bac-sm"' in page
      and 'href="/exercises/niveau/2eme-bac-sm/limites-et-continuite"' in page, page[:1500])
check('exercice : exercices du même chapitre', f'href="/exercises/{e2.id}"' in page and f'href="/exercises/{e3.id}"' not in page)
ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page)]
crumbs = [x for x in (ld[0] if ld and isinstance(ld[0], list) else ld) if x.get('@type') == 'BreadcrumbList']
check('exercice : BreadcrumbList complète', crumbs and [i['name'] for i in crumbs[0]['itemListElement']]
      == ['Accueil', 'Exercices corrigés', '2ème Bac SM', 'Limites et continuité', 'Prolongement par continuité'], ld)

# ── Listes, accueil, sitemap
page = cl.get('/seo/page/exercises/').content.decode()
check('liste : niveau et chapitre en liens', '<a href="/exercises/niveau/2eme-bac-sm">2ème Bac SM</a>' in page
      and '<a href="/exercises/niveau/2eme-bac-sm/limites-et-continuite">' in page)
page = cl.get('/seo/page/home/').content.decode()
check('accueil : liens par niveau', 'href="/exercises/niveau/2eme-bac-sm"' in page and 'href="/lessons/niveau/2eme-bac-sm"' in page
      and '2eme-bac-pc-svt' not in page)
xml = cl.get('/sitemap.xml').content.decode()
check('sitemap : hubs avec contenu', 'https://fidni.fr/exercises/niveau/2eme-bac-sm/limites-et-continuite</loc>' in xml
      and 'https://fidni.fr/lessons/niveau/2eme-bac-sm</loc>' in xml and '2eme-bac-pc-svt' not in xml)

# ── Examens : section devoirs / section nationaux (le filtre était ignoré : paramètre mal nommé)
ds = make('exam', 'Devoir surveillé n° 1', lim)
bac = make('exam', 'Examen national 2019', lim)
bac.is_national_exam, bac.national_year = True, 2019
bac.save()
ids = lambda r: {x['id'] for x in r.json().get('results', [])}  # noqa: E731
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'true'})
check('examens nationaux seulement', ids(r) == {bac.id}, ids(r))
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'false'})
check('section Examens : devoirs seulement', ids(r) == {ds.id}, ids(r))
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'true', 'national_year_min': 2020})
check('année du Bac : filtre', ids(r) == set(), ids(r))
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'true', 'national_year_min': 2015, 'national_year_max': 2019})
check('année du Bac : intervalle', ids(r) == {bac.id}, ids(r))

# ── Dossiers (10/10/2026) : Maths › niveau › chapitre ; Bac national par année
from apps.interactions.models import Complete  # noqa: E402
from django.contrib.contenttypes.models import ContentType  # noqa: E402
from rest_framework.test import APIClient as _API  # noqa: E402
sm2_chapters = list(Chapter.objects.filter(class_levels=sm2))
d = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm'}).json()
fold = {f['id']: f for f in d['folders']}
check('dossiers : TOUS les chapitres du niveau, vides compris', set(fold) == {c.id for c in sm2_chapters}
      and len(d['folders']) == len(sm2_chapters), len(d['folders']))
check('dossiers : contenus comptés, 0 pour un chapitre vide', fold[lim.id]['count'] == 2 and fold[suites.id]['count'] == 1
      and sum(f['count'] == 0 for f in d['folders']) == len(sm2_chapters) - 2, [(f['name'], f['count']) for f in d['folders']])
check('dossiers : lien, slug, sous-domaine', fold[lim.id]['url'] == '/exercises/niveau/2eme-bac-sm/limites-et-continuite'
      and fold[lim.id]['slug'] == 'limites-et-continuite' and fold[lim.id]['subfield'] == 'Analyse', fold[lim.id])
ranks = [RANG_SM2[f['name']] for f in d['folders']]
check('dossiers : dans l’ordre du programme officiel (champ ordre)', ranks == sorted(ranks)
      and all(f.get('ordre') == RANG_SM2[f['name']] for f in d['folders']), [(f['name'], f.get('ordre')) for f in d['folders']])
check('dossiers : champ aussi (mots d’un ancien dossier absorbé)', all(isinstance(f.get('aussi'), list) for f in d['folders']),
      [f.get('aussi') for f in d['folders']])
r = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm', 'chapter': 'denombrement'})
check('ancienne adresse (Dénombrement en 2ème Bac SM) : redirect seul vers Probabilités',
      r.status_code == 200 and r.json() == {'redirect': '/exercises/niveau/2eme-bac-sm/probabilites'}, (r.status_code, r.content[:200]))
r = cl.get('/seo/hub/exercises/2eme-bac-sm/denombrement/')
check('page pré-remplie d’une ancienne adresse : 301 vers le nouveau dossier',
      r.status_code == 301 and r['Location'].endswith('/exercises/niveau/2eme-bac-sm/probabilites'), (r.status_code, r.get('Location')))
r = cl.get('/api/contents/', {'type': 'exercise', 'class_levels': sm2.id})
rows = r.json().get('results', r.json()) if r.status_code == 200 else []
check('liste : chaque chapitre d’une carte porte ses niveaux (levels)', bool(rows) and all(
    isinstance(ch.get('levels'), list) and ch['levels'] for row in rows for ch in row.get('chapters', [])),
    [row.get('chapters') for row in rows][:2])
r = cl.get('/api/hubs/', {'section': 'lessons', 'level': '1ere-bac-sm', 'chapter': 'calcul-trigonometrique'})
check('ancienne adresse de 1ère (chapitre scindé) : redirect vers le nouveau dossier',
      r.status_code == 200 and r.json() == {'redirect': '/lessons/niveau/1ere-bac-sm/trigonometrie-formules-de-transformation'},
      (r.status_code, r.content[:200]))
check('dossiers : pas de « mine » pour un visiteur', all('mine' not in f for f in d['folders']))
check('dossiers : matière unique nommée', d['subject'] == 'Mathématiques', d.get('subject'))
eleve_d = User.objects.create_user('eleve_dossiers', 'ed@x.fr', 'x')
ct_c = ContentType.objects.get_for_model(Content)
Complete.objects.create(user=eleve_d, content_type=ct_c, object_id=str(e1.id), status='success')
Complete.objects.create(user=eleve_d, content_type=ct_c, object_id=str(e3.id), status='review')
api_e = _API(); api_e.force_authenticate(eleve_d)
fold = {f['id']: f for f in api_e.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm'}).json()['folders']}
check('dossiers : ce que l’élève a terminé, par chapitre', fold[lim.id]['mine'] == {'done': 1, 'success': 1}
      and fold[suites.id]['mine'] == {'done': 1, 'success': 0}, (fold[lim.id].get('mine'), fold[suites.id].get('mine')))
fold = {f['id']: f for f in cl.get('/api/hubs/', {'section': 'exams', 'level': '2eme-bac-sm'}).json()['folders']}
check('dossiers devoirs : sans les sujets du Bac national', fold[lim.id]['count'] == 1, fold[lim.id])
d = cl.get('/api/hubs/', {'section': 'exams', 'level': '2eme-bac-sm', 'chapter': 'limites-et-continuite'}).json()
check('dossier de chapitre : même forme que la page du chapitre', d['chapter']['id'] == lim.id and len(d['folders']) == len(sm2_chapters))

r = cl.get('/api/hubs/niveaux/', {'section': 'exercises'})
lv = r.json().get('levels', []) if r.status_code == 200 else []
by = {x['slug']: x for x in lv}
check('niveaux : 200, ordre du programme', r.status_code == 200 and [x['name'] for x in lv]
      == list(ClassLevel.objects.order_by('order').values_list('name', flat=True)), [x.get('name') for x in lv])
check('niveaux : contenus et chapitres remplis', by['2eme-bac-sm']['count'] == 3 and by['2eme-bac-sm']['chapters_filled'] == 2
      and by['2eme-bac-sm']['chapters_total'] == len(sm2_chapters) and by['2eme-bac-sm']['url'] == '/exercises/niveau/2eme-bac-sm',
      by.get('2eme-bac-sm'))
check('niveaux : niveau vide à 0', by['2eme-bac-pc-svt']['count'] == 0 and by['2eme-bac-pc-svt']['chapters_filled'] == 0, by.get('2eme-bac-pc-svt'))
check('niveaux : matière et rubrique', r.json()['subject'] == 'Mathématiques' and r.json()['type'] == 'exercise')
ex_lv = {x['slug']: x for x in cl.get('/api/hubs/niveaux/', {'section': 'exams'}).json()['levels']}
check('niveaux devoirs : sans le Bac national', ex_lv['2eme-bac-sm']['count'] == 1, ex_lv['2eme-bac-sm'])
check('niveaux : rubrique inconnue → 404', cl.get('/api/hubs/niveaux/', {'section': 'zzz'}).status_code == 404)

bac2 = make('exam', 'Examen national 2023', lim)
bac2.is_national_exam, bac2.national_year = True, 2023
bac2.save()
bac2.class_levels.add(pc2)
sans = make('exam', 'Sujet national sans année', lim)
sans.is_national_exam = True
sans.save()
r = cl.get('/api/hubs/nationaux/')
years = r.json().get('years', []) if r.status_code == 200 else []
check('Bac national : une année par dossier, la plus récente d’abord, sans année à la fin',
      [(y['year'], y['count']) for y in years] == [(2023, 1), (2019, 1), (None, 1)], years)
check('Bac national : niveaux de chaque année', years and years[0]['levels'] == ['2ème Bac SM', '2ème Bac PC/SVT'], years[:1])
fil = r.json().get('filieres', []) if r.status_code == 200 else []
check('Bac national : filières dans l’ordre du programme, sujets et années de chacune',
      [(f['slug'], f['count'], [(y['year'], y['count']) for y in f['years']]) for f in fil]
      == [('2eme-bac-sm', 3, [(2023, 1), (2019, 1), (None, 1)]), ('2eme-bac-pc-svt', 1, [(2023, 1)])]
      and fil[0]['id'] == sm2.id and fil[0]['name'] == '2ème Bac SM', fil)
from django.core.cache import cache as _cache  # noqa: E402
_cache.clear()  # le sitemap est gardé une heure (cache_page)
xml = cl.get('/sitemap.xml').content.decode()
check('sitemap : une page par filière du Bac national', 'https://fidni.fr/exams/nationaux/2eme-bac-sm</loc>' in xml
      and 'https://fidni.fr/exams/nationaux/2eme-bac-pc-svt</loc>' in xml and 'https://fidni.fr/exams/nationaux/2023</loc>' in xml)
def _compte_chapitre(**extra):
    rows = cl.get('/api/chapters/', {'class_level[]': sm2.id, 'content_type': 'exam', **extra}).json()
    rows = rows.get('results', rows) if isinstance(rows, dict) else rows
    return next((c['content_count'] for c in rows if c['id'] == lim.id), None)


check('filtre Chapitre : compteurs du Bac national seul (national=1), des devoirs seuls (national=0)',
      (_compte_chapitre(national=1), _compte_chapitre(national=0), _compte_chapitre()) == (3, 1, 4),
      (_compte_chapitre(national=1), _compte_chapitre(national=0), _compte_chapitre()))
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'true', 'national_year': 'aucune'})
check('Bac national : sujets sans année (dossier à part)', ids(r) == {sans.id}, ids(r))
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'true', 'national_year': '2023'})
check('Bac national : une année', ids(r) == {bac2.id}, ids(r))
r = cl.get('/api/contents/', {'type': 'exam', 'is_national_exam': 'true', 'national_year': 'abc'})
check('Bac national : année invalide ignorée (pas d’erreur)', r.status_code == 200, r.status_code)
# Page des devoirs d'un niveau : nombre, texte et sitemap sans les sujets du Bac national (comme ses dossiers).
d = cl.get('/api/hubs/', {'section': 'exams', 'level': '2eme-bac-sm'}).json()
check('page des devoirs : compte sans le Bac national', d['count'] == 1, d['count'])
d = cl.get('/api/hubs/', {'section': 'exams', 'level': '2eme-bac-pc-svt'}).json()
check('niveau qui n’a que des sujets nationaux : pas de page de devoirs indexable', d['count'] == 0 and not d['indexable'], d['count'])
xml = cl.get('/sitemap.xml').content.decode()
check('sitemap : pas de page de devoirs pour un niveau sans devoir', '/exams/niveau/2eme-bac-pc-svt' not in xml)
page = cl.get('/seo/hub/exams/2eme-bac-sm/limites-et-continuite/').content.decode()
check('page pré-remplie des devoirs : sans les sujets du Bac national', f'href="/exams/{ds.id}"' in page
      and f'href="/exams/{bac.id}"' not in page)

# Contenu du niveau rangé dans aucun de ses chapitres : dossier « Sans chapitre », liste dédiée.
orphan = Content.objects.create(type='exercise', title='Exercice sans chapitre', author=u, subject=maths,
                                json_content={'version': '2.1', 'blocks': []})
orphan.class_levels.add(sm2)
other_level_ch = Chapter.objects.exclude(class_levels=sm2).first()
orphan2 = make('exercise', 'Exercice rangé dans un chapitre d’un autre niveau', other_level_ch)
d = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm'}).json()
check('dossier « Sans chapitre » : compté', d.get('unfiled') == 2, d.get('unfiled'))
r = cl.get('/api/contents/', {'type': 'exercise', 'class_levels[]': sm2.id, 'sans_chapitre': 'true'})
check('liste « Sans chapitre » : seulement ces contenus', ids(r) == {orphan.id, orphan2.id}, ids(r))
r = cl.get('/api/difficulty-counts/', {'content_type': 'exercise', 'class_levels[]': sm2.id, 'sans_chapitre': 'true'})
check('compteurs de difficulté « Sans chapitre »', r.status_code == 200 and sum(r.json().values()) == 0, r.content[:200])
d = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm', 'chapter': 'limites-et-continuite'}).json()
check('page de chapitre : pas de « Sans chapitre »', d.get('unfiled') == 0, d.get('unfiled'))

# Paramètres d'adresse étranges : jamais d'erreur 500 (« ² » passe isdigit() mais pas int()).
for q in ({'national_year': '²'}, {'national_year_min': '²'}, {'class_levels[]': '²'}, {'national_year': '٢٠٢٤'}):
    r = cl.get('/api/contents/', {'type': 'exam', **q})
    check(f'paramètre {q} : pas d’erreur', r.status_code == 200, r.status_code)
r = cl.get('/api/difficulty-counts/', {'content_type': 'exam', 'national_year': '²'})
check('compteurs : année « ² » sans erreur', r.status_code == 200, r.status_code)

rel = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm', 'chapter': 'limites-et-continuite'}).json()['related']
check('liens vers les devoirs : comptés sans le Bac national (comme leurs dossiers)',
      next((x['count'] for x in rel if x['section'] == 'exams'), None) == 1, rel)

# ── Compteur de vues (visiteurs comptés, une fois par 24 h ; robots et comptes maison exclus)
from django.core.cache import cache  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402
cache.clear()
NAV = {'HTTP_USER_AGENT': 'Mozilla/5.0 (Linux; Android 14) Chrome/128 Mobile', 'HTTP_CF_CONNECTING_IP': '41.1.2.3',
       'HTTP_ORIGIN': 'https://fidni.fr'}
vc = lambda: Content.objects.get(pk=e1.pk).view_count  # noqa: E731
v0 = vc()
r = cl.post(f'/api/contents/{e1.id}/view/', **NAV)
check('vue : visiteur non connecté compté', r.status_code == 200 and r.json()['counted'] and vc() == v0 + 1, (r.status_code, r.content[:120]))
r = cl.post(f'/api/contents/{e1.id}/view/', **NAV)
check('vue : même visiteur le même jour, pas recompté', not r.json()['counted'] and vc() == v0 + 1)
r = cl.post(f'/api/contents/{e1.id}/view/', **{**NAV, 'HTTP_CF_CONNECTING_IP': '41.9.9.9'})
check('vue : autre visiteur compté', r.json()['counted'] and vc() == v0 + 2)
r = cl.post(f'/api/contents/{e1.id}/view/', HTTP_USER_AGENT='Mozilla/5.0 (compatible; Googlebot/2.1)')
check('vue : robot non compté', not r.json()['counted'] and vc() == v0 + 2)
# 24/10/2026 : script qui change de navigateur à chaque requête, sans passer par une page du site.
r = cl.post(f'/api/contents/{e1.id}/view/', **{**NAV, 'HTTP_USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0) Chrome/128 Safari/537.36 x'})
check('vue : même IP, autre navigateur annoncé : pas recompté', not r.json()['counted'] and vc() == v0 + 2)
r = cl.post(f'/api/contents/{e1.id}/view/', **{**NAV, 'HTTP_CF_CONNECTING_IP': '41.7.7.7',
                                               'HTTP_USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0) Chrome/9999772709.0.0.0 Safari/537.36'})
check('vue : navigateur inventé (Chrome/9999772709) non compté', not r.json()['counted'] and vc() == v0 + 2)
r = cl.post(f'/api/contents/{e1.id}/view/', **{**{k: v for k, v in NAV.items() if k != 'HTTP_ORIGIN'}, 'HTTP_CF_CONNECTING_IP': '41.8.8.8'})
check('vue : appel direct de l’API (sans page de fidni.fr) non compté', not r.json()['counted'] and vc() == v0 + 2)
r = cl.post(f'/api/contents/{e1.id}/view/', **{**NAV, 'HTTP_CF_CONNECTING_IP': '41.6.6.6', 'HTTP_ORIGIN': 'https://autre-site.example'})
check('vue : depuis un autre site non comptée', not r.json()['counted'] and vc() == v0 + 2)
codes = {cl.post(f'/api/contents/{e1.id}/view/', **{**NAV, 'HTTP_CF_CONNECTING_IP': '41.5.5.5', 'HTTP_ORIGIN': 'https://autre-site.example'}).status_code for _ in range(125)}
check('vue : rafale depuis une IP freinée (429)', 429 in codes, codes)
eleve = User.objects.create_user('eleve_vues', 'ev@x.fr', 'x')
ac = APIClient(); ac.force_authenticate(eleve)
r = ac.post(f'/api/contents/{e1.id}/view/', **NAV)
check('vue : élève connecté compté', r.json()['counted'] and vc() == v0 + 3)
r = ac.post(f'/api/contents/{e1.id}/view/', **NAV)
check('vue : élève, une fois par 24 h', not r.json()['counted'] and vc() == v0 + 3)
adm = User.objects.create_superuser('admin_vues', 'av@x.fr', 'x')
aa = APIClient(); aa.force_authenticate(adm)
r = aa.post(f'/api/contents/{e1.id}/view/', **NAV)
check('vue : administrateur non compté', not r.json()['counted'] and vc() == v0 + 3)
from django.utils import timezone as _tz  # noqa: E402
from apps.things.models import ContentDailyView  # noqa: E402
dv = ContentDailyView.objects.filter(content=e1, date=_tz.localdate()).first()
check('vue : comptée aussi dans le jour (courbe du Pilotage)', dv is not None and dv.count == 3, dv and dv.count)

# ── Slugs exposés par l'API (liens de l'application)
r = cl.get(f'/api/class-levels/{sm2.id}/')
check('API niveaux : slug', r.status_code == 200 and r.json().get('slug') == '2eme-bac-sm', r.status_code)
r = cl.get('/api/contents/', {'type': 'exercise'})
item = next((x for x in r.json().get('results', []) if x['id'] == e1.id), None) if r.status_code == 200 else None
check('API contenus : slug des chapitres', item is not None and item['chapters'][0]['slug'] == 'limites-et-continuite', r.status_code)

# ── Programme officiel sur la page d'un chapitre (contenu propre à chaque chapitre)
from apps.caracteristics.hubs import programme_public  # noqa: E402
r = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm', 'chapter': 'limites-et-continuite'})
prog = r.json().get('programme') if r.status_code == 200 else None
check('programme : page d’un chapitre', bool(prog and prog['capacites'] and prog['theoremes']), (r.status_code, prog))
check('programme : clés publiques seulement',
      prog is not None and set(prog) == {'periode', 'heures', 'contenus', 'capacites', 'reperes', 'theoremes', 'hors_programme'},
      prog and sorted(prog))
r = cl.get('/api/hubs/', {'section': 'exercises', 'level': '2eme-bac-sm'})
check('programme : absent d’une page de niveau', r.status_code == 200 and r.json().get('programme') is None)
NOTES = re.compile(r'à vérifier|document|partition|\(\d+(?:\.\d+)+\)|^\d+(?:\.\d+)+', re.I)
leaks = []
for lv in ClassLevel.objects.all():
    for ch in Chapter.objects.filter(class_levels=lv):
        p = programme_public(lv, ch) or {}
        leaks += [f'{lv.name} › {ch.name} : {x}' for k in ('contenus', 'capacites', 'reperes', 'theoremes', 'hors_programme')
                  for x in p.get(k, []) if NOTES.search(x)]
        if p.get('periode') and NOTES.search(p['periode']):
            leaks.append(f'{lv.name} › {ch.name} : {p["periode"]}')
check('programme : aucune note de travail affichée (« à vérifier », renvois au document, numéros)', not leaks, leaks[:5])
sm1 = ClassLevel.objects.get(name='1ère Bac SM')
logique = Chapter.objects.filter(class_levels=sm1, name='Logique mathématique').first()
p1 = programme_public(sm1, logique) if logique else None
check('programme 1ère : repères indicatifs (pas de capacités officielles)', bool(p1 and p1['reperes'] and not p1['capacites']), p1)
html_hub = cl.get('/seo/hub/exercises/2eme-bac-sm/limites-et-continuite/').content.decode()
check('page pré-remplie du chapitre : « Au programme »', 'Au programme – Limites et continuité' in html_hub
      and 'Ce qu’il faut savoir faire' in html_hub)

print(f'{sum(results)}/{len(results)} vérifications réussies')
sys.exit(0 if all(results) else 1)
