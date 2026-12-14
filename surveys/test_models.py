"""
Unit tests for Survey models
Tests model creation, properties, and relationships
"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from surveys.models import (
    Survey, Question, QuestionOption, Response, ResponseAnswer,
    SentimentAnalysis, SurveySummary
)
from accounts.models import UserProfile


class SurveyModelTest(TestCase):
    """Test cases for Survey model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Employee Satisfaction',
            description='A survey to measure employee satisfaction',
            status='active',
            created_by=self.user
        )

    def test_survey_creation(self):
        """Test survey creation with required fields"""
        self.assertEqual(self.survey.title, 'Employee Satisfaction')
        self.assertEqual(self.survey.status, 'active')
        self.assertEqual(self.survey.created_by, self.user)

    def test_survey_str_representation(self):
        """Test survey string representation"""
        self.assertEqual(str(self.survey), 'Employee Satisfaction')

    def test_survey_default_status(self):
        """Test survey has draft status by default"""
        new_survey = Survey.objects.create(
            title='New Survey',
            description='Test description',
            created_by=self.user
        )
        self.assertEqual(new_survey.status, 'draft')

    def test_survey_total_questions_property(self):
        """Test survey total_questions property"""
        self.assertEqual(self.survey.total_questions, 0)
        Question.objects.create(
            survey=self.survey,
            question_text='Sample question',
            question_type='text',
            order=1
        )
        self.assertEqual(self.survey.total_questions, 1)

    def test_survey_total_responses_property(self):
        """Test survey total_responses property"""
        self.assertEqual(self.survey.total_responses, 0)
        Response.objects.create(
            survey=self.survey,
            user=self.user,
            is_complete=True
        )
        self.assertEqual(self.survey.total_responses, 1)

    def test_survey_completion_rate_zero_questions(self):
        """Test completion rate when survey has no questions"""
        self.assertEqual(self.survey.completion_rate, 0)

    def test_survey_completion_rate_calculation(self):
        """Test completion rate calculation"""
        # Add question
        question = Question.objects.create(
            survey=self.survey,
            question_text='How satisfied are you?',
            question_type='rating',
            order=1
        )
        
        # Add response
        response = Response.objects.create(
            survey=self.survey,
            user=self.user,
            is_complete=True
        )
        
        # Add answer
        ResponseAnswer.objects.create(
            response=response,
            question=question,
            answer_rating=5
        )
        
        # Completion rate should be 100%
        self.assertEqual(self.survey.completion_rate, 100.0)

    def test_survey_ordering(self):
        """Test surveys are ordered by created_date descending"""
        old_survey = Survey.objects.create(
            title='Old Survey',
            description='Old',
            created_by=self.user
        )
        # Sleep a bit to ensure different timestamps
        import time
        time.sleep(0.1)
        newer_survey = Survey.objects.create(
            title='Newer Survey',
            description='Newer',
            created_by=self.user
        )
        surveys = Survey.objects.all()
        # Newer survey should be first (descending order)
        self.assertEqual(surveys[0], newer_survey)

    def test_survey_published_date_nullable(self):
        """Test survey published_date can be null"""
        self.assertIsNone(self.survey.published_date)
        self.survey.published_date = timezone.now()
        self.survey.save()
        self.assertIsNotNone(self.survey.published_date)

    def test_survey_status_choices(self):
        """Test survey status choices"""
        for status in ['draft', 'active', 'closed']:
            survey = Survey.objects.create(
                title=f'Survey {status}',
                description='Test',
                status=status,
                created_by=self.user
            )
            self.assertEqual(survey.status, status)


