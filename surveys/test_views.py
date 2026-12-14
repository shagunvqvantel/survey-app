"""
Unit tests for Survey views
Tests view logic, permissions, and responses
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from surveys.models import Survey, Question, QuestionOption, Response, ResponseAnswer
from accounts.models import UserProfile


class LandingViewTest(TestCase):
    """Test cases for landing page view"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.landing_url = reverse('landing')

    def test_landing_view_unauthenticated(self):
        """Test landing page accessible to unauthenticated users"""
        response = self.client.get(self.landing_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'user/landing.html')

    def test_landing_view_redirects_authenticated(self):
        """Test authenticated users redirected to dashboard"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        # UserProfile is created automatically by signal
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(self.landing_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/dashboard/', response.url)


class DashboardViewTest(TestCase):
    """Test cases for dashboard view"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        # UserProfile is created automatically by signal
        self.dashboard_url = reverse('dashboard')

    def test_dashboard_requires_login(self):
        """Test dashboard redirects unauthenticated users"""
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_dashboard_redirects_regular_user(self):
        """Test regular user redirected to surveys"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/surveys/user/surveys/', response.url)

    def test_dashboard_redirects_admin(self):
        """Test admin user redirected to admin dashboard"""
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=admin_user).update(role='admin')
        
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/surveys/admin/dashboard/', response.url)

    def test_dashboard_creates_userprofile_if_missing(self):
        """Test dashboard creates UserProfile if it doesn't exist"""
        new_user = User.objects.create_user(
            username='newuser',
            email='new@example.com',
            password='newpass123'
        )
        # Don't create UserProfile
        self.client.login(username='newuser', password='newpass123')
        response = self.client.get(self.dashboard_url)
        # Should create profile and redirect
        self.assertEqual(response.status_code, 302)
        self.assertTrue(UserProfile.objects.filter(user=new_user).exists())


