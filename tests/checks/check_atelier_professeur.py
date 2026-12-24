"""Connexion navigateur → autorisation limitée → vérification et dépôt d'un seul brouillon."""
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import secrets
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root / 'src'), str(root)]
temp = tempfile.TemporaryDirectory()
os.environ.update(DJANGO_SETTINGS_MODULE='config.settings', DJANGO_ENV='development',
                  DB_ENGINE='sqlite', SQLITE_PATH=str(Path(temp.name) / 'test.sqlite3'), AWS_STORAGE_ENABLED='false')
import django
django.setup()
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from rest_framework.test import APIClient
from apps.ia.models import IAJob
from apps.things.models import Content

call_command('migrate', verbosity=0)
runpy.run_path(str(root / 'tests/base_tables.py'))
admin = get_user_model().objects.create_user('prof-test', is_superuser=True)
eleve = get_user_model().objects.create_user('eleve-test')
secret = secrets.token_hex(32)
request = {'empreinte': hashlib.sha256(secret.encode()).hexdigest()}
client = APIClient()
client.force_authenticate(eleve)
assert client.post('/api/atelier/autoriser/', request).status_code == 403
client.force_authenticate(admin)
grant = client.post('/api/atelier/autoriser/', request).json()['autorisation']
client.force_authenticate(None)
client.credentials(HTTP_AUTHORIZATION='Atelier ' + grant + '.' + '0' * 64)
assert client.get('/api/atelier/etat/').status_code == 401
client.credentials(HTTP_AUTHORIZATION='Atelier ' + grant + '.' + secret)
assert client.get('/api/atelier/etat/').json() == {'compte': 'prof-test'}
assert client.get('/api/pilotage/brouillons/').status_code in (401, 403)
f = {'format':'fidni-fiche/1','cle':'exemple-atelier','type':'exercice','titre':'Une intégrale',
     'niveaux':['2ème Bac SM'],'chapitres':['Calcul intégral'],'difficulte':'facile',
     'source':{'document':'serie.pdf','origine':'autorise','note':'Accord du professeur','pages':'1'},
     'blocs':[{'type':'question','html':'<p>Calculer une intégrale.</p>','solution':'<p>Une primitive suffit.</p>',
               'difficulte':'facile','theoremes':[]}]}
original = b'%PDF-1.4 exemple'
def envoyer(action, avec_source=True, **champs):
    data = io.BytesIO()
    with zipfile.ZipFile(data,'w') as z:
        z.writestr('fiche.json', json.dumps(f))
        if avec_source:
            z.writestr('document/serie.pdf', original)
    return client.post('/api/atelier/fiches/' + action + '/', {'fiche':SimpleUploadedFile('fiche.zip',data.getvalue()), **champs})
assert 'apercu' in envoyer('verifier').json()
assert envoyer('verifier').json()['brouillon'] is None
assert envoyer('deposer', False).status_code == 400
first = envoyer('deposer').json()['id']
assert envoyer('deposer').json()['id'] == first
job = IAJob.objects.get(pk=first)
assert job.created_by == admin and bytes(job.files.get().data) == original and Content.objects.count() == 0
# Modifié à la main dans l'éditeur : un nouveau dépôt ne l'efface pas sans accord.
assert envoyer('verifier').json()['brouillon'] == {'id': first, 'modifie': False, 'version': None}
job.result['editions'] = {f['cle']: {'title': 'Titre du professeur', 'json_content': {'blocks': []}, 'par': 'prof-test'}}
job.save()
vu = envoyer('verifier').json()['brouillon']
assert vu['modifie'] and vu['version']['title'] == 'Titre du professeur'
refus = envoyer('deposer')
assert refus.status_code == 400 and 'modifié à la main' in refus.json()['detail']
job.refresh_from_db()
assert job.result['editions']
assert envoyer('deposer', ecraser='1').json()['id'] == first
job.refresh_from_db()
assert not job.result.get('editions')

# Lecture (24/12/2026) : contenus, brouillons et résultats, sans rien d'un élève en particulier.
from django.contrib.contenttypes.models import ContentType
from apps.caracteristics.models import Chapter, ClassLevel
from apps.ia import atelier_lecture
from apps.interactions.models import QuestionProgress


def lire(question, code=200, **p):
    r = client.get(f'/api/atelier/lecture/{question}/', p)
    assert r.status_code == code, (question, p, r.status_code, r.content[:300])
    return r.json()['texte' if code == 200 else 'detail']


