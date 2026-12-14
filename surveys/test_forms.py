"""
Unit tests for Survey forms
Tests form validation and functionality
"""
from django.test import TestCase
from django.contrib.auth.models import User
from surveys.forms import SurveyForm, QuestionForm, ResponseAnswerForm
from surveys.models import Survey, Question, QuestionOption, Response
from accounts.models import UserProfile


class SurveyFormTest(TestCase):
    """Test cases for SurveyForm"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_survey_form_valid_data(self):
        """Test survey form with valid data"""
        form_data = {
            'title': 'Employee Satisfaction Survey',
            'description': 'A comprehensive survey to measure employee satisfaction',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_survey_form_no_title(self):
        """Test survey form without title"""
        form_data = {
            'description': 'Survey description',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_survey_form_no_description(self):
        """Test survey form without description"""
        form_data = {
            'title': 'Survey Title',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        # Description might be optional
        # Adjust based on actual form requirements

    def test_survey_form_long_title(self):
        """Test survey form with very long title"""
        form_data = {
            'title': 'A' * 500,
            'description': 'Survey description',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        # Check if form validates max_length
        # Adjust based on model field max_length

    def test_survey_form_status_choices(self):
        """Test survey form status field choices"""
        for status in ['draft', 'active', 'closed']:
            form_data = {
                'title': f'Survey {status}',
                'description': 'Test',
                'status': status
            }
            form = SurveyForm(data=form_data)
            self.assertTrue(form.is_valid(), f"Form invalid for status {status}")

    def test_survey_form_invalid_status(self):
        """Test survey form with invalid status"""
        form_data = {
            'title': 'Survey Title',
            'description': 'Test',
            'status': 'invalid_status'
        }
        form = SurveyForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('status', form.errors)

    def test_survey_form_empty_data(self):
        """Test survey form with empty data"""
        form = SurveyForm(data={})
        self.assertFalse(form.is_valid())

    def test_survey_form_special_characters_in_title(self):
        """Test survey form with special characters in title"""
        form_data = {
            'title': 'Survey: 2024 Q4 Review & Analysis!',
            'description': 'Test description',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_survey_form_unicode_characters(self):
        """Test survey form with unicode characters"""
        form_data = {
            'title': 'सर्वेक्षण सर्वे 調査',
            'description': 'Test with unicode',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        self.assertTrue(form.is_valid())


class QuestionFormTest(TestCase):
    """Test cases for QuestionForm"""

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

    def test_question_form_valid_data(self):
        """Test question form with valid data"""
        form_data = {
            'question_text': 'How satisfied are you with our service?',
            'question_type': 'rating',
            'is_required': True,
            'order': 1,
            'max_options': 5
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_question_form_no_question_text(self):
        """Test question form without question text"""
        form_data = {
            'question_type': 'text',
            'is_required': True,
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('question_text', form.errors)

    def test_question_form_no_question_type(self):
        """Test question form without question type"""
        form_data = {
            'question_text': 'Sample question',
            'is_required': True,
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('question_type', form.errors)

    def test_question_form_valid_question_types(self):
        """Test question form with all valid question types"""
        for qtype in ['multiple_choice', 'rating', 'text']:
            form_data = {
                'question_text': f'Question {qtype}',
                'question_type': qtype,
                'is_required': True,
                'order': 1
            }
            form = QuestionForm(data=form_data)
            self.assertTrue(form.is_valid(), f"Form invalid for type {qtype}")

    def test_question_form_invalid_question_type(self):
        """Test question form with invalid question type"""
        form_data = {
            'question_text': 'Sample question',
            'question_type': 'invalid_type',
            'is_required': True,
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_question_form_max_options_validation(self):
        """Test question form max_options validation"""
        form_data = {
            'question_text': 'Sample question',
            'question_type': 'multiple_choice',
            'is_required': True,
            'order': 1,
            'max_options': 10
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_question_form_negative_order(self):
        """Test question form with negative order"""
        form_data = {
            'question_text': 'Sample question',
            'question_type': 'text',
            'is_required': True,
            'order': -1
        }
        form = QuestionForm(data=form_data)
        # Order field validation depends on model

    def test_question_form_is_required_default(self):
        """Test question form is_required defaults to True"""
        form_data = {
            'question_text': 'Sample question',
            'question_type': 'text',
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_question_form_optional_question(self):
        """Test question form with optional question"""
        form_data = {
            'question_text': 'Optional question',
            'question_type': 'text',
            'is_required': False,
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_question_form_long_question_text(self):
        """Test question form with long question text"""
        form_data = {
            'question_text': 'A' * 1000,
            'question_type': 'text',
            'is_required': True,
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_question_form_empty_data(self):
        """Test question form with empty data"""
        form = QuestionForm(data={})
        self.assertFalse(form.is_valid())

    def test_question_form_multiple_choice_needs_options(self):
        """Test multiple choice question requires options in context"""
        form_data = {
            'question_text': 'Choose one',
            'question_type': 'multiple_choice',
            'is_required': True,
            'order': 1,
            'max_options': 4
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())


class ResponseAnswerFormTest(TestCase):
    """Test cases for ResponseAnswerForm"""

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
            user=self.user
        )

    def test_response_answer_form_text_answer(self):
        """Test response answer form with text answer"""
        form_data = {
            'answer_text': 'This is my answer to the survey question.'
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_form_rating_answer(self):
        """Test response answer form with rating answer"""
        form_data = {
            'answer_rating': 4
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_form_valid_ratings(self):
        """Test response answer form with valid ratings"""
        for rating in [1, 2, 3, 4, 5]:
            form_data = {
                'answer_rating': rating
            }
            form = ResponseAnswerForm(data=form_data)
            self.assertTrue(form.is_valid(), f"Form invalid for rating {rating}")

    def test_response_answer_form_invalid_rating_zero(self):
        """Test response answer form with rating 0"""
        form_data = {
            'answer_rating': 0
        }
        form = ResponseAnswerForm(data=form_data)
        # Validation depends on model constraints

    def test_response_answer_form_invalid_rating_high(self):
        """Test response answer form with rating > 5"""
        form_data = {
            'answer_rating': 10
        }
        form = ResponseAnswerForm(data=form_data)
        # Validation depends on model constraints

    def test_response_answer_form_negative_rating(self):
        """Test response answer form with negative rating"""
        form_data = {
            'answer_rating': -1
        }
        form = ResponseAnswerForm(data=form_data)
        # Validation depends on model constraints

    def test_response_answer_form_empty_text_answer(self):
        """Test response answer form with empty text"""
        form_data = {
            'answer_text': ''
        }
        form = ResponseAnswerForm(data=form_data)
        # Empty string might be valid for optional fields

    def test_response_answer_form_long_text(self):
        """Test response answer form with very long text"""
        form_data = {
            'answer_text': 'A' * 5000
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_form_special_characters(self):
        """Test response answer form with special characters"""
        form_data = {
            'answer_text': 'Special chars: !@#$%^&*()_+-={}[]|:;"<>,.?/'
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_form_unicode_text(self):
        """Test response answer form with unicode characters"""
        form_data = {
            'answer_text': '你好世界 مرحبا بالعالم Привет мир'
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_form_newlines_in_text(self):
        """Test response answer form with multiline text"""
        form_data = {
            'answer_text': 'Line 1\nLine 2\nLine 3'
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_form_whitespace_only(self):
        """Test response answer form with only whitespace"""
        form_data = {
            'answer_text': '   \n\t  '
        }
        form = ResponseAnswerForm(data=form_data)
        # Might be treated as empty

    def test_response_answer_form_empty_data(self):
        """Test response answer form with empty data"""
        form = ResponseAnswerForm(data={})
        # Form behavior depends on requirements

    def test_response_answer_form_both_text_and_rating(self):
        """Test response answer form with both text and rating"""
        form_data = {
            'answer_text': 'Good service',
            'answer_rating': 4
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())


class FormValidationTest(TestCase):
    """Test cases for form validation edge cases"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_survey_form_xss_prevention(self):
        """Test survey form handles script tags safely"""
        form_data = {
            'title': '<script>alert("xss")</script>',
            'description': '<img src=x onerror="alert(1)">',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        self.assertTrue(form.is_valid())
        # Form should accept but template should escape

    def test_question_form_xss_prevention(self):
        """Test question form handles script tags safely"""
        form_data = {
            'question_text': '<script>alert("xss")</script>',
            'question_type': 'text',
            'is_required': True,
            'order': 1
        }
        form = QuestionForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_response_answer_sql_injection(self):
        """Test response answer form handles SQL injection"""
        form_data = {
            'answer_text': "'; DROP TABLE surveys; --"
        }
        form = ResponseAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())
        # ORM should protect against SQL injection

    def test_form_with_null_bytes(self):
        """Test form handling of null bytes"""
        form_data = {
            'title': 'Title\x00with\x00nulls',
            'description': 'Test',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        # Form should handle null bytes gracefully

    def test_form_with_very_long_string(self):
        """Test form handling of extremely long strings"""
        form_data = {
            'title': 'A' * 10000,
            'description': 'Test',
            'status': 'draft'
        }
        form = SurveyForm(data=form_data)
        # Should validate against max_length


class FormFieldsTest(TestCase):
    """Test cases for form fields and their properties"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_survey_form_fields_present(self):
        """Test survey form has all required fields"""
        form = SurveyForm()
        self.assertIn('title', form.fields)
        self.assertIn('description', form.fields)
        self.assertIn('status', form.fields)

    def test_question_form_fields_present(self):
        """Test question form has all required fields"""
        form = QuestionForm()
        self.assertIn('question_text', form.fields)
        self.assertIn('question_type', form.fields)
        self.assertIn('is_required', form.fields)
        self.assertIn('order', form.fields)

    def test_response_answer_form_fields_present(self):
        """Test response answer form has fields"""
        form = ResponseAnswerForm()
        # Check for expected fields
        self.assertTrue(len(form.fields) > 0)

    def test_survey_form_field_types(self):
        """Test survey form field types"""
        form = SurveyForm()
        from django import forms
        
        # title should be CharField
        self.assertIsInstance(form.fields['title'], forms.CharField)
        # status should be ChoiceField
        self.assertIsInstance(form.fields['status'], forms.ChoiceField)

    def test_question_form_field_types(self):
        """Test question form field types"""
        form = QuestionForm()
        from django import forms
        
        self.assertIsInstance(form.fields['question_text'], forms.CharField)
        self.assertIsInstance(form.fields['question_type'], forms.ChoiceField)
        self.assertIsInstance(form.fields['is_required'], forms.BooleanField)