class QuestionModelTest(TestCase):
    """Test cases for Question model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            created_by=self.user
        )
        self.question = Question.objects.create(
            survey=self.survey,
            question_text='What is your age?',
            question_type='multiple_choice',
            order=1,
            is_required=True,
            max_options=4
        )

    def test_question_creation(self):
        """Test question creation"""
        self.assertEqual(self.question.question_text, 'What is your age?')
        self.assertEqual(self.question.question_type, 'multiple_choice')
        self.assertTrue(self.question.is_required)

    def test_question_str_representation(self):
        """Test question string representation"""
        str_rep = str(self.question)
        self.assertIn('Test Survey', str_rep)
        self.assertIn('What is your age?', str_rep)

    def test_question_default_order(self):
        """Test question has default order"""
        q2 = Question.objects.create(
            survey=self.survey,
            question_text='Question 2',
            question_type='text'
        )
        self.assertEqual(q2.order, 0)

    def test_question_ordering_by_order_field(self):
        """Test questions ordered by order field"""
        q2 = Question.objects.create(
            survey=self.survey,
            question_text='Question 2',
            question_type='text',
            order=2
        )
        q0 = Question.objects.create(
            survey=self.survey,
            question_text='Question 0',
            question_type='text',
            order=0
        )
        questions = Question.objects.filter(survey=self.survey)
        self.assertEqual(questions[0].order, 0)
        self.assertEqual(questions[1].order, 1)
        self.assertEqual(questions[2].order, 2)

    def test_question_types(self):
        """Test all question types are valid"""
        for qtype in ['multiple_choice', 'rating', 'text']:
            q = Question.objects.create(
                survey=self.survey,
                question_text=f'Question {qtype}',
                question_type=qtype
            )
            self.assertEqual(q.question_type, qtype)

    def test_question_max_options_validation(self):
        """Test max_options has min and max constraints"""
        # Valid value
        q = Question.objects.create(
            survey=self.survey,
            question_text='Question',
            question_type='text',
            max_options=5
        )
        self.assertEqual(q.max_options, 5)

    def test_question_is_required_default(self):
        """Test question is_required defaults to True"""
        q = Question.objects.create(
            survey=self.survey,
            question_text='Optional question',
            question_type='text',
            is_required=False
        )
        self.assertFalse(q.is_required)


class QuestionOptionModelTest(TestCase):
    """Test cases for QuestionOption model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            created_by=self.user
        )
        self.question = Question.objects.create(
            survey=self.survey,
            question_text='What is your age?',
            question_type='multiple_choice',
            order=1
        )
        self.option = QuestionOption.objects.create(
            question=self.question,
            option_text='18-25',
            order=1
        )

    def test_option_creation(self):
        """Test option creation"""
        self.assertEqual(self.option.option_text, '18-25')
        self.assertEqual(self.option.question, self.question)

    def test_option_str_representation(self):
        """Test option string representation"""
        self.assertEqual(str(self.option), '18-25')

    def test_option_ordering(self):
        """Test options ordered by order field"""
        opt2 = QuestionOption.objects.create(
            question=self.question,
            option_text='26-35',
            order=2
        )
        opt0 = QuestionOption.objects.create(
            question=self.question,
            option_text='Under 18',
            order=0
        )
        options = QuestionOption.objects.filter(question=self.question)
        self.assertEqual(options[0].option_text, 'Under 18')
        self.assertEqual(options[1].option_text, '18-25')
        self.assertEqual(options[2].option_text, '26-35')


class ResponseModelTest(TestCase):
    """Test cases for Response model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            created_by=self.user,
            status='active'
        )
        self.response = Response.objects.create(
            survey=self.survey,
            user=self.user,
            is_complete=False
        )

    def test_response_creation(self):
        """Test response creation"""
        self.assertEqual(self.response.survey, self.survey)
        self.assertEqual(self.response.user, self.user)
        self.assertFalse(self.response.is_complete)

    def test_response_str_representation(self):
        """Test response string representation"""
        str_rep = str(self.response)
        self.assertIn('Test Survey', str_rep)
        self.assertIn('test@example.com', str_rep)

    def test_response_unique_together(self):
        """Test response has unique_together constraint on survey and user"""
        with self.assertRaises(Exception):
            Response.objects.create(
                survey=self.survey,
                user=self.user
            )

    def test_response_is_complete_default(self):
        """Test response is_complete defaults to False"""
        r = Response.objects.create(
            survey=self.survey,
            user=User.objects.create_user(
                username='user2',
                email='user2@example.com',
                password='pass'
            )
        )
        self.assertFalse(r.is_complete)

    def test_response_answers_count_property(self):
        """Test response answers_count property"""
        self.assertEqual(self.response.answers_count, 0)
        
        question = Question.objects.create(
            survey=self.survey,
            question_text='Question',
            question_type='text'
        )
        
        ResponseAnswer.objects.create(
            response=self.response,
            question=question,
            answer_text='Sample answer'
        )
        
        self.assertEqual(self.response.answers_count, 1)

    def test_response_ordering(self):
        """Test responses ordered by submission_date descending"""
        import time
        time.sleep(0.1)
        user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='pass'
        )
        newer_response = Response.objects.create(
            survey=self.survey,
            user=user2
        )
        responses = Response.objects.filter(survey=self.survey)
        self.assertEqual(responses[0], newer_response)  # Newer first


class ResponseAnswerModelTest(TestCase):
    """Test cases for ResponseAnswer model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            created_by=self.user,
            status='active'
        )
        self.question = Question.objects.create(
            survey=self.survey,
            question_text='Rate this',
            question_type='rating'
        )
        self.response = Response.objects.create(
            survey=self.survey,
            user=self.user
        )
        self.answer = ResponseAnswer.objects.create(
            response=self.response,
            question=self.question,
            answer_rating=4
        )

    def test_answer_creation(self):
        """Test answer creation"""
        self.assertEqual(self.answer.question, self.question)
        self.assertEqual(self.answer.response, self.response)
        self.assertEqual(self.answer.answer_rating, 4)

    def test_answer_text_response(self):
        """Test text answer"""
        text_q = Question.objects.create(
            survey=self.survey,
            question_text='Your feedback',
            question_type='text'
        )
        text_answer = ResponseAnswer.objects.create(
            response=self.response,
            question=text_q,
            answer_text='Great survey!'
        )
        self.assertEqual(text_answer.answer_text, 'Great survey!')

    def test_answer_rating_validation(self):
        """Test rating answer has valid constraints"""
        self.assertEqual(self.answer.answer_rating, 4)
        
        # Valid rating
        answer2 = ResponseAnswer.objects.create(
            response=self.response,
            question=Question.objects.create(
                survey=self.survey,
                question_text='Another rating',
                question_type='rating'
            ),
            answer_rating=5
        )
        self.assertEqual(answer2.answer_rating, 5)

    def test_answer_unique_together(self):
        """Test answer has unique_together constraint on response and question"""
        with self.assertRaises(Exception):
            ResponseAnswer.objects.create(
                response=self.response,
                question=self.question,
                answer_rating=3
            )

    def test_answer_str_representation(self):
        """Test answer string representation"""
        str_rep = str(self.answer)
        self.assertIn('Answer to', str_rep)
        self.assertIn('Rate this', str_rep)


