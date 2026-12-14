"""
AI Engine Service for EGM integration
"""
import logging

logger = logging.getLogger(__name__)


def generate_survey_questions(topic):
    """
    Generate survey questions using EGM.
    In production, this would call the actual EGM API.
    """
    prompt = f"""Create a professional survey on: {topic}

Include:
- 5 Rating Questions (1-5 scale)
- 3 Multiple Choice Questions
- 2 Open-Ended Text Questions

Return structured output with question text and type."""

    generated_questions = [
        {
            'question_text': f'How satisfied are you with our {topic}?',
            'question_type': 'rating',
            'options': []
        },
        {
            'question_text': f'What is your overall opinion on {topic}?',
            'question_type': 'multiple_choice',
            'options': ['Very Positive', 'Positive', 'Neutral', 'Negative', 'Very Negative']
        },
        {
            'question_text': f'How likely are you to recommend our {topic} to others?',
            'question_type': 'rating',
            'options': []
        },
        {
            'question_text': f'Which aspect of {topic} matters most to you?',
            'question_type': 'multiple_choice',
            'options': ['Quality', 'Price', 'Service', 'Innovation', 'Support']
        },
        {
            'question_text': f'Rate your experience with {topic}.',
            'question_type': 'rating',
            'options': []
        },
        {
            'question_text': f'What improvements would you suggest for {topic}?',
            'question_type': 'text',
            'options': []
        },
        {
            'question_text': f'How frequently do you use {topic}?',
            'question_type': 'multiple_choice',
            'options': ['Daily', 'Weekly', 'Monthly', 'Rarely', 'Never']
        },
        {
            'question_text': f'What additional features would enhance {topic}?',
            'question_type': 'text',
            'options': []
        },
        {
            'question_text': f'Rate the value for money of {topic}.',
            'question_type': 'rating',
            'options': []
        },
        {
            'question_text': f'Would you consider alternative solutions to {topic}?',
            'question_type': 'multiple_choice',
            'options': ['Definitely Yes', 'Probably Yes', 'Not Sure', 'Probably No', 'Definitely No']
        },
        {
            'question_text': f'Rate your confidence in {topic}.',
            'question_type': 'rating',
            'options': []
        },
        {
            'question_text': f'Any other comments about {topic}?',
            'question_type': 'text',
            'options': []
        },
    ]

    logger.info(f"Generated {len(generated_questions)} survey questions for topic: {topic}")
    return generated_questions


def analyze_sentiment(text):
    """
    Analyze sentiment of response text using EGM.
    In production, this would call the actual EGM API.
    """
    text_lower = text.lower()

    positive_words = ['good', 'great', 'excellent', 'amazing', 'love', 'perfect', 'wonderful',
                     'fantastic', 'awesome', 'best', 'happy', 'satisfied', 'impressed']
    negative_words = ['bad', 'terrible', 'awful', 'hate', 'poor', 'worst', 'disappointing',
                     'frustrated', 'angry', 'sad', 'unhappy', 'unsatisfied']

    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)

    if positive_count > negative_count:
        sentiment = 'positive'
        confidence = min(0.95, 0.5 + (positive_count * 0.1))
    elif negative_count > positive_count:
        sentiment = 'negative'
        confidence = min(0.95, 0.5 + (negative_count * 0.1))
    else:
        sentiment = 'neutral'
        confidence = 0.5

    # Extract topics
    topics = []
    topic_keywords = {
        'product': ['product', 'feature', 'quality'],
        'service': ['service', 'support', 'help'],
        'price': ['price', 'cost', 'expensive', 'cheap'],
        'experience': ['experience', 'interaction', 'engagement'],
    }

    for topic, keywords in topic_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            topics.append(topic)

    return {
        'sentiment': sentiment,
        'confidence_score': confidence,
        'detected_topics': ', '.join(topics) if topics else 'general',
        'key_insights': f"Sentiment analysis completed. Text contains {len(text.split())} words."
    }
