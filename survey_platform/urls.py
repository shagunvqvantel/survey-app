"""
URL configuration for survey_platform project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from surveys import views as survey_views

urlpatterns = [
    # Admin dashboard URLs (alternative path without /surveys/ prefix)
    # MUST come BEFORE 'admin/' catch-all pattern
    path('admin/dashboard/', survey_views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/create/', survey_views.create_survey_view, name='create_survey'),
    path('admin/survey/<int:survey_id>/edit/', survey_views.edit_survey_view, name='edit_survey'),
    path('admin/survey/<int:survey_id>/publish/', survey_views.publish_survey_view, name='publish_survey'),
    path('admin/survey/<int:survey_id>/close/', survey_views.close_survey_view, name='close_survey'),
    path('admin/survey/<int:survey_id>/results/', survey_views.survey_results_view, name='survey_results'),
    path('admin/question/add/<int:survey_id>/', survey_views.add_question_view, name='add_question'),
    path('admin/question/<int:question_id>/edit/', survey_views.edit_question_view, name='edit_question'),
    path('admin/question/<int:question_id>/delete/', survey_views.delete_question_view, name='delete_question'),
    path('admin/question/<int:question_id>/add-option/', survey_views.add_question_option_view, name='add_question_option'),
    path('admin/ai-generator/', survey_views.ai_generator_view, name='ai_generator'),
    path('admin/save-ai-survey/', survey_views.save_ai_survey_view, name='save_ai_survey'),
    path('admin/survey/<int:survey_id>/sentiment-analysis/', survey_views.run_sentiment_analysis_view, name='run_sentiment_analysis'),
    path('admin/survey/<int:survey_id>/generate-summary/', survey_views.generate_survey_summary_view, name='generate_survey_summary'),
    
    # Django admin - MUST come AFTER custom admin URLs
    path('admin/', admin.site.urls),
    
    # App URLs
    path('accounts/', include('accounts.urls')),
    path('surveys/', include('surveys.urls')),
    path('analytics/', include('analytics.urls')),
    
    # Public URLs at root
    path('', survey_views.landing_view, name='landing'),
    path('dashboard/', survey_views.dashboard_view, name='dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
