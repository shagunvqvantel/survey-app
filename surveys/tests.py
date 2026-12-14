from unittest.mock import patch

from django.contrib import messages
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth.models import User
from django.contrib.messages.storage.base import Message
from django.template.loader import render_to_string
from django.test import RequestFactory, TestCase
from django.urls import reverse

from ai_engine.survey_summary import SummaryError, generate_survey_summary, survey_snapshot
from .models import Question, QuestionOption, Response, ResponseAnswer, Survey, SurveySummary


class SurveySummaryTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='owner', password='password')
        self.admin.userprofile.role = 'admin'
        self.admin.userprofile.save()
        self.user = User.objects.create_user(username='participant', password='password')
        self.survey = Survey.objects.create(
            title='Survey', description='Description', created_by=self.admin, status='active'
        )
        self.text = Question.objects.create(survey=self.survey, question_text='Comments?', question_type='text')
        self.rating = Question.objects.create(survey=self.survey, question_text='Rating?', question_type='rating')
        self.choice = Question.objects.create(survey=self.survey, question_text='Choice?', question_type='multiple_choice')
        self.option = QuestionOption.objects.create(question=self.choice, option_text='Yes')
        self.response = Response.objects.create(survey=self.survey, user=self.user, is_complete=True)
        ResponseAnswer.objects.create(response=self.response, question=self.text, answer_text='Useful')
        ResponseAnswer.objects.create(response=self.response, question=self.rating, answer_rating=4)
        ResponseAnswer.objects.create(response=self.response, question=self.choice, answer_option=self.option)
        self.url = reverse('generate_survey_summary', args=[self.survey.id])

    def test_snapshot_uses_all_completed_answers_and_excludes_incomplete(self):
        other = User.objects.create_user(username='incomplete')
        response = Response.objects.create(survey=self.survey, user=other)
        ResponseAnswer.objects.create(response=response, question=self.text, answer_text='Not submitted')
        snapshot, _ = survey_snapshot(self.survey)
        self.assertEqual(snapshot['completed_responses'], 1)
        self.assertEqual([item['answer'] for item in snapshot['answers']], ['Useful', 4, 'Yes'])
        self.assertNotIn('participant', str(snapshot))

    def test_snapshot_includes_multiple_completed_participants(self):
        other = User.objects.create_user(username='second')
        response = Response.objects.create(survey=self.survey, user=other, is_complete=True)
        ResponseAnswer.objects.create(response=response, question=self.text, answer_text='Needs improvement')
        snapshot, _ = survey_snapshot(self.survey)
        self.assertEqual(snapshot['completed_responses'], 2)
        self.assertIn('Useful', [item['answer'] for item in snapshot['answers']])
        self.assertIn('Needs improvement', [item['answer'] for item in snapshot['answers']])

    @patch('surveys.views.generate_survey_summary', return_value='A summary.')
    def test_owner_generates_and_summary_becomes_stale_after_change(self, generate):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        result = self.client.post(self.url)
        self.assertEqual(result.status_code, 302)
        generate.assert_called_once()
        self.assertEqual(SurveySummary.objects.get(survey=self.survey).completed_responses, 1)
        result_url = reverse('survey_results', args=[self.survey.id]) + '?tab=sentiment'
        self.assertContains(self.client.get(result_url), 'A summary.')
        answer = self.response.answers.get(question=self.text)
        answer.answer_text = 'Changed'
        answer.save()
        self.assertContains(self.client.get(result_url), 'Responses have changed')

    @patch('surveys.views.generate_survey_summary', side_effect=SummaryError('Model unavailable'))
    def test_failure_is_visible_and_does_not_replace_saved_summary(self, generate):
        _, fingerprint = survey_snapshot(self.survey)
        SurveySummary.objects.create(survey=self.survey, text='Previous summary', snapshot_hash=fingerprint, completed_responses=1)
        self.client.force_login(self.admin)
        result = self.client.post(self.url, follow=True)
        self.assertContains(result, 'Model unavailable')
        self.assertContains(result, 'Previous summary')

    @patch('surveys.views.generate_survey_summary')
    def test_other_user_cannot_generate_summary(self, generate):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(self.url).status_code, 404)
        generate.assert_not_called()

    @patch('ai_engine.survey_summary._generate')
    def test_large_input_is_chunked_and_final_output_has_five_sentences(self, generate):
        generate.side_effect = [
            {'summary': 'First group of answers.'},
            {'summary': 'Second group of answers.'},
            {'sentences': ['One.', 'Two.', 'Three.', 'Four.', 'Five.']},
        ]
        result = generate_survey_summary({'completed_responses': 1, 'answers': [{
            'question_id': 1, 'question': 'Comments?', 'type': 'text', 'answer': 'x' * 7000,
        }]})
        self.assertEqual(result, 'One. Two. Three. Four. Five.')
        self.assertEqual(generate.call_count, 3)

    @patch('ai_engine.survey_summary._generate', return_value={'sentences': ['Too short.']})
    def test_invalid_model_output_is_rejected(self, generate):
        with self.assertRaises(SummaryError):
            generate_survey_summary({'completed_responses': 1, 'answers': [{
                'question_id': 1, 'question': 'Comments?', 'type': 'text', 'answer': 'answer',
            }]})

    def test_empty_answers_are_rejected(self):
        with self.assertRaises(SummaryError):
            generate_survey_summary({'completed_responses': 0, 'answers': []})


