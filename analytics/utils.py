from django.db.models import Count, Q, Avg
from surveys.models import Survey, Response, ResponseAnswer, SentimentAnalysis
import logging

logger = logging.getLogger(__name__)


def get_survey_analytics(survey):
    """Get analytics data for a survey"""
    responses = Response.objects.filter(survey=survey, is_complete=True)
    total_responses = responses.count()

    sentiments = SentimentAnalysis.objects.filter(
        response__survey=survey
    ).values('sentiment').annotate(count=Count('id'))

    sentiment_data = {
        'positive': 0,
        'neutral': 0,
        'negative': 0,
    }

    for item in sentiments:
        sentiment_data[item['sentiment']] = item['count']

    return {
        'total_responses': total_responses,
        'completion_rate': survey.completion_rate,
        'sentiments': sentiment_data,
        'positive_percentage': (sentiment_data['positive'] / total_responses * 100) if total_responses > 0 else 0,
        'neutral_percentage': (sentiment_data['neutral'] / total_responses * 100) if total_responses > 0 else 0,
        'negative_percentage': (sentiment_data['negative'] / total_responses * 100) if total_responses > 0 else 0,
    }


def get_question_analytics(question):
    """Get analytics for a specific question"""
    responses = ResponseAnswer.objects.filter(question=question)

    if question.question_type == 'rating':
        ratings = responses.filter(answer_rating__isnull=False).values('answer_rating').annotate(count=Count('id'))
        return {'type': 'rating', 'data': list(ratings)}

    elif question.question_type == 'multiple_choice':
        choices = responses.filter(answer_option__isnull=False).values('answer_option__option_text').annotate(count=Count('id'))
        return {'type': 'multiple_choice', 'data': list(choices)}

    else:  # text
        return {'type': 'text', 'data': [{'answer_text': r.answer_text} for r in responses.filter(answer_text__isnull=False)]}


def get_platform_analytics(user):
    """Get overall platform analytics for admin"""
    surveys = Survey.objects.filter(created_by=user)
    total_surveys = surveys.count()
    total_participants = Response.objects.filter(survey__created_by=user).values('user').distinct().count()
    total_responses = Response.objects.filter(survey__created_by=user, is_complete=True).count()
    average_completion_rate = surveys.aggregate(avg_rate=Avg('responses__is_complete'))

    sentiments = SentimentAnalysis.objects.filter(
        response__survey__created_by=user
    ).values('sentiment').annotate(count=Count('id'))

    sentiment_data = {
        'positive': 0,
        'neutral': 0,
        'negative': 0,
    }

    for item in sentiments:
        sentiment_data[item['sentiment']] = item['count']

    total_sentiment_responses = sum(sentiment_data.values())

    return {
        'total_surveys': total_surveys,
        'total_participants': total_participants,
        'total_responses': total_responses,
        'sentiments': sentiment_data,
        'positive_percentage': (sentiment_data['positive'] / total_sentiment_responses * 100) if total_sentiment_responses > 0 else 0,
        'neutral_percentage': (sentiment_data['neutral'] / total_sentiment_responses * 100) if total_sentiment_responses > 0 else 0,
        'negative_percentage': (sentiment_data['negative'] / total_sentiment_responses * 100) if total_sentiment_responses > 0 else 0,
    }
