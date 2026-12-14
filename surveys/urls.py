from django.urls import path
from . import views

urlpatterns = [
    # Admin pages
    path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/surveys/', views.all_surveys_view, name='all_surveys'),
    path('admin/create/', views.create_survey_view, name='create_survey'),
    path('admin/survey/<int:survey_id>/edit/', views.edit_survey_view, name='edit_survey'),
    path('admin/survey/<int:survey_id>/publish/', views.publish_survey_view, name='publish_survey'),
    path('admin/survey/<int:survey_id>/close/', views.close_survey_view, name='close_survey'),
    path('admin/survey/<int:survey_id>/results/', views.survey_results_view, name='survey_results'),
    path('admin/question/add/<int:survey_id>/', views.add_question_view, name='add_question'),
    path('admin/question/<int:question_id>/edit/', views.edit_question_view, name='edit_question'),
    path('admin/question/<int:question_id>/delete/', views.delete_question_view, name='delete_question'),
    path('admin/question/<int:question_id>/add-option/', views.add_question_option_view, name='add_question_option'),
    path('admin/ai-generator/', views.ai_generator_view, name='ai_generator'),
    path('admin/save-ai-survey/', views.save_ai_survey_view, name='save_ai_survey'),
    path('admin/survey/<int:survey_id>/sentiment-analysis/', views.run_sentiment_analysis_view, name='run_sentiment_analysis'),
    path('admin/survey/<int:survey_id>/generate-summary/', views.generate_survey_summary_view, name='generate_survey_summary'),

    # User pages
    path('user/surveys/', views.user_surveys_view, name='user_surveys'),
    path('survey/<int:survey_id>/landing/', views.survey_landing_view, name='survey_landing'),
    path('survey/<int:survey_id>/intro/', views.survey_introduction_view, name='survey_introduction'),
    path('survey/<int:survey_id>/restart/', views.restart_survey_view, name='restart_survey'),
    path('survey/<int:survey_id>/take/', views.take_survey_view, name='take_survey'),
    path('survey/<int:survey_id>/take/<int:question_num>/', views.take_survey_view, name='take_survey_question'),
    path('survey/<int:survey_id>/review/', views.survey_review_view, name='survey_review'),
    path('survey/<int:survey_id>/thankyou/', views.survey_thankyou_view, name='survey_thankyou'),
]
