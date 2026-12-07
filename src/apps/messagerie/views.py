"""API de la messagerie : /api/messagerie/… (membres connectés seulement).

Le temps réel (nouveaux messages, « en train d'écrire », appels) passe par le WebSocket /ws/ (consumers.py), ouvert
avec un ticket court obtenu ici. L'envoi d'un message passe par POST (fiable, limité en débit), puis est diffusé.
"""
import base64
import hashlib
import hmac
import time

from django.conf import settings
from django.contrib.auth.models import User
from django.core import signing
from django.db.models import Prefetch
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes, throttle_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from apps.discussions.presenters import author, content_tag
from apps.things.models import Content
from apps.users.noms import nom_affiche, recherche_nom

from . import fichiers, partages, regles, services
from .models import Conversation, Message, Participant, SignalementMessage
from .services import Refus, message_dict

PAGE = 40
TICKET_SALT = 'messagerie-ws'


class MessageThrottle(UserRateThrottle):
    scope = 'messagerie'


class SignalementThrottle(UserRateThrottle):
    scope = 'content_report'


def _refus(e):
    return Response({'detail': e.message, 'code': e.code}, status=e.status)


def _conversation(request, pk):
    p = regles.participation(request.user, pk)
    if p is None:
        return None, Response({'detail': 'Conversation introuvable.'}, status=404)
    return p.conversation, None


def _contenu(c, request):
    return None if c is None else content_tag(c, {})


def conversation_dict(conv, viewer, request, non_lus=None, dernier=None):
    membres = [p for p in conv.participants.all() if p.parti_le is None]
    autres = [p.user for p in membres if p.user_id != viewer.id]
    # Sans nom : le sujet d'une salle de travail, sinon les pseudos des autres.
    titre = (conv.titre or (conv.contenu.title if conv.contenu_id and conv.contenu else '')
             or ', '.join(nom_affiche(u, viewer) for u in autres[:4]) or 'Conversation')
    return {
        'id': conv.id, 'type': conv.type, 'titre': titre, 'titre_libre': conv.titre,
        'membres': [{**author(p.user, request), 'lu_jusqu_a': p.lu_jusqu_a.isoformat() if p.lu_jusqu_a else None,
                     'question': p.question} for p in membres],
        'contenu': _contenu(conv.contenu, request),
        'dernier_message': message_dict(dernier) if dernier else None,
        'dernier_message_at': conv.dernier_message_at.isoformat(),
        'non_lus': non_lus or 0,
        'lecture_seule': regles.raison_lecture_seule(viewer, conv),
        'createur': conv.createur_id,
        'appel': services.etat_appel(conv),
        'minuteur': conv.minuteur or None,
    }


def _avec_membres(qs):
    return qs.select_related('contenu').prefetch_related(
        Prefetch('participants', queryset=Participant.objects.select_related('user__profile', 'user__profile__class_level')),
        'contenu__class_levels', 'contenu__chapters')


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def conversations(request):
    if request.method == 'POST':
        return _creer(request)
    ids = list(services.participations(request.user).order_by('-conversation__dernier_message_at')
               .values_list('conversation_id', flat=True)[:100])
    convs = {c.id: c for c in _avec_membres(Conversation.objects.filter(id__in=ids))}
    nl = services.compte_non_lus(request.user)
    derniers = {}
    for cid in ids:
        derniers[cid] = Message.objects.filter(conversation_id=cid).order_by('-created_at').first()
    return Response({'results': [conversation_dict(convs[i], request.user, request, nl.get(i), derniers.get(i))
                                 for i in ids if i in convs]})