niveau = ClassLevel.objects.get(name='2ème Bac SM')
chapitre = Chapter.objects.filter(name='Calcul intégral', class_levels=niveau).first()
auteur = get_user_model().objects.create_user('auteur-test')
theoreme = 'Intégration par parties'
publie = Content.objects.create(type='exercise', title='Intégrales de Wallis', author=auteur, difficulty='medium', json_content={'blocks': [
    {'id': 'w1', 'type': 'question', 'points': 1.5, 'content': {'html': '<p>Calculer $I_0$ &lt; 2</p><img src="x.png" alt="courbe">'},
     'meta': {'theorems': [theoreme], 'difficulty': 'easy'}, 'solution': {'html': '<p>On trouve un demi-pi.</p>'}, 'subQuestions': []},
    {'id': 'w2', 'type': 'question', 'content': {'html': ''}, 'subQuestions': [{'id': 's1', 'content': {'html': '<p>Conclure.</p>'}}]}]})
publie.class_levels.add(niveau)
publie.chapters.add(chapitre)
ct = ContentType.objects.get_for_model(Content)


def repondre(nom, statut):
    u = get_user_model().objects.create_user(nom, first_name='Prenomsecret', email=nom + '@exemple.test')
    QuestionProgress.objects.create(user=u, content_type=ct, object_id=publie.id, question_path='w1', status=statut)


repondre('eleve-un', 'success')
repondre('eleve-deux', 'review')
assert '%' not in lire('contenu', id=publie.id)  # deux élèves : trop peu pour un taux
repondre('eleve-trois', 'review')
vu = lire('contenu', id=publie.id)
assert '33 % de réussite, 3 élèves' in vu and '1,5 pt ; facile' in vu and '$I_0$ < 2' in vu and '[figure : courbe]' in vu
assert 'a) Conclure.' in vu and 'demi-pi' not in vu and 'demi-pi' in lire('contenu', id=publie.id, solutions=1)
trouve = lire('chercher', q='WALLIS integrales', niveau='2ème Bac SM')
assert f'id={publie.id}' in trouve and 'Brouillons, pas en ligne : 0' in trouve
trouve = lire('chercher', chapitre='calcul integral', niveau='2ème Bac SM', type='exercice')
assert f'id={publie.id}' in trouve and f'brouillon={first}' in trouve and 'à valider' in trouve
assert f'brouillon={first}' not in lire('chercher', q='integrale', etat='publies')
assert 'Une intégrale' in lire('contenu', brouillon=first) and 'primitive' in lire('contenu', brouillon=first, solutions=1)
bilan, tout = lire('resultats', niveau='2ème Bac SM', chapitre='Calcul intégral'), lire('panorama', niveau='2ème Bac SM')
assert f'33 % (3 élèves) · id={publie.id}' in bilan and theoreme in bilan
assert '| Calcul intégral | 0 | 1 | 0 | 1 | 3 | 33 % |' in tout and f'33 % (3 élèves) : {theoreme}' in tout
for texte in (vu, trouve, bilan, tout):
    assert not any(x in texte for x in ('eleve-', 'Prenomsecret', 'exemple.test', 'auteur-test'))
assert '2ème Bac PC/SVT' in lire('chercher', 400, niveau='2ème Bac')
for question, p in (('contenu', {}), ('contenu', {'id': 'x'}), ('contenu', {'id': 999999}), ('contenu', {'id': publie.id, 'page': 9}),
                    ('resultats', {'niveau': '2ème Bac SM'}), ('panorama', {}), ('chercher', {'type': 'copie'})):
    lire(question, 400, **p)
assert client.get('/api/atelier/lecture/eleves/').status_code == 404
assert client.post('/api/atelier/lecture/panorama/').status_code == 405
assert ''.join(atelier_lecture._paginer('ligne\n' * 9000, i + 1).split('\n\n[Page')[0] for i in range(2)).count('ligne') == 9000
anonyme = APIClient()
assert anonyme.get('/api/atelier/lecture/panorama/', {'niveau': '2ème Bac SM'}).status_code == 401
admin.is_superuser = False
admin.save()
assert client.get('/api/atelier/etat/').status_code == 401
assert client.get('/api/atelier/lecture/panorama/', {'niveau': '2ème Bac SM'}).status_code == 401
print('OK : compte, portée, preuve du poste, révocation, validation, dépôt idempotent et lecture sans donnée personnelle.')