class AdminDashboardViewTest(TestCase):
    """Test cases for admin dashboard view"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=self.admin_user).update(role='admin')
        
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
        )
        # UserProfile already created by signal with default 'user' role
        self.url = reverse('admin_dashboard')

    def test_admin_dashboard_requires_admin_role(self):
        """Test admin dashboard only accessible to admins"""
        self.client.login(username='user', password='userpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/dashboard/', response.url)

    def test_admin_dashboard_accessible_to_admin(self):
        """Test admin can access admin dashboard"""
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin/dashboard.html')

    def test_admin_dashboard_context_data(self):
        """Test admin dashboard provides correct context"""
        # Create surveys
        Survey.objects.create(
            title='Survey 1',
            description='Test',
            status='active',
            created_by=self.admin_user
        )
        Survey.objects.create(
            title='Survey 2',
            description='Test',
            status='draft',
            created_by=self.admin_user
        )
        
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        
        self.assertEqual(response.context['total_surveys'], 2)
        self.assertEqual(response.context['active_surveys'], 1)
        self.assertIn('surveys', response.context)
        self.assertLessEqual(len(response.context['surveys']), 5)

    def test_admin_dashboard_shows_top_5_surveys(self):
        """Test admin dashboard shows top 5 surveys only"""
        # Create 10 surveys
        for i in range(10):
            Survey.objects.create(
                title=f'Survey {i}',
                description='Test',
                created_by=self.admin_user
            )
        
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        
        self.assertEqual(len(response.context['surveys']), 5)

    def test_admin_dashboard_total_responses_count(self):
        """Test admin dashboard counts total responses"""
        survey = Survey.objects.create(
            title='Survey 1',
            description='Test',
            created_by=self.admin_user
        )
        Response.objects.create(
            survey=survey,
            user=self.regular_user,
            is_complete=True
        )
        
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        
        self.assertEqual(response.context['total_responses'], 1)


class AllSurveysViewTest(TestCase):
    """Test cases for all surveys view"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=self.admin_user).update(role='admin')
        
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
        )
        # UserProfile already created by signal
        self.url = reverse('all_surveys')

    def test_all_surveys_requires_admin(self):
        """Test all surveys view requires admin role"""
        self.client.login(username='user', password='userpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

    def test_all_surveys_accessible_to_admin(self):
        """Test admin can access all surveys"""
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin/all_surveys.html')

    def test_all_surveys_shows_all_surveys(self):
        """Test all surveys shows all surveys not just top 5"""
        # Create 10 surveys
        for i in range(10):
            Survey.objects.create(
                title=f'Survey {i}',
                description='Test',
                created_by=self.admin_user
            )
        
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        
        self.assertEqual(len(response.context['surveys']), 10)

    def test_all_surveys_context_data(self):
        """Test all surveys provides correct context"""
        for i in range(3):
            Survey.objects.create(
                title=f'Survey {i}',
                description='Test',
                status='active' if i < 2 else 'draft',
                created_by=self.admin_user
            )
        
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(self.url)
        
        self.assertEqual(response.context['total_surveys'], 3)
        self.assertEqual(response.context['active_surveys'], 2)
        self.assertIn('total_responses', response.context)


class SurveyPermissionTest(TestCase):
    """Test cases for survey access permissions"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.admin1 = User.objects.create_user(
            username='admin1',
            email='admin1@example.com',
            password='pass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=self.admin1).update(role='admin')
        
        self.admin2 = User.objects.create_user(
            username='admin2',
            email='admin2@example.com',
            password='pass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=self.admin2).update(role='admin')
        
        self.survey = Survey.objects.create(
            title='Admin1 Survey',
            description='Test',
            created_by=self.admin1
        )

    def test_admin_sees_only_own_surveys(self):
        """Test admin sees only their own surveys"""
        self.client.login(username='admin1', password='pass123')
        response = self.client.get(reverse('all_surveys'))
        
        self.assertIn(self.survey, response.context['surveys'])
        
        # Create survey for admin2
        Survey.objects.create(
            title='Admin2 Survey',
            description='Test',
            created_by=self.admin2
        )
        
        # Admin1 should not see Admin2's survey
        response = self.client.get(reverse('all_surveys'))
        self.assertEqual(len(response.context['surveys']), 1)


class UserSurveysViewTest(TestCase):
    """Test cases for user surveys view"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
        )
        # UserProfile already created by signal
        
        self.admin = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=self.admin).update(role='admin')

    def test_user_surveys_requires_login(self):
        """Test user surveys requires login"""
        response = self.client.get(reverse('user_surveys'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_user_surveys_shows_active_surveys(self):
        """Test user surveys shows only active surveys"""
        # Create active survey
        active = Survey.objects.create(
            title='Active Survey',
            description='Test',
            status='active',
            created_by=self.admin
        )
        # Create inactive survey
        inactive = Survey.objects.create(
            title='Inactive Survey',
            description='Test',
            status='draft',
            created_by=self.admin
        )
        
        self.client.login(username='user', password='userpass123')
        response = self.client.get(reverse('user_surveys'))
        
        self.assertIn(active, response.context['surveys'])
        self.assertNotIn(inactive, response.context['surveys'])


class ResponseViewTest(TestCase):
    """Test cases for response handling views"""

    def setUp(self):
        """Set up test fixtures"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
        )
        # UserProfile already created by signal
        
        self.admin = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        # Modify the auto-created role to admin
        UserProfile.objects.filter(user=self.admin).update(role='admin')
        
        self.survey = Survey.objects.create(
            title='Test Survey',
            description='Test',
            status='active',
            created_by=self.admin
        )

    def test_response_marked_complete(self):
        """Test response is marked complete when submitted"""
        response = Response.objects.create(
            survey=self.survey,
            user=self.user,
            is_complete=False
        )
        
        self.assertFalse(response.is_complete)
        
        response.is_complete = True
        response.save()
        
        self.assertTrue(Response.objects.get(id=response.id).is_complete)

    def test_response_records_submission_date(self):
        """Test response records submission date"""
        response = Response.objects.create(
            survey=self.survey,
            user=self.user
        )
        
        self.assertIsNotNone(response.submission_date)

    def test_multiple_users_can_respond_to_survey(self):
        """Test multiple users can respond to same survey"""
        user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='pass123'
        )
        
        response1 = Response.objects.create(
            survey=self.survey,
            user=self.user
        )
        response2 = Response.objects.create(
            survey=self.survey,
            user=user2
        )
        
        self.assertEqual(self.survey.total_responses, 2)

    def test_user_can_only_respond_once_per_survey(self):
        """Test user can only submit one response per survey"""
        Response.objects.create(
            survey=self.survey,
            user=self.user
        )
        
        # Trying to create another response for same user/survey should fail
        with self.assertRaises(Exception):
            Response.objects.create(
                survey=self.survey,
                user=self.user
            )
