"""Photos et notes vocales de la messagerie (04/12/2026).

Privées : rangées sous COPIES_ROOT/messagerie/<conversation>/ (MEDIA_ROOT/prive, refusé par nginx), jamais à une
adresse publique. Le navigateur les reçoit par un lien signé (6 h) que seul un membre de la conversation obtient
(message_dict, envoyé aux membres). Effacées avec leur message (suppression par l'auteur, purge des 12 mois).

- Photo (un brouillon, un schéma) : réencodée en JPEG de 1600 px au plus, remise droite ; les données EXIF (lieu de
  la prise de vue, appareil) disparaissent au réencodage : beaucoup d'élèves sont mineurs.
- Note vocale : 2 minutes et 4 Mo au plus, formats des navigateurs (WebM/Opus, Ogg, MP4/AAC), reconnus à leurs
  premiers octets et pas au nom annoncé.
"""
import io
import os
import uuid

from django.conf import settings
from django.core import signing

SEL = 'messagerie-fichier'
VALIDITE = 6 * 3600
IMAGE_MAX = 15 * 1024 * 1024
IMAGE_COTE = 1600
VOCAL_MAX = 4 * 1024 * 1024
VOCAL_DUREE_MAX = 120


class FichierRefuse(ValueError):
    """Message lisible par l'élève."""


def racine():
    return os.path.join(settings.COPIES_ROOT, 'messagerie')


def chemin(relatif):
    """Chemin absolu d'un fichier de la messagerie ; refuse tout ce qui sortirait du dossier."""
    base = os.path.realpath(racine())
    p = os.path.realpath(os.path.join(base, relatif or ''))
    if not p.startswith(base + os.sep):
        raise FichierRefuse('Fichier introuvable.')
    return p


def _ecrire(conversation_id, extension, octets):
    relatif = f'{int(conversation_id)}/{uuid.uuid4().hex}.{extension}'
    p = chemin(relatif)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(octets)
    return relatif


def _lire(fichier, limite, trop):
    octets = fichier.read(limite + 1)
    if len(octets) > limite:
        raise FichierRefuse(trop)
    if not octets:
        raise FichierRefuse('Fichier vide.')
    return octets


def image(conversation_id, fichier):
    """Photo envoyée → {fichier, largeur, hauteur, mime} (fichier : chemin relatif, jamais montré au navigateur)."""
    from PIL import Image, ImageOps, UnidentifiedImageError
    octets = _lire(fichier, IMAGE_MAX, 'Photo trop lourde (15 Mo au plus).')
    try:
        img = Image.open(io.BytesIO(octets))
        img.load()
        img = ImageOps.exif_transpose(img)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise FichierRefuse('Photo illisible : envoie une image JPEG, PNG ou WebP.')
    if img.mode not in ('RGB', 'L'):
        fond = Image.new('RGB', img.size, 'white')
        img = img.convert('RGBA')
        fond.paste(img, mask=img.split()[-1])
        img = fond
    img.thumbnail((IMAGE_COTE, IMAGE_COTE))
    out = io.BytesIO()
    img.save(out, format='JPEG', quality=84, optimize=True)  # sans exif= : aucune donnée de l'appareil
    return {'fichier': _ecrire(conversation_id, 'jpg', out.getvalue()), 'largeur': img.width, 'hauteur': img.height,
            'mime': 'image/jpeg'}


def _format_audio(debut):
    if debut[:4] == b'\x1a\x45\xdf\xa3':
        return 'webm', 'audio/webm'
    if debut[:4] == b'OggS':
        return 'ogg', 'audio/ogg'
    if debut[4:8] == b'ftyp':
        return 'm4a', 'audio/mp4'
    raise FichierRefuse('Format de note vocale non reconnu.')


def vocal(conversation_id, fichier, duree):
    """Note vocale → {fichier, duree, mime}."""
    octets = _lire(fichier, VOCAL_MAX, 'Note vocale trop longue (2 minutes au plus).')
    extension, mime = _format_audio(octets[:12])
    try:
        duree = float(duree)
    except (TypeError, ValueError):
        duree = 0
    if duree > VOCAL_DUREE_MAX + 1:
        raise FichierRefuse('Note vocale trop longue (2 minutes au plus).')
    return {'fichier': _ecrire(conversation_id, extension, octets), 'duree': max(1, round(duree)), 'mime': mime}


def effacer(relatif):
    if not relatif:
        return
    try:
        os.remove(chemin(relatif))
    except (OSError, FichierRefuse):
        pass


def lien(message_id):
    """Adresse (relative à l'API) du fichier d'un message, valable 6 h."""
    return f'messagerie/fichiers/{message_id}/?s={signing.dumps(int(message_id), salt=SEL)}'


def lien_valide(message_id, signature):
    try:
        return signing.loads(signature or '', salt=SEL, max_age=VALIDITE) == int(message_id)
    except (signing.BadSignature, TypeError, ValueError):
        return False
