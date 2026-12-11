"""Nom montré pour un membre (Natsu, 13/11/2026 : « plutôt le nom + prénom que le nom d'utilisateur »).

Le prénom et le nom remplacent le nom d'utilisateur partout où un membre est affiché (profil, auteur d'un contenu
ou d'un message, membres, abonnés, notifications). Du 13/11 au 11/12/2026, seuls les membres CONNECTÉS les voyaient ;
depuis le 11/12/2026 (Natsu, choix « 3 » : « nom + prénom pour tout le monde, Google compris »), les visiteurs aussi.
Prénom et nom séparés, civilité, date de naissance et établissement restent privés. Le nom d'utilisateur reste
l'identifiant des adresses (/profile/<pseudo>) et des @mentions. Politique de confidentialité modifiée en conséquence
(date seule : TERMS_VERSION inchangé, comme le 13/11).
"""
from django.db.models import Q


def nom_complet(user):
    """« Prénom Nom », initiales en majuscules, vide si le compte n'a pas encore rempli son identité."""
    from .identity import majuscules_initiales
    return majuscules_initiales(f'{(user.first_name or "").strip()} {(user.last_name or "").strip()}'.strip())


def voit_les_noms(viewer):
    """Tout le monde voit les noms depuis le 11/12/2026, visiteurs compris (gardé pour un éventuel retour)."""
    return True


def nom_affiche(user, viewer):
    """Nom à afficher pour `user` à la personne `viewer` (connectée ou non) : « Prénom Nom », sinon le pseudo."""
    if user is None:
        return ''
    from .account_deletion import is_deleted_account
    if is_deleted_account(user) or not voit_les_noms(viewer):
        return user.username
    return nom_complet(user) or user.username


def viewer_de(context_ou_request):
    """Le membre qui regarde, depuis un contexte de serializer ou une requête."""
    request = context_ou_request.get('request') if isinstance(context_ou_request, dict) else context_ou_request
    return getattr(request, 'user', None) if request is not None else None


def recherche_nom(q):
    """Filtre « pseudo, prénom, nom ou prénom + nom » pour les recherches de membres connectés."""
    cond = Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
    mots = q.split()
    if len(mots) >= 2:
        prenom, nom = mots[0], ' '.join(mots[1:])
        cond |= (Q(first_name__icontains=prenom) & Q(last_name__icontains=nom)) | \
            (Q(last_name__icontains=prenom) & Q(first_name__icontains=nom))
    return cond
