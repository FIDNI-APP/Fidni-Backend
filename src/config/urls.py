from django.contrib import admin
from apps.things import enseignants_views as ens_views
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter

from config.sitemap import sitemap as sitemap_view
from config.seo import content_page as seo_content_page, listing_page as seo_listing_page, hub_page as seo_hub_page
from config.pages import page_view
from apps.caracteristics.hubs import hub_view, levels_view, national_years_view

from apps.things.views import ContentViewSet, SolutionViewSet, CommentViewSet, ProposedSolutionViewSet
from apps.users.views import (
    AvatarChoixView,
    AvatarUploadView,
    get_current_user,
    UserProfileViewSet, UserSettingsView, mark_content_viewed, OnboardingView,
    TeacherInvitationView, TeacherInvitationRespondView,
    TeacherInvitationDeleteView, StudentInvitationsView,
)
from apps.users.views import PasswordChangeView, UpdateUserInfoView, UpdateMeView, DeleteAccountView, ModerationDeleteAccountView
from apps.users.dashboard_views import (
    get_user_dashboard_stats,
    get_learning_path_progress,
    get_recommended_content,
)
from apps.users.study_stats_views import get_study_statistics
from apps.users.overview_views import dashboard_overview
from apps.users import admin_dashboard, bans_views as bans, login_diagnostic
from apps.users import usage as usage_views
from apps.skilliq import admin_api as quiz_admin
from apps.users.my_stats import my_stats
from apps.users.progression import apercu as progression_apercu, progression
from apps.copies.urls import urlpatterns_api as copies_api_urls
from apps.users import nouveautes, tableau
from apps.things import reports as content_reports
from apps.discussions import pilotage_views as discussions_pilotage
from apps.ia import views as ia_views
from apps.ia import atelier, atelier_lecture
from apps.things.views import get_content_recommendations, parse_pdf_view
from apps.caracteristics.views import (
    ClassLevelViewSet, SubjectViewSet, ChapterViewSet, SubfieldViewSet, TheoremViewSet,
    difficulty_counts, enseignant_counts, school_search,
)
from apps.authentication.views import (
    LogoutView, LoginView, GoogleLoginView, RegisterView,
    VerifyEmailView, ResendVerificationView,
    PasswordResetRequestView, PasswordResetConfirmView,
    ThrottledTokenObtainPairView, ThrottledTokenRefreshView,
)
from apps.interactions.views import RevisionListViewSet, track_study_time, get_taxonomy_time_stats
from apps.interactions.devoirs import UpcomingTestViewSet
from apps.notebooks.views import (
    NotebookViewSet, NotebookChapterViewSet, NotebookLessonEntryAnnotationViewSet, lesson_annotations
)
from apps.learningpath.views import (
    LearningPathViewSet, PathChapterViewSet,
    VideoViewSet, ChapterQuizViewSet
)
from apps.uploads.views import FileAttachmentViewSet
from apps.notifications import views as notification_views
from apps.documents.views import DocumentViewSet

router = DefaultRouter()
router.register(r'contents', ContentViewSet, basename='content')
router.register(r'class-levels', ClassLevelViewSet, basename='class-level')
router.register(r'subjects', SubjectViewSet, basename='subject')
router.register(r'chapters', ChapterViewSet, basename='chapter')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'solutions', SolutionViewSet, basename='solution')
router.register(r'proposed-solutions', ProposedSolutionViewSet, basename='proposed-solution')
router.register(r'subfields', SubfieldViewSet, basename='subfield')
router.register(r'theorems', TheoremViewSet, basename='theorem')
router.register(r'users', UserProfileViewSet, basename='user-profile')
router.register(r'notebooks', NotebookViewSet, basename='notebook')
router.register(r'learning-paths', LearningPathViewSet, basename='learningpath')
router.register(r'path-chapters', PathChapterViewSet, basename='pathchapter')
router.register(r'videos', VideoViewSet, basename='video')
router.register(r'chapter-quizzes', ChapterQuizViewSet, basename='chapterquiz')
router.register(r'revision-lists', RevisionListViewSet, basename='revisionlist')
router.register(r'devoirs', UpcomingTestViewSet, basename='devoir')
router.register(r'files', FileAttachmentViewSet, basename='fileattachment')
# Éditeur de documents « façon Word » (12/10/2026).
router.register(r'documents', DocumentViewSet, basename='document')