def _creer(request):
    try:
        membres = services.membres_par_noms(request.data.get('membres'))
        contenu = None
        cid = request.data.get('contenu')
        if cid:
            contenu = get_object_or_404(Content, pk=int(cid))
        if len(membres) == 1 and contenu is None and not request.data.get('groupe'):
            conv = services.directe(request.user, membres[0])
        else:
            conv = services.creer_groupe(request.user, membres, request.data.get('titre', ''), contenu)
            if contenu is not None:
                services.ecrire(conv, request.user, '', type=Message.INVITATION,
                                donnees={'contenu': _contenu(contenu, request)})
                # Sans messagerie (04/12/2026) : l'invitation arrive par la cloche (amis.py).
                from .amis import inviter_salle
                inviter_salle(conv, request.user, [u for u in membres if u.id != request.user.id],
                              _contenu(contenu, request))
    except Refus as e:
        return _refus(e)
    except (TypeError, ValueError):
        return Response({'detail': 'Requête invalide.'}, status=400)
    conv = _avec_membres(Conversation.objects.filter(pk=conv.pk)).first()
    return Response(conversation_dict(conv, request.user, request), status=201)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def conversation(request, pk):
    conv, err = _conversation(request, pk)
    if err:
        return err
    if request.method == 'PATCH':
        if conv.type != Conversation.GROUPE:
            return Response({'detail': 'Seul un groupe a un nom.'}, status=400)
        conv.titre = str(request.data.get('titre') or '').strip()[:80]
        conv.save(update_fields=['titre'])
        services.envoyer_maj(conv)
    conv = _avec_membres(Conversation.objects.filter(pk=conv.pk)).first()
    return Response(conversation_dict(conv, request.user, request, services.compte_non_lus(request.user).get(conv.id)))


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def messages(request, pk):
    conv, err = _conversation(request, pk)
    if err:
        return err
    if request.method == 'POST':
        return _ecrire(request, conv)
    qs = Message.objects.filter(conversation=conv).prefetch_related('reactions').order_by('-id')
    avant = request.query_params.get('avant')
    if avant and avant.isdigit():
        qs = qs.filter(id__lt=int(avant))
    lot = list(qs[:PAGE + 1])
    return Response({'results': [message_dict(m) for m in reversed(lot[:PAGE])], 'suite': len(lot) > PAGE})


def _trop(request):
    if not MessageThrottle().allow_request(request, None):
        return Response({'detail': 'Trop de messages d’un coup. Attends un peu.'}, status=429)
    return None


def _ecrire(request, conv):
    if not regles.ecriture_libre():
        return _ferme()
    if (r := _trop(request)):
        return r
    try:
        m = services.ecrire(conv, request.user, request.data.get('texte', ''))
    except Refus as e:
        return _refus(e)
    return Response({**message_dict(m), 'client_id': request.data.get('client_id')}, status=201)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def message(request, pk):
    m = get_object_or_404(Message.objects.select_related('conversation'), pk=pk)
    if regles.participation(request.user, m.conversation_id) is None:
        return Response({'detail': 'Message introuvable.'}, status=404)
    try:
        services.supprimer(m, request.user)
    except Refus as e:
        return _refus(e)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([SignalementThrottle])
def signaler(request, pk):
    m = get_object_or_404(Message.objects.select_related('conversation'), pk=pk)
    if regles.participation(request.user, m.conversation_id) is None or m.auteur_id == request.user.id:
        return Response({'detail': 'Message introuvable.'}, status=404)
    SignalementMessage.objects.get_or_create(
        message=m, auteur=request.user,
        defaults={'motif': str(request.data.get('motif') or '')[:300], 'texte': m.texte})
    return Response({'ok': True}, status=201)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def lu(request, pk):
    conv, err = _conversation(request, pk)
    if err:
        return err
    services.marquer_lu(conv, request.user)
    return Response({'ok': True})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def membres(request, pk):
    conv, err = _conversation(request, pk)
    if err:
        return err
    try:
        services.ajouter(conv, request.user, services.membres_par_noms(request.data.get('membres')))
    except Refus as e:
        return _refus(e)
    conv = _avec_membres(Conversation.objects.filter(pk=conv.pk)).first()
    return Response(conversation_dict(conv, request.user, request))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def quitter(request, pk):
    conv, err = _conversation(request, pk)
    if err:
        return err
    try:
        services.quitter(conv, request.user)
    except Refus as e:
        return _refus(e)
    return Response({'ok': True})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def inviter(request, pk):
    """Propose un sujet à travailler ensemble dans une conversation existante."""
    conv, err = _conversation(request, pk)
    if err:
        return err
    try:
        contenu = get_object_or_404(Content, pk=int(request.data.get('contenu')))
        m = services.ecrire(conv, request.user, '', type=Message.INVITATION,
                            donnees={'contenu': _contenu(contenu, request)})
    except Refus as e:
        return _refus(e)
    except (TypeError, ValueError):
        return Response({'detail': 'Requête invalide.'}, status=400)
    return Response(message_dict(m), status=201)


# ── Échanges du 04/12/2026 : photos, notes vocales, partages, défis, résultats, réactions, minuteur ────────────────

def _ferme():
    """Écriture libre fermée (regles.ecriture_libre) : la réponse des routes de texte, fichier, résultat, minuteur."""
    return Response({'detail': regles.FERME, 'code': 'ecriture-fermee'}, status=403)


