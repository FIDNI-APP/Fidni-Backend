"""Entre amis, sans messagerie (04/12/2026, apps/messagerie/amis.py), sur une base SQLite jetable : envoyer un contenu
ou une question à des abonnés mutuels (notification « envoi »), défier des amis (défi du jour, quiz par chapitre ;
détail caché avant d'avoir fini ; « releve » une fois par personne), invitation « Avec des amis » (« salle »), refus
pour les non-mutuels, limites."""
import os
import runpy
import sys
import tempfile

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BACKEND + '/src')
sys.path.insert(0, BACKEND)
DB = os.path.join(tempfile.gettempdir(), 'fidni-amis.sqlite3')
os.environ.update({'DJANGO_SETTINGS_MODULE': 'config.settings', 'DJANGO_ENV': 'development', 'DB_ENGINE': 'sqlite',
                   'SQLITE_PATH': DB, 'AWS_STORAGE_ENABLED': 'false'})
os.environ.pop('REDIS_URL', None)
if os.path.exists(DB):
    os.remove(DB)
import django  # noqa: E402
django.setup()
from django.core.management import call_command  # noqa: E402
call_command('migrate', verbosity=0)
runpy.run_path(os.path.join(BACKEND, 'tests', 'base_tables.py'))
from django.conf import settings  # noqa: E402
from django.contrib.auth.models import User  # noqa: E402
from django.core.cache import cache  # noqa: E402
from django.test.utils import CaptureQueriesContext  # noqa: E402,F401
from rest_framework.test import APIClient  # noqa: E402
from apps.caracteristics.models import Chapter, ClassLevel, Subject  # noqa: E402
from apps.communaute.models import Abonnement  # noqa: E402
from apps.defis.models import Defi, TentativeDefi  # noqa: E402
from apps.defis.views import aujourdhui  # noqa: E402
from apps.messagerie import amis as A  # noqa: E402
from apps.messagerie.models import DefiAmis, Message  # noqa: E402
from apps.notifications.models import Notification  # noqa: E402
from apps.skilliq.models import SkillAssessment  # noqa: E402
from apps.things.models import Content  # noqa: E402

settings.ALLOWED_HOSTS = ['*']
results = []