urlpatterns = [
    path('admin/', admin.site.urls),
    # Plan du site (SEO), annoncé dans le robots.txt de fidni.fr
    path('sitemap.xml', sitemap_view, name='sitemap'),
    # Pages de contenu pré-remplies pour les moteurs de recherche (appelées par le nginx du frontend).
    path('seo/<str:section>/<int:pk>/', seo_content_page, name='seo-content'),
    # Accueil et listes (exercices, leçons, examens) pré-remplis pour les moteurs de recherche.
    path('seo/page/<str:name>/', seo_listing_page, name='seo-listing'),
    # Pages par niveau et par chapitre (exercices, cours, examens).
    path('seo/hub/<str:section>/<slug:level>/', seo_hub_page, name='seo-hub-level'),
    path('seo/hub/<str:section>/<slug:level>/<slug:chapter>/', seo_hub_page, name='seo-hub-chapter'),
    path('api/hubs/', hub_view, name='hubs'),
    path('api/pages/<slug:slug>/', page_view, name='pages'),
    path('api/hubs/niveaux/', levels_view, name='hubs-niveaux'),
    path('api/hubs/nationaux/', national_years_view, name='hubs-nationaux'),

    # Avatar upload - MUST be before router to avoid conflict with /api/users/<username>/
    path('api/users/avatar/', AvatarUploadView.as_view(), name='avatar-upload'),
    path('api/users/avatar/choisir/', AvatarChoixView.as_view(), name='avatar-choisir'),
    # Update own profile (no username in URL)
    path('api/users/me/', UpdateMeView.as_view(), name='update-me'),

    path('api/', include(router.urls)),

    # Nested routes for notebook chapters
    path('api/notebooks/<int:notebook_pk>/chapters/', 
         NotebookChapterViewSet.as_view({'get': 'list', 'post': 'create'}), 
         name='notebook-chapters'),
    path('api/notebooks/<int:notebook_pk>/chapters/<int:pk>/', 
         NotebookChapterViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), 
         name='notebook-chapter-detail'),
    path('api/notebooks/<int:notebook_pk>/chapters/<int:pk>/add_lesson/', 
         NotebookChapterViewSet.as_view({'post': 'add_lesson'}), 
         name='notebook-chapter-add-lesson'),
    path('api/notebooks/<int:notebook_pk>/chapters/<int:pk>/remove_lesson_page/', 
         NotebookChapterViewSet.as_view({'post': 'remove_lesson_page'}), 
         name='notebook-chapter-remove-lesson-page'),
    path('api/notebooks/<int:notebook_pk>/chapters/<int:pk>/update_notes/', 
         NotebookChapterViewSet.as_view({'post': 'update_notes'}), 
         name='notebook-chapter-update-notes'),
    
    # Routes for lesson entry annotations
    path('api/notebooks/<int:notebook_pk>/chapters/<int:chapter_pk>/lesson_entry/<int:lesson_entry_pk>/annotations/',
         NotebookLessonEntryAnnotationViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='lesson-entry-annotations'),
    # Annotations sur la page d'une leçon (16/10/2026), à part de celles du cahier
    path('api/lessons/<int:pk>/annotations/', lesson_annotations, name='lesson-annotations'),
    
    # Authentication
    path('api/auth/login/', LoginView.as_view(), name='login'),
    # Connexion (ou inscription) avec Google : jeton d'identité vérifié ici (apps/authentication/google.py).
    path('api/auth/google/', GoogleLoginView.as_view(), name='google-login'),
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/logout/', LogoutView.as_view(), name='logout'),
    path('api/auth/verify-email/', VerifyEmailView.as_view(), name='verify-email'),
    path('api/auth/resend-verification/', ResendVerificationView.as_view(), name='resend-verification'),
    path('api/auth/password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('api/auth/password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('api/auth/user/', get_current_user, name='current-user'),
    path("api/token/", ThrottledTokenObtainPairView.as_view(), name="get_token"),
    path("api/token/refresh/", ThrottledTokenRefreshView.as_view(), name="refresh"),
    path('api/content/<str:content_id>/view/', mark_content_viewed, name='mark-content-viewed'),

    # Notifications (cloche de la barre du haut)
    path('api/notifications/', notification_views.notification_list, name='notifications'),
    path('api/notifications/non-lues/', notification_views.unread_count, name='notifications-unread'),
    path('api/notifications/messages/', notification_views.messages, name='notifications-messages'),
    path('api/notifications/lues/', notification_views.mark_read, name='notifications-read'),

    # Onboarding
    path('api/onboarding/', OnboardingView.as_view(), name='onboarding'),
    path('api/schools/', school_search, name='school-search'),

    # Teacher invitations
    path('api/teacher-invitations/', TeacherInvitationView.as_view(), name='teacher-invitations'),
    path('api/teacher-invitations/<int:invitation_id>/respond/', TeacherInvitationRespondView.as_view(), name='teacher-invitation-respond'),
    path('api/teacher-invitations/<int:invitation_id>/', TeacherInvitationDeleteView.as_view(), name='teacher-invitation-delete'),
    path('api/student-invitations/', StudentInvitationsView.as_view(), name='student-invitations'),

    # Settings
    path('api/settings/', UserSettingsView.as_view(), name='user-settings'),
    path('api/users/<str:username>/onboarding-status/', UserProfileViewSet.as_view({'get': 'onboarding_status'}), name='onboarding-status'),

    # User endpoints
    path('api/auth/settings/', UserSettingsView.as_view(), name='user-settings'),
    path('api/auth/password/change/', PasswordChangeView.as_view(), name='password-change'),
    path('api/auth/user/update/', UpdateUserInfoView.as_view(), name='user-update'),
    path('api/auth/delete-account/', DeleteAccountView.as_view(), name='delete-account'),
    path('api/moderation/users/<str:username>/delete/', ModerationDeleteAccountView.as_view(), name='moderation-delete-account'),

    # Dashboard endpoints
    path('api/dashboard/stats/', get_user_dashboard_stats, name='dashboard-stats'),
    path('api/dashboard/overview/', dashboard_overview, name='dashboard-overview'),
    # Pilotage (administrateurs) : inscrits, activité, statistiques d'usage.
    path('api/usage/', usage_views.record, name='usage'),
    path('api/pilotage/', admin_dashboard.overview, name='pilotage'),
    path('api/pilotage/direct/', admin_dashboard.live, name='pilotage-direct'),
    path('api/pilotage/serie/', admin_dashboard.serie, name='pilotage-serie'),
    path('api/pilotage/quiz/', quiz_admin.chapitres, name='pilotage-quiz'),
    path('api/pilotage/quiz/chapitre/<int:pk>/', quiz_admin.chapitre, name='pilotage-quiz-chapitre'),
    path('api/pilotage/quiz/chapitre/<int:pk>/publier/', quiz_admin.publier, name='pilotage-quiz-publier'),
    path('api/pilotage/quiz/question/<int:pk>/', quiz_admin.question, name='pilotage-quiz-question'),
    path('api/pilotage/quiz/chapitre/<int:pk>/valider/', quiz_admin.valider, name='pilotage-quiz-valider'),
    path('api/pilotage/utilisateurs/', admin_dashboard.users_list, name='pilotage-utilisateurs'),
    path('api/pilotage/utilisateurs/<int:pk>/', admin_dashboard.user_detail, name='pilotage-utilisateur'),
    path('api/pilotage/utilisateurs/<int:pk>/journal/', admin_dashboard.user_journal, name='pilotage-utilisateur-journal'),
    # « Un membre n'arrive pas à se connecter » : comptes, blocage, journaux d'authentification.
    path('api/pilotage/connexion/', login_diagnostic.login_diagnostic, name='pilotage-connexion'),
    path('api/pilotage/bannis/', bans.bans_view, name='pilotage-bannis'),
    path('api/pilotage/enseignants/', ens_views.enseignants_view, name='pilotage-enseignants'),
    path('api/pilotage/enseignants/<int:pk>/', ens_views.enseignant_view, name='pilotage-enseignant'),
    path('api/pilotage/enseignants/<int:pk>/fusionner/', ens_views.enseignant_fusionner_view, name='pilotage-enseignant-fusionner'),
    path('api/pilotage/enseignants/<int:pk>/contenus/', ens_views.enseignant_contenus_view, name='pilotage-enseignant-contenus'),
    path('api/pilotage/contenus/<int:pk>/enseignants/', ens_views.contenu_enseignants_view, name='pilotage-contenu-enseignants'),
    path('api/pilotage/bannis/<int:pk>/', bans.ban_delete_view, name='pilotage-banni'),
    # Signalements d'erreurs sur les contenus : envoi (élèves connectés), suivi (administrateurs).
    path('api/contents/<int:content_id>/report/', content_reports.report_content, name='content-report'),
    path('api/pilotage/signalements/', content_reports.reports_list, name='pilotage-signalements'),
    path('api/pilotage/signalements/<int:pk>/', content_reports.report_update, name='pilotage-signalement'),
    # Premiers messages des nouveaux comptes, à valider (apps/discussions/moderation.py, 20/11/2026).
    path('api/pilotage/messages-a-valider/', discussions_pilotage.a_valider, name='pilotage-messages-a-valider'),
    path('api/pilotage/messages-a-valider/<str:type_>/<int:pk>/accepter/', discussions_pilotage.accepter,
         name='pilotage-message-accepter'),
    path('api/pilotage/messages-a-valider/<str:type_>/<int:pk>/refuser/', discussions_pilotage.refuser,
         name='pilotage-message-refuser'),
    # IA des administrateurs : import d'un document, correction d'un signalement (rien sans validation).
    path('api/pilotage/ia/', ia_views.jobs, name='pilotage-ia'),
    path('api/atelier/autoriser/', atelier.autoriser),
    path('api/atelier/etat/', atelier.etat),
    path('api/atelier/fiches/<str:action>/', atelier.fiche),
    path('api/atelier/lecture/<str:question>/', atelier_lecture.lecture),
    path('api/pilotage/brouillons/', ia_views.brouillons, name='pilotage-brouillons'),
    path('api/pilotage/ia/import/', ia_views.nouvel_import, name='pilotage-ia-import'),
    path('api/pilotage/ia/<int:pk>/', ia_views.job_detail, name='pilotage-ia-detail'),
    path('api/pilotage/ia/<int:pk>/corriger/', ia_views.job_corriger, name='pilotage-ia-corriger'),
    path('api/pilotage/ia/<int:pk>/editeur/', ia_views.job_editeur, name='pilotage-ia-editeur'),
    path('api/pilotage/ia/<int:pk>/relancer/', ia_views.job_relancer, name='pilotage-ia-relancer'),
    path('api/pilotage/ia/<int:pk>/publier/', ia_views.job_publier, name='pilotage-ia-publier'),
    path('api/pilotage/ia/<int:pk>/doublon/', ia_views.job_doublon, name='pilotage-ia-doublon'),
    path('api/pilotage/ia/<int:pk>/appliquer/', ia_views.job_appliquer, name='pilotage-ia-appliquer'),
    path('api/pilotage/ia/<int:pk>/rejeter/', ia_views.job_rejeter, name='pilotage-ia-rejeter'),
    path('api/pilotage/signalements/<int:pk>/ia/', ia_views.corriger_signalement, name='pilotage-signalement-ia'),
    path('api/pilotage/signalements/<int:pk>/ia/derniere/', ia_views.signalement_jobs,
         name='pilotage-signalement-ia-derniere'),
    # Statistiques de l'élève (page Statistiques) : période, matière, niveau.
    path('api/stats/me/', my_stats, name='my-stats'),
    path('api/stats/progression/', progression, name='progression'),
    path('api/stats/apercu/', progression_apercu, name='progression-apercu'),  # accueil : « Où j'en suis »
    path('api/stats/tableau/', tableau.tableau, name='tableau'),  # « Ma progression » : tableau de bord
    path('api/stats/tableau/jour/', tableau.tableau_jour, name='tableau-jour'),
    path('api/nouveautes/<slug:nid>/vue/', nouveautes.vue, name='nouveaute-vue'),  # fenêtre « Nouveautés » montrée
    path('api/dashboard/learning-path/', get_learning_path_progress, name='learning-path-progress'),
    path('api/dashboard/recommended/', get_recommended_content, name='recommended-content'),

    # Study time tracking
    path('api/study-time/track/', track_study_time, name='track-study-time'),
    path('api/study-time/taxonomy-stats/', get_taxonomy_time_stats, name='taxonomy-time-stats'),

    # Study statistics
    path('api/users/<str:username>/study-stats/', get_study_statistics, name='study-statistics'),

    # Filter counts
    path('api/difficulty-counts/', difficulty_counts, name='difficulty-counts'),
    path('api/enseignants/', enseignant_counts, name='enseignant-counts'),

    # Recommendations
    path('api/contents/<int:content_id>/recommendations/', get_content_recommendations, name='content-recommendations'),

    # PDF parsing
    path('api/parse-pdf/', parse_pdf_view, name='parse-pdf'),

    # Logging admin
    path('api/logs/', include('apps.logging.urls')),

    # Skill IQ assessments
    path('api/skill-assessments/', include('apps.skilliq.urls')),

    # Classrooms
    path('api/classrooms/', include('apps.classrooms.urls')),
    # Copies corrigées (élève) et images signées des copies (apps/copies)
    path('api/', include(copies_api_urls)),
    # Défi du jour (apps/defis)
    path('api/', include('apps.defis.urls')),
    # Astuces par chapitre (apps/astuces, bêta : équipe seulement)
    path('api/', include('apps.astuces.urls')),
    # Espace Discussions (apps/discussions, 08/11/2026)
    path('api/', include('apps.discussions.urls')),
    # Communauté : profils publics, abonnements, badges, membres (apps/communaute, 09/11/2026)
    path('api/', include('apps.communaute.urls')),
    # Messages privés, appels et travail à plusieurs, entre abonnés mutuels (apps/messagerie, 13/11/2026)
    path('api/', include('apps.messagerie.urls')),

    # Concours (ENSA / ENSAM / Médecine + tips + simulations)
    path('api/concours/', include('apps.concours.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