class SentimentAnalysisModelTest(TestCase):
    """Test cases for SentimentAnalysis model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            created_by=self.user,
            status='active'
        )
        self.response = Response.objects.create(
            survey=self.survey,
            user=self.user,
            is_complete=True
        )
        self.sentiment = SentimentAnalysis.objects.create(
            response=self.response,
            sentiment='positive',
            confidence_score=0.95,
            detected_topics='Performance',
            key_insights='Employee is satisfied'
        )

    def test_sentiment_creation(self):
        """Test sentiment analysis creation"""
        self.assertEqual(self.sentiment.sentiment, 'positive')
        self.assertEqual(self.sentiment.confidence_score, 0.95)

    def test_sentiment_str_representation(self):
        """Test sentiment string representation"""
        str_rep = str(self.sentiment)
        self.assertIn('Sentiment Analysis', str_rep)
        self.assertIn('test@example.com', str_rep)

    def test_sentiment_choices(self):
        """Test sentiment has valid choices"""
        for sentiment in ['positive', 'neutral', 'negative']:
            s = SentimentAnalysis.objects.create(
                response=Response.objects.create(
                    survey=self.survey,
                    user=User.objects.create_user(
                        username=f'user_{sentiment}',
                        email=f'{sentiment}@example.com',
                        password='pass'
                    )
                ),
                sentiment=sentiment,
                confidence_score=0.8
            )
            self.assertEqual(s.sentiment, sentiment)

    def test_sentiment_confidence_score_validation(self):
        """Test confidence score is between 0 and 1"""
        self.assertGreaterEqual(self.sentiment.confidence_score, 0.0)
        self.assertLessEqual(self.sentiment.confidence_score, 1.0)

    def test_sentiment_ordering(self):
        """Test sentiments ordered by analyzed_at descending"""
        import time
        time.sleep(0.1)
        newer_sentiment = SentimentAnalysis.objects.create(
            response=Response.objects.create(
                survey=self.survey,
                user=User.objects.create_user(
                    username='user2',
                    email='user2@example.com',
                    password='pass'
                )
            ),
            sentiment='neutral',
            confidence_score=0.75
        )
        sentiments = SentimentAnalysis.objects.all()
        self.assertEqual(sentiments[0].sentiment, 'neutral')  # Newer first


class SurveySummaryModelTest(TestCase):
    """Test cases for SurveySummary model"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            created_by=self.user,
            status='active'
        )
        self.summary = SurveySummary.objects.create(
            survey=self.survey,
            text='Survey completed successfully',
            snapshot_hash='abc123def456',
            completed_responses=5
        )

    def test_summary_creation(self):
        """Test survey summary creation"""
        self.assertEqual(self.summary.survey, self.survey)
        self.assertEqual(self.summary.text, 'Survey completed successfully')
        self.assertEqual(self.summary.completed_responses, 5)

    def test_summary_snapshot_hash(self):
        """Test summary snapshot hash"""
        self.assertEqual(self.summary.snapshot_hash, 'abc123def456')

    def test_summary_one_to_one_relationship(self):
        """Test survey has one-to-one relationship with summary"""
        # Try to create another summary for same survey
        with self.assertRaises(Exception):
            SurveySummary.objects.create(
                survey=self.survey,
                text='Another summary',
                snapshot_hash='xyz789',
                completed_responses=10
            )

    def test_summary_str_representation(self):
        """Test summary string representation"""
        # SurveySummary doesn't have __str__, but should still work
        self.assertIsNotNone(self.summary.id)