def check(name, ok, detail=''):
    results.append(bool(ok))
    print(('OK   ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail and not ok else ''))


def client(u=None):
    c = APIClient()
    if u:
        c.force_authenticate(u)
    return c


def membre(nom):
    return User.objects.create_user(nom, f'{nom}@x.fr', 'Motdepasse-solide-42')


def lier(a, b):
    for x, y in ((a, b), (b, a)):
        Abonnement.objects.update_or_create(abonne=x, suivi=y, defaults={'statut': Abonnement.ACCEPTE})


def fil(a, b):
    """Les messages de la conversation directe entre a et b."""
    return list(Message.objects.filter(conversation__cle_directe=f'{min(a.id, b.id)}:{max(a.id, b.id)}').order_by('id'))


def notifs(u, kind):
    return list(Notification.objects.filter(recipient=u, kind=kind).order_by('id'))


cache.clear()
equipe = User.objects.create_user('equipe_a', 'e@x.fr', 'Motdepasse-solide-42', is_staff=True)
ali, badr, chama, emma = (membre(n) for n in ('ali', 'badr', 'chama', 'emma'))
lier(ali, badr)
lier(ali, emma)
Abonnement.objects.create(abonne=ali, suivi=chama, statut=Abonnement.ACCEPTE)  # ali suit chama, pas l'inverse
maths = Subject.objects.create(name='Maths A')
exo = Content.objects.create(type='exercise', title='Suites adjacentes', author=equipe, subject=maths, json_content={'blocks': [
    {'id': 'b1', 'type': 'question', 'content': {'html': '<p>Montrer que $u_n$ est croissante.</p>'}},
    {'id': 'b2', 'type': 'question', 'content': {'html': '<p>Soit $v_n = u_n + 1$.</p>'}, 'subQuestions': [
        {'id': 's1', 'content': {'html': '<p>Calculer $v_0$.</p>'}}]},
]})

print('--- Envoyer à un ami : une carte dans le fil de chaque ami')
r = client(ali).post('/api/amis/envoyer/', {'a': ['badr', 'emma'], 'genre': 'question', 'id': exo.id,
                                            'ancre': 'question-b2-s1'}, format='json')
check('Question envoyée à deux amis', r.status_code == 201 and r.json()['envoyes'] == 2
      and len(r.json()['conversations']) == 2, r.content[:200])
f = fil(ali, badr)
check('Dans le fil Ali–Badr : la carte de la question, avec son numéro et son lien',
      len(f) == 1 and f[0].type == 'partage' and f[0].auteur_id == ali.id and f[0].donnees.get('numero') == 'Question 2. a)'
      and f[0].donnees['contenu']['url'] == f'/exercises/{exo.id}#question-b2-s1' and f[0].texte == '',
      f and f[0].donnees)
check('Plus de notification « envoi » dans la cloche (le fil la remplace)', not notifs(badr, 'envoi'))
r = client(badr).get(f"/api/messagerie/conversations/{r.json()['conversations'][0]}/messages/")
check('Badr retrouve la carte dans le fil', r.status_code == 200 and r.json()['results'][0]['type'] == 'partage', r.content[:200])
check('Badr a un échange non lu', client(badr).get('/api/messagerie/non-lus/').json().get('count') == 1)
r = client(ali).post('/api/amis/envoyer/', {'a': ['badr'], 'genre': 'contenu', 'id': exo.id}, format='json')
check('Contenu entier envoyé', r.status_code == 201 and fil(ali, badr)[-1].donnees['contenu']['url'] == f'/exercises/{exo.id}')
r = client(ali).post('/api/amis/envoyer/', {'a': ['chama'], 'genre': 'contenu', 'id': exo.id}, format='json')
check('Pas abonnés mutuels : refusé', r.status_code == 403 and not fil(ali, chama), r.content[:200])
r = client(ali).post('/api/amis/envoyer/', {'a': ['badr', 'chama'], 'genre': 'contenu', 'id': exo.id}, format='json')
check('Un non-mutuel dans la liste : rien n’est envoyé', r.status_code == 403 and len(fil(ali, badr)) == 2)
check('Question inconnue refusée', client(ali).post('/api/amis/envoyer/', {'a': ['badr'], 'genre': 'question',
      'id': exo.id, 'ancre': 'question-zz'}, format='json').status_code == 404)
check('Personne choisie : refusé', client(ali).post('/api/amis/envoyer/', {'a': [], 'genre': 'contenu', 'id': exo.id},
                                                   format='json').status_code == 400)
check('Visiteur refusé', client().post('/api/amis/envoyer/', {'a': ['badr'], 'genre': 'contenu', 'id': exo.id},
                                       format='json').status_code in (401, 403))
conv_ea = fil(ali, emma)[0].conversation
Message.objects.bulk_create([Message(conversation=conv_ea, auteur=emma, type='partage', donnees={})
                             for _ in range(A.ENVOIS_PAR_JOUR)])
check('Plus de 40 envois en 24 h : refusé', client(emma).post('/api/amis/envoyer/', {'a': ['ali'], 'genre': 'contenu',
      'id': exo.id}, format='json').status_code == 429)
Message.objects.filter(conversation=conv_ea, auteur=emma).delete()

print('--- On ne peut pas écrire : seulement envoyer')
base = f'/api/messagerie/conversations/{fil(ali, badr)[0].conversation_id}'
r = client(ali).post(f'{base}/messages/', {'texte': 'salut'}, format='json')
check('Texte libre refusé', r.status_code == 403 and r.json().get('code') == 'ecriture-fermee', r.content[:200])
check('Photo refusée', client(ali).post(f'{base}/fichier/', {'genre': 'image'}).status_code == 403)
check('Résultat refusé', client(ali).post(f'{base}/resultat/', {'genre': 'defi', 'id': 'x'}, format='json').status_code == 403)
check('Minuteur refusé', client(ali).post(f'{base}/minuteur/', {'action': 'lancer'}, format='json').status_code == 403)
r = client(ali).post(f'{base}/partager/', {'genre': 'contenu', 'id': exo.id, 'texte': 'un texte glissé'}, format='json')
check('Envoi depuis le fil : la carte passe, le texte est ignoré', r.status_code == 201 and r.json()['texte'] == '', r.content[:200])
print('--- Défier des amis')
Defi.objects.create(cle='d-amis', date=aujourdhui(), titre='Le nombre mystère', theme='algebre', difficulte='easy',
                    enonce='x', consigne='Un entier.', reponse='12', solution='s', valide=True)
r = client(ali).post('/api/amis/defis/', {'a': ['badr', 'emma'], 'genre': 'jour'}, format='json')
check('Défi du jour lancé', r.status_code == 201 and r.json()['titre'] == 'Défi du jour : Le nombre mystère', r.content[:300])
did = r.json()['id']
m = fil(ali, badr)[-1]
check('Le défi est dans le fil d’Ali et de Badr', m.type == Message.DEFI and m.donnees.get('defi_amis') == did, m.donnees)
check('Et dans celui d’Ali et d’Emma', fil(ali, emma)[-1].donnees.get('defi_amis') == did)
check('Plus de notification « defi_ami »', not notifs(badr, 'defi_ami'))
check('Chama ne peut pas être défiée', client(ali).post('/api/amis/defis/', {'a': ['chama'], 'genre': 'jour'},
                                                        format='json').status_code == 403)
liste = client(badr).get('/api/amis/defis/').json()
d = next(x for x in liste['results'] if x['id'] == did)
check('Badr voit le défi avec les trois membres', [m['username'] for m in d['membres']] == ['ali', 'badr', 'emma']
      and not d['moi_fini'], d)
check('Chama ne voit pas le défi', not any(x['id'] == did for x in client(chama).get('/api/amis/defis/').json()['results']))

# Badr finit : Ali et Emma sont prévenus une fois (signal après validation de la transaction).
from django.test import TestCase  # noqa: E402
with TestCase.captureOnCommitCallbacks(execute=True):
    t = TentativeDefi.objects.create(user=badr, defi=Defi.objects.get(cle='d-amis'), statut=TentativeDefi.EN_COURS, essais=1)
check('Défi commencé : personne n’est prévenu', not notifs(ali, 'releve'))
with TestCase.captureOnCommitCallbacks(execute=True):
    t.statut, t.essais = TentativeDefi.TROUVE, 2
    t.save()
check('Badr a fini : Ali et Emma prévenus', len(notifs(ali, 'releve')) == 1 and len(notifs(emma, 'releve')) == 1
      and not notifs(badr, 'releve') and notifs(ali, 'releve')[0].actor_id == badr.id)
with TestCase.captureOnCommitCallbacks(execute=True):
    t.save()
check('Une seule annonce par personne', len(notifs(ali, 'releve')) == 1)
d = next(x for x in client(ali).get('/api/amis/defis/').json()['results'] if x['id'] == did)
lb = next(x for x in d['resultats'] if x['user'] == badr.id)
check('Ali n’a pas joué : il voit que Badr a fini, sans le détail', lb['etat'] == 'fini' and lb.get('cache') and 'essais' not in lb, lb)
d = next(x for x in client(badr).get('/api/amis/defis/').json()['results'] if x['id'] == did)
check('Badr a fini : il voit son défi comme fini', d['moi_fini'])

ch = Chapter.objects.first()
nv = ClassLevel.objects.first()
r = client(ali).post('/api/amis/defis/', {'a': ['emma'], 'genre': 'quiz', 'chapitre': ch.id, 'niveau': nv.id}, format='json')
check('Défi sur un quiz de chapitre', r.status_code == 201 and r.json()['titre'] == f'Quiz : {ch.name}', r.content[:300])
qid = r.json()['id']
with TestCase.captureOnCommitCallbacks(execute=True):
    SkillAssessment.objects.create(user=emma, chapter=ch, class_level=nv, score=8, max_score=10)
d = next(x for x in client(emma).get('/api/amis/defis/').json()['results'] if x['id'] == qid)
le = next(x for x in d['resultats'] if x['user'] == emma.id)
check('Quiz passé par Emma : score dans le défi', le['etat'] == 'fini' and le['score'] == 8, le)
check('Ali prévenu qu’Emma a relevé le quiz', any(n.target == f'defi-ami:{qid}' for n in notifs(ali, 'releve')))
from apps.messagerie import services as S  # noqa: E402
lier(badr, emma)
conv_be = S.directe(badr, emma).id
r = client(badr).post(f'/api/messagerie/conversations/{conv_be}/defi/', {'genre': 'jour'}, format='json')
dfil = DefiAmis.objects.filter(lanceur=badr).order_by('-id').first()
check('Depuis le fil : un défi entre amis est lancé', r.status_code == 201 and dfil is not None
      and list(dfil.participants.values_list('username', flat=True)) == ['emma']
      and r.json().get('donnees', {}).get('defi_amis') == dfil.id, r.content[:300])
check('Il apparaît dans Membres › Défis d’Emma',
      any(x['id'] == dfil.id for x in client(emma).get('/api/amis/defis/').json()['results']))
for _ in range(A.DEFIS_PAR_JOUR):
    DefiAmis.objects.create(lanceur=emma, donnees={'genre': 'jour'})
check('Plus de 10 défis en 24 h : refusé', client(emma).post('/api/amis/defis/', {'a': ['ali'], 'genre': 'jour'},
                                                              format='json').status_code == 429)

print('--- Listes de révision envoyées')
from django.contrib.contenttypes.models import ContentType  # noqa: E402
from apps.interactions.models import RevisionList, RevisionListItem  # noqa: E402
exo2 = Content.objects.create(type='exercise', title='Récurrence', author=equipe, subject=maths, json_content={'blocks': []})
lecon = Content.objects.create(type='lesson', title='Cours', author=equipe, subject=maths, json_content={'blocks': []})
ct = ContentType.objects.get_for_model(Content)
rl = RevisionList.objects.create(user=ali, name='Avant le DS', description='Les suites')
for n, c in enumerate([exo2, exo, lecon]):
    RevisionListItem.objects.create(revision_list=rl, content_type=ct, object_id=c.id, position=n + 1)
vide = RevisionList.objects.create(user=ali, name='Vide')
rl_badr = RevisionList.objects.create(user=badr, name='À badr')
RevisionListItem.objects.create(revision_list=rl_badr, content_type=ct, object_id=exo.id, position=1)
r = client(ali).post('/api/amis/envoyer/', {'a': ['badr'], 'genre': 'liste', 'id': rl.id}, format='json')
m = fil(ali, badr)[-1]
L = m.donnees.get('liste') or {}
check('Liste envoyée : carte figée, exercices dans l’ordre, leçon écartée', r.status_code == 201
      and m.donnees.get('genre') == 'liste' and L.get('contenus') == [exo2.id, exo.id] and L.get('nb') == 2
      and L.get('nom') == 'Avant le DS', r.content[:300])
check('Liste vide refusée', client(ali).post('/api/amis/envoyer/', {'a': ['badr'], 'genre': 'liste', 'id': vide.id},
                                             format='json').status_code == 400)
check('Liste d’un autre refusée', client(ali).post('/api/amis/envoyer/', {'a': ['badr'], 'genre': 'liste',
      'id': rl_badr.id}, format='json').status_code == 404)
RevisionListItem.objects.filter(revision_list=rl, object_id=exo2.id).delete()   # Ali modifie sa liste ensuite
r = client(badr).get(f'/api/messagerie/messages/{m.id}/liste/')
check('Badr ouvre la liste reçue (impression) : telle qu’envoyée', r.status_code == 200
      and [x['id'] for x in r.json()['items']] == [exo2.id, exo.id] and r.json()['nom'] == 'Avant le DS', r.content[:300])
check('Chama ne peut pas l’ouvrir', client(chama).get(f'/api/messagerie/messages/{m.id}/liste/').status_code == 404)
RevisionList.objects.create(user=badr, name='Avant le DS')   # même nom, autres exercices
r = client(badr).post(f'/api/messagerie/messages/{m.id}/liste/ajouter/')
copie = RevisionList.objects.filter(user=badr, name='Avant le DS (2)').first()
check('Ajoutée à ses listes, sous « Avant le DS (2) », dans l’ordre', r.status_code == 201 and copie is not None
      and list(copie.items.order_by('position').values_list('object_id', flat=True)) == [exo2.id, exo.id]
      and r.json()['id'] == copie.id, r.content[:300])
r = client(badr).post(f'/api/messagerie/messages/{m.id}/liste/ajouter/')
check('Deuxième clic : pas de doublon', r.status_code == 200 and r.json()['deja'] and r.json()['id'] == copie.id
      and RevisionList.objects.filter(user=badr, name__startswith='Avant le DS').count() == 2, r.content[:200])
check('Chama ne peut pas l’ajouter', client(chama).post(f'/api/messagerie/messages/{m.id}/liste/ajouter/').status_code == 404)
check('Un message qui n’est pas une liste : 404',
      client(badr).get(f'/api/messagerie/messages/{fil(ali, badr)[0].id}/liste/').status_code == 404)

print('--- Avec des amis : invitation par la cloche')
r = client(ali).post('/api/messagerie/conversations/', {'membres': ['badr', 'emma'], 'contenu': exo.id, 'groupe': True},
                     format='json')
check('Salle de travail créée', r.status_code == 201, r.content[:200])
sid = r.json()['id']
n = notifs(emma, 'salle')
check('Emma reçoit l’invitation, qui ouvre le sujet avec la salle',
      len(n) == 1 and n[0].link == f'/exercises/{exo.id}?salle={sid}' and n[0].actor_id == ali.id, n and n[0].link)
check('Ali (qui invite) ne reçoit rien', not notifs(ali, 'salle'))
r = client(ali).post('/api/messagerie/conversations/', {'membres': ['chama'], 'contenu': exo.id, 'groupe': True},
                     format='json')
check('Salle avec une non-mutuelle refusée', r.status_code == 403 and not notifs(chama, 'salle'), r.content[:200])

print(f'\n{sum(results)}/{len(results)} vérifications réussies')
sys.exit(0 if all(results) else 1)
