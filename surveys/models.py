from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

SURVEY_STATUS = [
    ('draft', 'Draft'),
    ('active', 'Active'),
    ('closed', 'Closed'),
]

QUESTION_TYPES = [
    ('multiple_choice', 'Multiple Choice'),
    ('rating', 'Rating'),
    ('text', 'Text/Paragraph'),
]

SENTIMENT_CHOICES = [
    ('positive', 'Positive'),
    ('neutral', 'Neutral'),
    ('negative', 'Negative'),
]


class Survey(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=SURVEY_STATUS, default='draft')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='surveys')
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    published_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_date']

    @property
    def total_responses(self):
        return self.responses.count()

    @property
    def total_questions(self):
        return self.questions.count()

    @property
    def completion_rate(self):
        if self.total_questions == 0:
            return 0
        total_possible = self.total_responses * self.total_questions
        if total_possible == 0:
            return 0
        actual = sum(r.answers.count() for r in self.responses.all())
        return round((actual / total_possible) * 100, 2)


class Question(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    order = models.IntegerField(default=0)
    is_required = models.BooleanField(default=True)
    max_options = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(10)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.survey.title} - {self.question_text[:50]}"


class QuestionOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=255)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.option_text


class Response(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='responses')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='survey_responses', null=True, blank=True)
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    submission_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_complete = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['survey', 'user'],
                condition=models.Q(user__isnull=False),
                name='unique_survey_user_response',
            ),
            models.UniqueConstraint(
                fields=['survey', 'session_key'],
                condition=models.Q(session_key__isnull=False),
                name='unique_survey_session_response',
            ),
        ]
        ordering = ['-submission_date']

    def __str__(self):
        respondent = self.user.email if self.user else 'Anonymous'
        return f"{self.survey.title} - {respondent}"

    @property
    def answers_count(self):
        return self.answers.count()


class ResponseAnswer(models.Model):
    response = models.ForeignKey(Response, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    answer_text = models.TextField(blank=True, null=True)
    answer_option = models.ForeignKey(QuestionOption, on_delete=models.SET_NULL, null=True, blank=True)
    answer_rating = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('response', 'question')

    def __str__(self):
        return f"Answer to {self.question.question_text[:30]}"


class SentimentAnalysis(models.Model):
    response = models.OneToOneField(Response, on_delete=models.CASCADE, related_name='sentiment')
    sentiment = models.CharField(max_length=20, choices=SENTIMENT_CHOICES)
    confidence_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    detected_topics = models.TextField(blank=True)
    key_insights = models.TextField(blank=True)
    analyzed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-analyzed_at']

    def __str__(self):
        respondent = self.response.user.email if self.response.user else 'Anonymous'
        return f"Sentiment Analysis - {respondent}"


class SurveySummary(models.Model):
    survey = models.OneToOneField(Survey, on_delete=models.CASCADE, related_name='summary')
    text = models.TextField()
    snapshot_hash = models.CharField(max_length=64)
    completed_responses = models.PositiveIntegerField()
    generated_at = models.DateTimeField(auto_now=True)