def _publier(request, conv, type_, donnees, texte=''):
    """Un message construit ici (jamais à partir d'une carte venue du navigateur). Sans écriture libre, aucun texte
    n'accompagne la carte."""
    if (r := _trop(request)):
        return r
    if not regles.ecriture_libre():
        texte = ''
    try:
        m = services.ecrire(conv, request.user, texte, type=type_, donnees=donnees)
    except Refus as e:
        return _refus(e)
    return Response({**message_dict(m), 'client_id': request.data.get('client_id')}, status=201)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def fichier(request, pk):
    """Photo (genre=image) ou note vocale (genre=vocal, duree en secondes), avec un texte facultatif."""
    if not regles.ecriture_libre():
        return _ferme()
    conv, err = _conversation(request, pk)
    if err:
        return err
    if not regles.peut_parler(request.user, conv):
        return Response({'detail': regles.raison_lecture_seule(request.user, conv)}, status=403)
    f = request.FILES.get('fichier')
    genre = request.data.get('genre')
    if f is None or genre not in ('image', 'vocal'):
        return Response({'detail': 'Requête invalide.'}, status=400)
    if (r := _trop(request)):
        return r
    try:
        donnees = (fichiers.image(conv.id, f) if genre == 'image'
                   else fichiers.vocal(conv.id, f, request.data.get('duree')))
    except fichiers.FichierRefuse as e:
        return Response({'detail': str(e)}, status=400)
    try:
        m = services.ecrire(conv, request.user, request.data.get('texte', ''),
                            type=Message.IMAGE if genre == 'image' else Message.VOCAL, donnees=donnees)
    except Refus as e:
        fichiers.effacer(donnees['fichier'])
        return _refus(e)
    return Response({**message_dict(m), 'client_id': request.data.get('client_id')}, status=201)


@api_view(['GET'])
@permission_classes([AllowAny])
def fichier_message(request, pk):
    """Le fichier d'un message, sur lien signé (les balises <img> et <audio> n'envoient pas le jeton)."""
    if not fichiers.lien_valide(pk, request.query_params.get('s')):
        raise Http404
    m = Message.objects.filter(pk=pk).first()  # fichier gardé après suppression seulement s'il est signalé
    rel = (m.donnees or {}).get('fichier') if m else None
    if not rel:
        raise Http404
    try:
        f = open(fichiers.chemin(rel), 'rb')
    except (OSError, fichiers.FichierRefuse):
        raise Http404
    rep_ = FileResponse(f, content_type=m.donnees.get('mime') or 'application/octet-stream')
    rep_['Cache-Control'] = 'private, max-age=21600'
    rep_['X-Content-Type-Options'] = 'nosniff'
    rep_['Content-Disposition'] = 'inline'
    return rep_


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def partager(request, pk):
    """{genre: contenu | question | theoreme | astuce, id, ancre?, texte?}"""
    conv, err = _conversation(request, pk)
    if err:
        return err
    try:
        donnees = partages.carte(request.user, request.data.get('genre'), request.data.get('id'),
                                 request.data.get('ancre', ''))
    except Refus as e:
        return _refus(e)
    return _publier(request, conv, Message.PARTAGE, donnees, request.data.get('texte', ''))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def lancer_defi(request, pk):
    """{genre: jour} ou {genre: quiz, chapitre, niveau?, type?}"""
    conv, err = _conversation(request, pk)
    if err:
        return err
    if conv.type == Conversation.DIRECTE:
        # Entre deux amis : un vrai défi entre amis (Membres › Défis, « a relevé le défi »), écrit dans ce fil.
        from .amis import lancer_defi as lancer
        autre = conv.participants.exclude(user=request.user).select_related('user').first()
        if (r := _trop(request)):
            return r
        try:
            defi = lancer(request.user, [autre.user.username] if autre else [], request.data.get('genre'),
                          request.data.get('chapitre'), request.data.get('niveau'), request.data.get('type') or 'cours')
        except Refus as e:
            return _refus(e)
        m = Message.objects.filter(conversation=conv, type=Message.DEFI, donnees__defi_amis=defi.id).first()
        return Response({**message_dict(m), 'client_id': request.data.get('client_id')}, status=201)
    try:
        donnees = partages.defi(request.data.get('genre'), request.data.get('chapitre'), request.data.get('niveau'),
                                request.data.get('type') or 'cours')
    except Refus as e:
        return _refus(e)
    return _publier(request, conv, Message.DEFI, donnees)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resultats_defi(request, pk):
    m = get_object_or_404(Message.objects.select_related('conversation'), pk=pk, type=Message.DEFI)
    if regles.participation(request.user, m.conversation_id) is None:
        return Response({'detail': 'Message introuvable.'}, status=404)
    return Response(partages.resultats_defi(m, regles.actifs(m.conversation), request.user))


