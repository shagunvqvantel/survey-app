"""
AI Engine Service for EGM integration
"""
import logging

logger = logging.getLogger(__name__)


def generate_survey_questions(topic, rating_count=5, multiple_choice_count=3, text_count=2):
    """
    Generate survey questions using EGM based on requested category counts.
    In production, this would call the actual EGM API.
    """
    rating_count = max(0, min(20, int(rating_count)))
    multiple_choice_count = max(0, min(20, int(multiple_choice_count)))
    text_count = max(0, min(20, int(text_count)))

    prompt = f"""Create a professional survey on: {topic}

Include:
- {rating_count} Rating Questions (1-5 scale)
- {multiple_choice_count} Multiple Choice Questions
- {text_count} Descriptive / Open-Ended Text Questions

Return structured output with question text and type."""

    rating_pool = [
        f'How satisfied are you with our {topic}?',
        f'How likely are you to recommend our {topic} to others?',
        f'Rate your overall experience with {topic}.',
        f'Rate the value and effectiveness of {topic}.',
        f'Rate your confidence in {topic}.',
        f'How well does {topic} meet your expectations?',
        f'Rate the ease of use and accessibility of {topic}.',
        f'How would you rate the quality of {topic}?',
        f'How responsive is the support around {topic}?',
        f'How consistent is your experience with {topic}?',
    ]

    mcq_pool = [
        (
            f'What is your overall opinion on {topic}?',
            ['Very Positive', 'Positive', 'Neutral', 'Negative', 'Very Negative'],
        ),
        (
            f'Which aspect of {topic} matters most to you?',
            ['Quality', 'Ease of Use', 'Support', 'Reliability', 'Value'],
        ),
        (
            f'How frequently do you engage with {topic}?',
            ['Daily', 'Weekly', 'Monthly', 'Rarely', 'Never'],
        ),
        (
            f'Would you consider alternative solutions to {topic}?',
            ['Definitely Yes', 'Probably Yes', 'Not Sure', 'Probably No', 'Definitely No'],
        ),
        (
            f'How did you first learn about {topic}?',
            ['Team / Colleague', 'Email / Newsletter', 'Internal Portal', 'Search', 'Other'],
        ),
        (
            f'What is your primary goal when using {topic}?',
            ['Save Time', 'Improve Quality', 'Collaborate', 'Learn More', 'Other'],
        ),
        (
            f'How clear is the communication regarding {topic}?',
            ['Very Clear', 'Somewhat Clear', 'Neutral', 'Unclear', 'Very Unclear'],
        ),
        (
            f'Which area of {topic} needs the most improvement?',
            ['Speed', 'Documentation', 'Features', 'Support', 'None'],
        ),
    ]

    text_pool = [
        f'What improvements would you suggest for {topic}?',
        f'What additional features or changes would enhance {topic}?',
        f'Describe what works best for you in {topic}.',
        f'Share any challenges you have faced with {topic}.',
        f'What specific outcome are you hoping to achieve with {topic}?',
        f'Any other comments or feedback about {topic}?',
    ]

    generated_questions = []

    for i in range(rating_count):
        if i < len(rating_pool):
            q_text = rating_pool[i]
        else:
            q_text = f'Rate aspect #{i + 1} of {topic} on a scale of 1 to 5.'
        generated_questions.append({
            'question_text': q_text,
            'question_type': 'rating',
            'options': [],
        })

    for i in range(multiple_choice_count):
        if i < len(mcq_pool):
            q_text, opts = mcq_pool[i]
        else:
            q_text = f'Which option best describes your experience with {topic} (item #{i + 1})?'
            opts = ['Strongly Agree', 'Agree', 'Neutral', 'Disagree', 'Strongly Disagree']
        generated_questions.append({
            'question_text': q_text,
            'question_type': 'multiple_choice',
            'options': list(opts),
        })

    for i in range(text_count):
        if i < len(text_pool):
            q_text = text_pool[i]
        else:
            q_text = f'Please share additional descriptive feedback on {topic} (question #{i + 1}).'
        generated_questions.append({
            'question_text': q_text,
            'question_type': 'text',
            'options': [],
        })

    logger.info(
        f"Generated {len(generated_questions)} survey questions for topic: {topic} "
        f"(rating={rating_count}, mcq={multiple_choice_count}, text={text_count})"
    )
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
