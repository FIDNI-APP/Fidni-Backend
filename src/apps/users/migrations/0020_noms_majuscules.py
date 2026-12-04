"""Initiales des prénoms et des noms en majuscules pour les comptes déjà inscrits (Natsu, 04/12/2026).

Seule la première lettre de chaque partie change (« el amrani » → « El Amrani ») ; le reste reste tel qu'écrit.
Les nouveaux comptes et les modifications passent par identity.clean_person_name, qui fait la même chose.
Code figé ici (copie de identity.majuscules_initiales au 04/12/2026). Retour en arrière : rien à défaire.
"""
from django.db import migrations


def _initiales(name):
    s = list(name or '')
    for i, c in enumerate(s):
        if not c.isalpha():
            continue
        avant = s[i - 1] if i else ' '
        debut = avant in ' -' or (avant in "'’" and i >= 2 and s[i - 2].isalpha() and (i == 2 or s[i - 3] in ' -'))
        if debut:
            s[i] = c.upper()
    return ''.join(s)


def majuscules(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    a_changer = []
    for u in User.objects.only('id', 'first_name', 'last_name').iterator():
        prenom, nom = _initiales(u.first_name), _initiales(u.last_name)
        if (prenom, nom) != (u.first_name, u.last_name):
            u.first_name, u.last_name = prenom, nom
            a_changer.append(u)
    User.objects.bulk_update(a_changer, ['first_name', 'last_name'], batch_size=500)


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0019_anti_troll'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(majuscules, migrations.RunPython.noop),
    ]