def _message_liste(request, pk):
    """Le message « liste de révision » d'une conversation du membre (sinon Refus 404)."""
    m = Message.objects.filter(pk=pk, type=Message.PARTAGE, supprime_le__isnull=True).first()
    if m is None or regles.participation(request.user, m.conversation_id) is None:
        raise Refus('Liste introuvable.', 'introuvable', 404)
    return (m, *partages.liste_recue(m))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liste_recue(request, pk):
    """Une liste de révision envoyée dans les échanges : ses exercices en cartes complètes, dans l'ordre (page
    d'impression). Sans les notes ni la progression de celui qui l'a envoyée."""
    from apps.things.listing import serialize_content_list, with_list_relations
    try:
        m, d, contenus = _message_liste(request, pk)
    except Refus as e:
        return _refus(e)
    ids = [c.id for c in contenus]
    cartes = {c['id']: c for c in serialize_content_list(
        list(with_list_relations(Content.objects.filter(id__in=ids), request.user)), request)}
    return Response({'id': m.id, 'nom': d.get('nom', ''), 'description': d.get('description', ''),
                     'auteur': author(m.auteur, request) if m.auteur_id else None,
                     'items': [cartes[i] for i in ids if i in cartes]})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ajouter_liste(request, pk):
    """Ajoute la liste reçue aux listes de révision du membre (une copie à lui, modifiable). Même nom ; s'il en a
    déjà une de ce nom avec d'autres exercices : « nom (2) ». Déjà ajoutée (mêmes exercices) : rien de nouveau."""
    from django.contrib.contenttypes.models import ContentType
    from django.db import transaction
    from apps.interactions.models import RevisionList, RevisionListItem
    from apps.interactions.views import RevisionListViewSet
    try:
        _m, d, contenus = _message_liste(request, pk)
    except Refus as e:
        return _refus(e)
    if not contenus:
        return Response({'detail': 'Cette liste est vide.', 'code': 'vide'}, status=400)
    ids = [c.id for c in contenus]
    base = (d.get('nom') or 'Liste reçue').strip()[:180]
    mes = {rl.name: rl for rl in RevisionList.objects.filter(user=request.user, name__startswith=base)}
    for nom, rl in mes.items():
        if (nom == base or (nom.startswith(f'{base} (') and nom.endswith(')'))) and \
                list(rl.items.values_list('object_id', flat=True)) == ids:
            return Response({'id': rl.id, 'name': rl.name, 'deja': True})
    nom, k = base, 2
    while nom in mes:
        nom, k = f'{base} ({k})', k + 1
    ct = ContentType.objects.get_for_model(Content)
    with transaction.atomic():
        rl = RevisionList.objects.create(user=request.user, name=nom, description=d.get('description', ''))
        RevisionListItem.objects.bulk_create([RevisionListItem(revision_list=rl, content_type=ct, object_id=i,
                                                               position=n + 1) for n, i in enumerate(ids)])
        RevisionListViewSet._label_from_contents(
            rl, Content.objects.filter(id__in=ids).prefetch_related('class_levels', 'chapters'))
    return Response({'id': rl.id, 'name': rl.name, 'deja': False}, status=201)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_resultats(request):
    return Response({'results': partages.mes_resultats(request.user), 'quiz': partages.quiz_possibles(request.user)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def partager_resultat(request, pk):
    """{genre: defi | serie | quiz, id} : seulement un résultat de l'élève, choisi par lui."""
    if not regles.ecriture_libre():
        return _ferme()
    conv, err = _conversation(request, pk)
    if err:
        return err
    try:
        donnees = partages.resultat(request.user, request.data.get('genre'), request.data.get('id'))
    except Refus as e:
        return _refus(e)
    return _publier(request, conv, Message.RESULTAT, donnees, request.data.get('texte', ''))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reaction(request, pk):
    m = get_object_or_404(Message.objects.select_related('conversation'), pk=pk)
    if regles.participation(request.user, m.conversation_id) is None:
        return Response({'detail': 'Message introuvable.'}, status=404)
    try:
        pose = services.reagir(m, request.user, request.data.get('genre'))
    except Refus as e:
        return _refus(e)
    return Response({'pose': pose})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def minuteur(request, pk):
    """{action: lancer, travail?, pause?} ou {action: arreter}"""
    if not regles.ecriture_libre():
        return _ferme()
    conv, err = _conversation(request, pk)
    if err:
        return err
    try:
        services.minuteur(conv, request.user, request.data.get('action'), request.data.get('travail', 25),
                          request.data.get('pause', 5))
    except Refus as e:
        return _refus(e)
    return Response({'minuteur': conv.minuteur or None})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def non_lus(request):
    return Response({'count': services.non_lus(request.user)})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def contacts(request):
    """Abonnés mutuels : les seules personnes à qui on peut écrire (sélecteur « Nouveau message »)."""
    qs = regles.mutuels(request.user).select_related('profile', 'profile__class_level')
    q = (request.query_params.get('q') or '').strip()[:60]
    if q:
        qs = qs.filter(recherche_nom(q))
    return Response({'results': [author(u, request) for u in qs.order_by('first_name', 'last_name', 'username')[:50]]})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def avec(request, username):
    """Conversation directe avec ce membre (sans la créer) : {id} ou {id: null, peut_ecrire}."""
    other = get_object_or_404(User, username=username)
    cle = f'{min(request.user.id, other.id)}:{max(request.user.id, other.id)}'
    conv = Conversation.objects.filter(cle_directe=cle).first()
    return Response({'id': conv.id if conv else None, 'peut_ecrire': regles.peut_ecrire(request.user, other)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ticket(request):
    """Ticket d'ouverture du WebSocket (60 s) : le jeton de connexion ne passe jamais dans une adresse."""
    return Response({'ticket': signing.dumps({'u': request.user.id}, salt=TICKET_SALT)})


def lire_ticket(valeur):
    try:
        return int(signing.loads(valeur or '', salt=TICKET_SALT, max_age=60)['u'])
    except (signing.BadSignature, KeyError, TypeError, ValueError):
        return None


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ice(request):
    """Serveurs STUN/TURN pour les appels : coturn de Fidni, identifiants temporaires (mécanisme « REST API » de
    coturn, use-auth-secret). Aucun serveur de Google ni d'un tiers."""
    hote = getattr(settings, 'TURN_HOST', '')
    secret = getattr(settings, 'TURN_SECRET', '')
    if not hote:
        return Response({'iceServers': []})
    serveurs = [{'urls': [f'stun:{hote}:3478']}]
    if secret:
        expire = int(time.time()) + getattr(settings, 'TURN_TTL', 6 * 3600)
        nom = f'{expire}:{request.user.id}'
        mdp = base64.b64encode(hmac.new(secret.encode(), nom.encode(), hashlib.sha1).digest()).decode()
        serveurs.append({'urls': [f'turn:{hote}:3478?transport=udp', f'turn:{hote}:3478?transport=tcp'],
                         'username': nom, 'credential': mdp})
    return Response({'iceServers': serveurs})


# ── Équipe : messages signalés ──────────────────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdminUser])
def signalements(request):
    qs = (SignalementMessage.objects.select_related('message__conversation', 'message__auteur__profile', 'auteur__profile')
          .order_by('traite_le', '-created_at'))
    if request.query_params.get('tous') != '1':
        qs = qs.filter(traite_le__isnull=True)
    res = []
    for s in qs[:100]:
        m = s.message
        contexte = Message.objects.filter(conversation_id=m.conversation_id, id__lte=m.id).order_by('-id')[:6]
        res.append({
            'id': s.id, 'motif': s.motif, 'texte': s.texte, 'created_at': s.created_at.isoformat(),
            'traite_le': s.traite_le.isoformat() if s.traite_le else None,
            'par': author(s.auteur, request), 'auteur': author(m.auteur, request) if m.auteur else None,
            'message': message_dict(m),
            'fichier_url': fichiers.lien(m.id) if (m.donnees or {}).get('fichier') else None,
            'contexte': [{**message_dict(x), 'auteur_nom': x.auteur.username if x.auteur else ''}
                         for x in reversed(list(contexte))],
        })
    return Response({'results': res, 'count': SignalementMessage.objects.filter(traite_le__isnull=True).count()})


@api_view(['POST'])
@permission_classes([IsAdminUser])
def traiter_signalement(request, pk):
    s = get_object_or_404(SignalementMessage, pk=pk)
    s.traite_le = timezone.now()
    s.save(update_fields=['traite_le'])
    if request.data.get('supprimer'):
        m = s.message
        if m.supprime_le is None:
            m.supprime_le = timezone.now()
            m.save(update_fields=['supprime_le'])
    m = s.message
    if m.supprime_le and (m.donnees or {}).get('fichier') and not m.signalements.filter(traite_le__isnull=True).exists():
        fichiers.effacer(m.donnees['fichier'])
        m.donnees = {k: v for k, v in m.donnees.items() if k != 'fichier'}
        m.save(update_fields=['donnees'])
    return Response({'ok': True})
