from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import SignUpForm


class AuthenticationPageTests(TestCase):
    def test_auth_pages_have_labels_and_placeholders(self):
        signup = self.client.get(reverse('signup'))
        self.assertContains(signup, 'class="auth-page"')
        self.assertContains(signup, 'placeholder="Full name"')
        self.assertNotContains(signup, 'name="first_name"')
        self.assertNotContains(signup, 'name="last_name"')
        self.assertContains(signup, 'placeholder="Create a password"')
        self.assertContains(signup, 'placeholder="Confirm your password"')
        login = self.client.get(reverse('login'))
        self.assertContains(login, 'class="auth-page"')
        self.assertContains(login, 'placeholder="Email address"')
        self.assertContains(login, 'placeholder="Password"')

    def test_signup_and_login_still_work(self):
        response = self.client.post(reverse('signup'), {
            'full_name': 'Sample Person',
            'email': 'sample@example.com',
            'password1': 'Strong-test-pass-748',
            'password2': 'Strong-test-pass-748',
        })
        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(email='sample@example.com')
        self.assertEqual((user.first_name, user.last_name), ('Sample', 'Person'))
        response = self.client.post(reverse('login'), {
            'email': 'sample@example.com',
            'password': 'Strong-test-pass-748',
        })
        self.assertRedirects(response, '/dashboard/', fetch_redirect_response=False)

    def test_validation_errors_remain_visible(self):
        response = self.client.post(reverse('signup'), {
            'full_name': 'Sample',
            'email': 'sample@example.com',
            'password1': 'Strong-test-pass-748',
            'password2': 'different-password-294',
        })
        self.assertContains(response, 'The two password fields')
        response = self.client.post(reverse('login'), {
            'email': 'missing@example.com',
            'password': 'wrong-password',
        })
        self.assertContains(response, 'Invalid email or password.')

    def test_single_and_multiple_part_names(self):
        for full_name, first, last in (
            ('Sample', 'Sample', ''),
            ('  Sample   van Person  ', 'Sample', 'van Person'),
        ):
            with self.subTest(full_name=full_name):
                form = SignUpForm({
                    'full_name': full_name,
                    'email': 'sample@example.com',
                    'password1': 'Strong-test-pass-748',
                    'password2': 'Strong-test-pass-748',
                })
                self.assertTrue(form.is_valid(), form.errors)
                user = form.save(commit=False)
                self.assertEqual((user.first_name, user.last_name), (first, last))

    def test_name_lengths_and_password_similarity_are_validated(self):
        base = {
            'email': 'sample@example.com',
            'password1': 'Strong-test-pass-748',
            'password2': 'Strong-test-pass-748',
        }
        for full_name in ('A' * 31, 'Sample ' + 'B' * 151):
            with self.subTest(full_name=full_name):
                form = SignUpForm({**base, 'full_name': full_name})
                self.assertFalse(form.is_valid())
                self.assertIn('full_name', form.errors)

        form = SignUpForm({
            'full_name': 'Alexandria Example',
            'email': 'sample@example.com',
            'password1': 'Alexandria1234!',
            'password2': 'Alexandria1234!',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)
