from django.utils.text import slugify
from rest_framework import serializers
from .models import ProposedSolution, Solution, Comment, Content
from apps.interactions.models import Vote
from apps.caracteristics.models import ClassLevel, Chapter, Subfield, Theorem
from apps.caracteristics.theoremes import ajouter_au_contenu
from apps.users.serializers import AuthorSerializer
from apps.caracteristics.serializers import ChapterSerializer, ClassLevelSerializer, SubjectSerializer, SubfieldSerializer, TheoremSerializer
from apps.uploads.serializers import FileAttachmentSerializer
from .structure_utils import exam_exercises, get_total_points, get_item_count, get_section_count
import logging

logger = logging.getLogger('django')


def expected_minutes(structure):
    """Durée attendue « ≈ N min » : somme des meta.expected_seconds des questions finales, None si aucune."""
    seconds = None
    for block in (structure or {}).get('blocks') or []:
        if block.get('type') != 'question':
            continue
        for q in (block.get('subQuestions') or [block]):
            value = (q.get('meta') or {}).get('expected_seconds')
            if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
                seconds = (seconds or 0) + value
    return max(1, round(seconds / 60)) if seconds else None


# =====================
# SOLUTION
# =====================


# Ce que les lecteurs ne reçoivent pas (07/11/2026). `import` : notes de travail de l'équipe (document source,
# corrections, comptes qui ont publié). Réponses : solutions, indices et erreurs fréquentes ne partent pas dans
# les listes envoyées aux visiteurs non connectés (le catalogue entier se copiait en quelques requêtes) : ils les
# voient en ouvrant le contenu. Les membres connectés gardent le mode « Énoncés » complet ; l'auteur et l'équipe
# reçoivent tout (édition).
INTERNE = frozenset({'import'})
REPONSES = frozenset({'solution', 'solutions', 'hint', 'hints', 'indice', 'erreurs_frequentes'})


def _sans(valeur, cles):
    if isinstance(valeur, dict):
        return {k: _sans(v, cles) for k, v in valeur.items() if k not in cles}
    if isinstance(valeur, list):
        return [_sans(v, cles) for v in valeur]
    return valeur


def structure_publique(serializer, instance, json_content):
    """Structure d'un contenu telle que ce lecteur peut la recevoir."""
    request = serializer.context.get('request')
    user = getattr(request, 'user', None)
    if user and user.is_authenticated and (user.is_staff or user.is_superuser or instance.author_id == user.id):
        return json_content
    view = serializer.context.get('view')
    visiteur = not (user and user.is_authenticated)
    cles = INTERNE | REPONSES if visiteur and getattr(view, 'action', None) == 'list' else INTERNE
    return _sans(json_content, cles)

class SolutionSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    vote_count = serializers.IntegerField(read_only=True)
    user_vote = serializers.SerializerMethodField()
    content = serializers.CharField(source='solution_text', required=True, allow_blank=False)

    class Meta:
        model = Solution
        fields = ['id', 'content', 'author', 'created_at', 'updated_at', 'vote_count', 'user_vote']

    def get_user_vote(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            vote = obj.votes.filter(user=user).first()
            return vote.value if vote else None
        return None


# =====================
# COMMENT
# =====================

class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    vote_count = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    dislike_count = serializers.SerializerMethodField()
    user_vote = serializers.SerializerMethodField()
    attachments = FileAttachmentSerializer(many=True, read_only=True)
    parent_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = Comment
        fields = ['id', 'author', 'content', 'created_at', 'replies',
                  'vote_count', 'like_count', 'dislike_count', 'user_vote', 'parent_id', 'attachments']

    # Sur la page d'un contenu, tous les commentaires arrivent préchargés (ContentSerializer
    # .get_comments) : réponses, votes et auteur sont lus en mémoire. Avant, chaque commentaire
    # coûtait ~7 requêtes (réponses, 2 COUNT de votes, vote de l'élève, auteur, profil, fichiers).
    def get_replies(self, obj):
        tree = self.context.get('comment_children')
        children = tree.get(obj.id, []) if tree is not None else list(obj.replies.all())
        return CommentSerializer(children, many=True, context=self.context).data if children else []

    def get_vote_count(self, obj):
        values = [v.value for v in obj.votes.all()]
        return values.count(Vote.UP) - values.count(Vote.DOWN)

    def get_like_count(self, obj):
        return sum(1 for v in obj.votes.all() if v.value == Vote.UP)

    def get_dislike_count(self, obj):
        return sum(1 for v in obj.votes.all() if v.value == Vote.DOWN)

    def get_user_vote(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            return next((v.value for v in obj.votes.all() if v.user_id == user.id), None)
        return None


# =====================
# CONTENT — detail serializer
# =====================

def _frequence_theoremes():
    """{id du théorème: nombre de contenus qui le citent}, gardé 10 min (ordre des théorèmes sur les cartes)."""
    from django.core.cache import cache
    from django.db.models import Count
    freq = cache.get('cartes:freq_theoremes')
    if freq is None:
        freq = dict(Theorem.objects.annotate(n=Count('content_items')).values_list('id', 'n'))
        cache.set('cartes:freq_theoremes', freq, 600)
    return freq


def _enseignants_et_devoir(serializer, instance, data):
    """Enseignants du contenu (things/enseignants.py, préchargés par listing.py) et type d'un devoir lu dans son
    titre (« DS n° 2 », année scolaire ; things/devoir.py)."""
    from apps.users.noms import viewer_de
    from .devoir import type_devoir
    from .enseignants import serialiser
    data['enseignants'] = serialiser(instance.enseignants.all(), viewer_de(serializer.context))
    data['devoir'] = type_devoir(instance.title, instance.is_national_exam) if instance.type == 'exam' else None
    # Numéro dans chaque niveau et chapitre du contenu (15/11/2026, things/numeros.py) : « Exercice 12 ».
    from .numeros import serialiser as numeros
    data['numeros'] = numeros(instance)


class ContentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    chapters = ChapterSerializer(many=True, read_only=True)
    comments = serializers.SerializerMethodField()
    solution = SolutionSerializer(read_only=True)
    vote_count = serializers.IntegerField(read_only=True)
    like_count = serializers.IntegerField(read_only=True)
    dislike_count = serializers.IntegerField(read_only=True)
    user_vote = serializers.SerializerMethodField()
    view_count = serializers.IntegerField(read_only=True)
    class_levels = ClassLevelSerializer(many=True, read_only=True)
    subject = SubjectSerializer(read_only=True)
    theorems = TheoremSerializer(many=True, read_only=True)
    subfields = SubfieldSerializer(many=True, read_only=True)
    user_save = serializers.SerializerMethodField()
    user_complete = serializers.SerializerMethodField()
    user_timespent = serializers.SerializerMethodField()
    total_points = serializers.IntegerField(read_only=True)
    item_count = serializers.IntegerField(read_only=True)
    section_count = serializers.IntegerField(read_only=True)
    school = serializers.SerializerMethodField()
    json_content = serializers.JSONField(required=False)

    class Meta:
        model = Content
        fields = [
            'id', 'display_id', 'type', 'title', 'json_content',
            'difficulty', 'chapters', 'author', 'created_at', 'updated_at',
            'view_count', 'comments', 'solution', 'vote_count', 'like_count', 'dislike_count', 'user_vote',
            'class_levels', 'subject', 'subfields', 'theorems', 'school',
            'user_save', 'user_complete', 'user_timespent',
            'total_points', 'item_count', 'section_count',
            # exam fields
            'is_national_exam', 'national_year', 'duration_minutes',
        ]

    def get_school(self, obj):
        """Établissement d'origine : nom et ville seulement (rien de privé)."""
        s = obj.school
        return {'id': s.id, 'name': s.name, 'city': s.city} if s else None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        json_content = instance.json_content or {}
        data['json_content'] = structure_publique(self, instance, json_content)
        data['total_points'] = get_total_points(json_content)
        data['item_count'] = get_item_count(json_content)
        data['section_count'] = get_section_count(json_content)
        data['expected_minutes'] = expected_minutes(json_content)
        _enseignants_et_devoir(self, instance, data)
        return data

    def get_comments(self, obj):
        # Tous les commentaires du contenu en une fois, puis l'arbre des réponses en mémoire.
        comments = list(
            Comment.objects.filter(content_item=obj)
            .select_related('author', 'author__profile')
            .prefetch_related('votes', 'attachments')
            # Ordre chronologique fixe (le modèle n'en définit aucun : l'ordre variait d'un chargement à l'autre).
            .order_by('created_at', 'id')
        )
        children, roots = {}, []
        for c in comments:
            if c.parent_id:
                children.setdefault(c.parent_id, []).append(c)
            else:
                roots.append(c)
        return CommentSerializer(roots, many=True, context={**self.context, 'comment_children': children}).data

    def get_user_vote(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            vote = obj.votes.filter(user=user).first()
            return vote.value if vote else None
        return None

    def get_user_save(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            return obj.saved.filter(user=user).exists()
        return False

    def get_user_complete(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            c = obj.completed.filter(user=user).first()
            return c.status if c else None
        return None

    def get_user_timespent(self, obj):
        user = self.context.get('request').user if self.context.get('request') else None
        if user and user.is_authenticated:
            from django.contrib.contenttypes.models import ContentType
            from apps.interactions.models import StudyTimeTracker
            ct = ContentType.objects.get_for_model(obj)
            tracker = StudyTimeTracker.objects.filter(
                user=user, content_type=ct, object_id=obj.id
            ).first()
            return tracker.time_spent_seconds if tracker else 0
        return 0


# =====================
# CONTENT — list serializer
# =====================

class ContentListSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    class_levels = ClassLevelSerializer(many=True, read_only=True)
    chapters = serializers.SerializerMethodField()
    theorems = serializers.SerializerMethodField()
    comment_count = serializers.SerializerMethodField()
    vote_count = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    dislike_count = serializers.SerializerMethodField()
    user_vote = serializers.SerializerMethodField()
    user_save = serializers.SerializerMethodField()
    user_complete = serializers.SerializerMethodField()
    total_points = serializers.IntegerField(read_only=True)
    item_count = serializers.IntegerField(read_only=True)
    json_content = serializers.JSONField(required=False)
    # Étiquette de l'établissement sur les cartes (15/10/2026) ; « school » est déjà chargé (listing.py).
    school = serializers.SerializerMethodField()

    class Meta:
        model = Content
        fields = [
            'id', 'display_id', 'type', 'title', 'json_content', 'difficulty', 'school',
            'author', 'subject', 'class_levels', 'chapters', 'theorems',
            'comment_count', 'created_at', 'view_count', 'vote_count', 'like_count', 'dislike_count',
            'user_vote', 'user_save', 'user_complete',
            'total_points', 'item_count',
            'is_national_exam', 'national_year', 'duration_minutes',
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # La structure est une colonne de la même ligne : déjà chargée, pas de requête en plus.
        json_content = instance.json_content or {}
        data['json_content'] = structure_publique(self, instance, json_content)
        data['total_points'] = get_total_points(json_content)
        data['item_count'] = get_item_count(json_content)
        # Parties d'un examen : lues par la carte, dont la structure est tronquée en mode Cartes (view=card).
        data['section_count'] = get_section_count(json_content)
        if instance.is_national_exam:
            data['exercices'] = exam_exercises(json_content)
        data['expected_minutes'] = expected_minutes(json_content)
        _enseignants_et_devoir(self, instance, data)
        return data

    def get_school(self, obj):
        s = obj.school
        return {'id': s.id, 'name': s.name, 'city': s.city} if s else None

    def get_chapters(self, obj):
        # `levels` : niveaux du chapitre (programme officiel, 11/10/2026) ; la carte lie au chapitre qui existe au
        # niveau de la page (« Calcul trigonométrique » au TC, « Trigonométrie (formules…) » en 1ère).
        # Préchargés par listing.with_list_relations ('chapters__class_levels').
        return [{'id': c.id, 'name': c.name, 'slug': slugify(c.name), 'levels': [lv.id for lv in c.class_levels.all()]}
                for c in obj.chapters.all()]

    def get_theorems(self, obj):
        # Les plus caractéristiques d'abord (les moins répandus sur le site) : la carte n'en montre que deux
        # (14/11/2026 ; « Dérivée d'une somme » ne dit rien d'un exercice).
        freq = _frequence_theoremes()
        rows = sorted(obj.theorems.all(), key=lambda t: (freq.get(t.id, 0), t.name))
        return [{'id': t.id, 'name': t.name} for t in rows]

    # Tout ce qui suit lit les données préchargées par ContentViewSet.get_queryset :
    # avant, chaque carte d'une liste déclenchait ~18 requêtes SQL (N+1).
    def get_vote_count(self, obj):
        annotated = getattr(obj, 'vote_count_annotation', None)
        return annotated if annotated is not None else obj.vote_count

    def get_like_count(self, obj):
        annotated = getattr(obj, 'like_count_annotation', None)
        return annotated if annotated is not None else obj.like_count

    def get_dislike_count(self, obj):
        annotated = getattr(obj, 'dislike_count_annotation', None)
        return annotated if annotated is not None else obj.dislike_count

    def get_comment_count(self, obj):
        return len(obj.comments.all())

    def _viewer(self):
        request = self.context.get('request')
        user = getattr(request, 'user', None) if request else None
        return user if user and user.is_authenticated else None

    def get_user_vote(self, obj):
        user = self._viewer()
        if not user:
            return None
        return next((v.value for v in obj.votes.all() if v.user_id == user.id), None)

    def get_user_save(self, obj):
        user = self._viewer()
        if not user:
            return False
        mine = getattr(obj, 'my_saves', None)
        return bool(mine) if mine is not None else obj.saved.filter(user=user).exists()

    def get_user_complete(self, obj):
        user = self._viewer()
        if not user:
            return None
        mine = getattr(obj, 'my_completes', None)
        if mine is None:
            c = obj.completed.filter(user=user).first()
            return c.status if c else None
        return mine[0].status if mine else None


# =====================
# CONTENT — create/update serializer
# =====================

class ContentCreateSerializer(serializers.ModelSerializer):
    solution_content = serializers.CharField(
        write_only=True, required=False, allow_blank=True
    )
    chapters = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Chapter.objects.all(), required=False
    )
    class_levels = serializers.PrimaryKeyRelatedField(
        many=True, queryset=ClassLevel.objects.all(), required=False
    )
    subfields = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Subfield.objects.all(), required=False
    )
    theorems = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Theorem.objects.all(), required=False
    )
    national_date = serializers.CharField(
        write_only=True, required=False, allow_null=True
    )
    json_content = serializers.JSONField(required=False)

    class Meta:
        model = Content
        fields = [
            'id', 'type', 'title', 'json_content', 'difficulty',
            'chapters', 'class_levels', 'subject', 'subfields', 'theorems', 'school',
            'solution_content', 'national_date',
            'is_national_exam', 'national_year', 'duration_minutes',
        ]

    def validate(self, data):
        national_date = data.pop('national_date', None)
        if national_date:
            try:
                s = str(national_date)
                if len(s) == 4 and s.isdigit():
                    data['national_year'] = int(s)
                else:
                    from datetime import datetime
                    data['national_year'] = datetime.strptime(s, '%Y-%m-%d').year
            except (ValueError, TypeError):
                try:
                    year_str = str(national_date)[:4]
                    if year_str.isdigit():
                        data['national_year'] = int(year_str)
                except Exception:
                    pass
        return data

    def create(self, validated_data):
        json_content = validated_data.pop('json_content', None)
        solution_content = validated_data.pop('solution_content', None)
        chapters = validated_data.pop('chapters', [])
        class_levels = validated_data.pop('class_levels', [])
        subfields = validated_data.pop('subfields', [])
        theorems = validated_data.pop('theorems', [])

        item = Content.objects.create(
            author=self.context['request'].user,
            **validated_data
        )

        if chapters:
            item.chapters.set(chapters)
        if class_levels:
            item.class_levels.set(class_levels)
        if subfields:
            item.subfields.set(subfields)
        if theorems:
            item.theorems.set(theorems)

        if json_content is not None:
            item.json_content = json_content or {}
            item.save(update_fields=['json_content'])
            ajouter_au_contenu(item)  # théorèmes des questions (meta.theorems) → théorèmes du contenu

        if solution_content:
            Solution.objects.create(
                content_item=item,
                solution_text=solution_content,
                author=item.author,
            )

        return item

    def update(self, instance, validated_data):
        json_content = validated_data.pop('json_content', None)
        solution_content = validated_data.pop('solution_content', None)
        chapters = validated_data.pop('chapters', None)
        class_levels = validated_data.pop('class_levels', None)
        subfields = validated_data.pop('subfields', None)
        theorems = validated_data.pop('theorems', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if chapters is not None:
            instance.chapters.set(chapters)
        if class_levels is not None:
            instance.class_levels.set(class_levels)
        if subfields is not None:
            instance.subfields.set(subfields)
        if theorems is not None:
            instance.theorems.set(theorems)

        if json_content is not None:
            # L'éditeur ne connaît pas ces champs : gardés tels quels (avant le 15/10/2026, une modification
            # sur le site effaçait « Proposé par » et la clé d'import).
            ancien = instance.json_content if isinstance(instance.json_content, dict) else {}
            nouveau = dict(json_content or {})
            for cle in ('credit', 'import'):
                if cle in ancien and cle not in nouveau:
                    nouveau[cle] = ancien[cle]
            instance.json_content = nouveau
        instance.save()
        if json_content is not None:
            ajouter_au_contenu(instance)  # théorèmes des questions (meta.theorems) → théorèmes du contenu

        if solution_content is not None:
            sol, _ = Solution.objects.get_or_create(
                content_item=instance,
                defaults={'author': instance.author},
            )
            sol.solution_text = solution_content
            sol.save()

        return instance


# =====================
# PROPOSED SOLUTION
# =====================

class ProposedSolutionSerializer(serializers.ModelSerializer):
    """Solution d'élève : texte de l'éditeur et/ou photos de la copie."""
    author = AuthorSerializer(read_only=True)
    attachments = FileAttachmentSerializer(many=True, read_only=True)
    vote_count = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    dislike_count = serializers.SerializerMethodField()
    user_vote = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()
    content = serializers.PrimaryKeyRelatedField(source='content_item', queryset=Content.objects.all())
    # Pièces jointes déjà envoyées par /api/files/upload/ (photos de la copie).
    file_ids = serializers.ListField(child=serializers.UUIDField(), write_only=True, required=False, max_length=6)

    class Meta:
        model = ProposedSolution
        fields = ['id', 'content', 'author', 'body', 'attachments', 'vote_count', 'like_count', 'dislike_count', 'user_vote',
                  'is_mine', 'created_at', 'updated_at', 'file_ids']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']

    def validate_body(self, value):
        value = (value or '').strip()
        if len(value) > 30000:
            raise serializers.ValidationError('Solution trop longue (30 000 caractères au plus).')
        return value

    def validate_content(self, item):
        if item.type == 'lesson':
            raise serializers.ValidationError('Les leçons n’acceptent pas de solutions.')
        if self.instance is not None and item.pk != self.instance.content_item_id:
            raise serializers.ValidationError('Une solution ne change pas d’exercice.')
        return item

    def validate(self, attrs):
        body = attrs.get('body', self.instance.body if self.instance else '')
        has_files = bool(attrs.get('file_ids')) or (self.instance is not None and self.instance.attachments.exists())
        if not body and not has_files:
            raise serializers.ValidationError('Rédige ta solution ou ajoute au moins une photo.')
        return attrs

    def get_vote_count(self, obj):
        values = [v.value for v in obj.votes.all()]
        return values.count(Vote.UP) - values.count(Vote.DOWN)

    def get_like_count(self, obj):
        return sum(1 for v in obj.votes.all() if v.value == Vote.UP)

    def get_dislike_count(self, obj):
        return sum(1 for v in obj.votes.all() if v.value == Vote.DOWN)

    def get_user_vote(self, obj):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            return next((v.value for v in obj.votes.all() if v.user_id == user.id), None)
        return None

    def get_is_mine(self, obj):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        return bool(user and user.is_authenticated and obj.author_id == user.id)