class SiteNavigationTests(TestCase):
    def test_guest_home_has_navigation_and_auth_links(self):
        response = self.client.get(reverse('landing'))
        self.assertContains(response, 'Survey Platform')
        self.assertContains(response, reverse('login'))
        self.assertContains(response, reverse('signup'))
        self.assertContains(response, 'id="how-it-works"')

    def test_admin_has_desktop_and_mobile_navigation(self):
        admin = User.objects.create_user(username='navigation-admin', password='password')
        admin.userprofile.role = 'admin'
        admin.userprofile.save()
        self.client.force_login(admin)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ADMIN MODE')
        self.assertContains(response, 'aria-label="Toggle navigation"')
        self.assertContains(response, f'href="{reverse("create_survey")}"')
        self.assertContains(response, f'href="{reverse("analytics_dashboard")}"')
        self.assertContains(response, f'href="{reverse("logout")}"')

    def test_user_has_survey_navigation(self):
        user = User.objects.create_user(username='navigation-user', password='password')
        self.client.force_login(user)
        response = self.client.get(reverse('user_surveys'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'USER MODE')
        self.assertContains(response, f'href="{reverse("user_surveys")}"')
        self.assertContains(response, f'href="{reverse("profile")}"')

    def test_logout_notification_is_inside_home_hero(self):
        user = User.objects.create_user(username='logout-user', password='password')
        self.client.force_login(user)
        response = self.client.get(reverse('logout'), follow=True)
        html = response.content.decode()
        self.assertIn('home-hero has-notifications', html)
        self.assertLess(html.index('home-hero has-notifications'), html.index('You have been logged out successfully.'))
        self.assertLess(html.index('You have been logged out successfully.'), html.index('<div class="home-hero-inner">'))
        self.assertContains(response, 'aria-label="Dismiss notification"')

    def test_home_displays_multiple_notification_levels(self):
        request = RequestFactory().get('/')
        request.user = AnonymousUser()
        notifications = [
            Message(messages.SUCCESS, 'Success message'),
            Message(messages.ERROR, 'Error message'),
            Message(messages.WARNING, 'Warning message'),
            Message(messages.INFO, 'Info message'),
        ]
        html = render_to_string('user/landing.html', {'messages': notifications}, request=request)
        self.assertEqual(html.count('aria-label="Dismiss notification"'), 4)
        for label in ('Success', 'Error', 'Warning', 'Info'):
            self.assertIn(f'{label} message', html)
