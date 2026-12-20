"""Pages des copies : un fichier envoyé (photo ou PDF scanné) → pages JPEG normalisées.

Chaque page est remise droite (orientation EXIF des photos de téléphone) et réduite à COPIES_IMAGE_COTE pixels sur
son plus grand côté : assez pour lire une écriture manuscrite, et une page coûte alors environ 2 000 jetons à l'IA.

Photos HEIC/HEIF (iPhone, beaucoup d'Android) : lues grâce à pillow-heif (20/12/2026). Avant, elles étaient acceptées
puis refusées en « Image illisible » : une élève a dû s'y reprendre à cinq fois le 30/11/2026.
"""
import io

from django.conf import settings

try:  # ouvre les photos HEIC/HEIF avec Pillow
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:  # pragma: no cover - dépendance absente : les HEIC restent refusées avec un message clair
    register_heif_opener = None

TAILLE_MAX = 25 * 1024 * 1024  # même limite que nginx (client_max_body_size)
IMAGES = {'image/jpeg', 'image/png', 'image/webp', 'image/heic', 'image/heif', 'image/heic-sequence',
          'image/heif-sequence'}
EXTENSIONS = ('jpg', 'jpeg', 'jfif', 'png', 'webp', 'heic', 'heif')
# Marques de fichier HEIF (octets 8 à 12 après « ftyp ») : une photo sans extension ni type se reconnaît quand même.
MARQUES_HEIF = (b'heic', b'heix', b'heim', b'heis', b'hevc', b'hevx', b'mif1', b'msf1')
PDF = 'application/pdf'


class FichierRefuse(ValueError):
    """Message lisible par le professeur."""


def _jpeg(img, cote=None):
    from PIL import Image
    cote = cote or settings.COPIES_IMAGE_COTE
    if img.mode not in ('RGB', 'L'):
        fond = Image.new('RGB', img.size, 'white')
        img = img.convert('RGBA')
        fond.paste(img, mask=img.split()[-1])
        img = fond
    img.thumbnail((cote, cote))
    out = io.BytesIO()
    img.save(out, format='JPEG', quality=85, optimize=True)
    return out.getvalue(), img.width, img.height


def _heif(debut):
    """Vrai pour une photo HEIC/HEIF, d'après ses premiers octets (« ....ftypheic »)."""
    return debut[4:8] == b'ftyp' and debut[8:12] in MARQUES_HEIF


def sorte(nom, mime, debut):
    """'pdf' | 'image' d'après le contenu (pas seulement l'extension annoncée)."""
    if debut[:5] == b'%PDF-':
        return 'pdf'
    if (mime or '').lower() in IMAGES or str(nom).lower().rsplit('.', 1)[-1] in EXTENSIONS:
        return 'image'
    if debut[:3] == b'\xff\xd8\xff' or debut[:8] == b'\x89PNG\r\n\x1a\n' or _heif(debut):
        return 'image'
    raise FichierRefuse('Format non pris en charge : envoie une photo (JPEG, PNG) ou un PDF.')


def pages(donnees, nom='', mime='', limite=None):
    """Octets d'un fichier → [(jpeg, largeur, hauteur)], une entrée par page."""
    limite = limite or settings.COPIES_PAGES_MAX
    if len(donnees) > TAILLE_MAX:
        raise FichierRefuse('Fichier trop lourd (25 Mo au plus).')
    s = sorte(nom, mime, donnees)
    if s == 'image':
        from PIL import Image, ImageOps, UnidentifiedImageError
        if _heif(donnees) and register_heif_opener is None:
            raise FichierRefuse('Photo au format HEIC non prise en charge : fais une capture d’écran de la photo.')
        try:
            img = Image.open(io.BytesIO(donnees))
            img = ImageOps.exif_transpose(img)
            return [_jpeg(img)]
        except Image.DecompressionBombError:
            raise FichierRefuse('Photo trop grande : reprends-la en résolution normale.')
        except (UnidentifiedImageError, OSError, ValueError):
            raise FichierRefuse('Image illisible.')
    import pymupdf as fitz
    from PIL import Image
    try:
        doc = fitz.open(stream=donnees, filetype='pdf')
    except Exception:
        raise FichierRefuse('PDF illisible.')
    with doc:
        if doc.page_count > limite:
            raise FichierRefuse(f'Trop de pages ({doc.page_count}) : {limite} au plus.')
        out = []
        for page in doc:
            r = page.rect
            zoom = min(150 / 72, settings.COPIES_IMAGE_COTE / max(r.width, r.height, 1))
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
            img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            out.append(_jpeg(img))
        return out


def nb_pages_pdf(donnees):
    import pymupdf as fitz
    try:
        with fitz.open(stream=donnees, filetype='pdf') as doc:
            return doc.page_count
    except Exception:
        raise FichierRefuse('PDF illisible.')


def page_pdf(donnees, numero, cote=None):
    """Une page (1…n) du PDF d'une classe → (jpeg, largeur, hauteur)."""
    import pymupdf as fitz
    from PIL import Image
    cote = cote or settings.COPIES_IMAGE_COTE
    with fitz.open(stream=donnees, filetype='pdf') as doc:
        page = doc[numero - 1]
        r = page.rect
        zoom = min(150 / 72, cote / max(r.width, r.height, 1))
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        return _jpeg(Image.frombytes('RGB', (pix.width, pix.height), pix.samples), cote)


def entete(jpeg, part=0.28, cote=900):
    """Haut d'une page (là où l'élève écrit son nom), en niveaux de gris : peu de jetons pour lire les noms."""
    from PIL import Image
    img = Image.open(io.BytesIO(jpeg)).convert('L')
    img = img.crop((0, 0, img.width, max(1, int(img.height * part))))
    return _jpeg(img, cote)[0]
