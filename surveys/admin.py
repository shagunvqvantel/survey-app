from django.contrib import admin
from .models import Survey, Question, QuestionOption, Response, ResponseAnswer, SentimentAnalysis


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'status', 'created_date', 'total_responses')
    list_filter = ('status', 'created_date')
    search_fields = ('title', 'created_by__email')
    readonly_fields = ('created_date', 'updated_date', 'published_date')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('survey', 'question_text', 'question_type', 'max_options', 'order')
    list_filter = ('question_type', 'survey')
    search_fields = ('question_text', 'survey__title')
    fieldsets = (
        ('Question Details', {
            'fields': ('survey', 'question_text', 'question_type', 'order', 'is_required')
        }),
        ('Options', {
            'fields': ('max_options',),
            'description': 'Set the maximum number of options allowed for this question (applies to multiple choice questions only). Default is 3.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(QuestionOption)
class QuestionOptionAdmin(admin.ModelAdmin):
    list_display = ('question', 'option_text', 'order', 'get_options_count')
    list_filter = ('question',)
    
    def get_options_count(self, obj):
        return f"{obj.question.options.count()}/{obj.question.max_options}"
    get_options_count.short_description = 'Options (Current/Max)'


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ('survey', 'user', 'submission_date', 'is_complete')
    list_filter = ('survey', 'is_complete', 'submission_date')
    search_fields = ('user__email', 'survey__title')
    readonly_fields = ('submission_date', 'updated_date')


@admin.register(ResponseAnswer)
class ResponseAnswerAdmin(admin.ModelAdmin):
    list_display = ('question', 'response', 'answer_rating', 'created_at')
    list_filter = ('created_at', 'question__survey')
    search_fields = ('response__user__email', 'question__survey__title')


@admin.register(SentimentAnalysis)
class SentimentAnalysisAdmin(admin.ModelAdmin):
    list_display = ('response', 'sentiment', 'confidence_score', 'analyzed_at')
    list_filter = ('sentiment', 'analyzed_at')
    search_fields = ('response__user__email', 'detected_topics')
    readonly_fields = ('analyzed_at',)
