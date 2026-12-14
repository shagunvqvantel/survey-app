#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'survey_platform.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import UserProfile

# Create admin user if doesn't exist
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    UserProfile.objects.get_or_create(user=admin, defaults={'role': 'admin'})
    print("Admin user created: admin@example.com / admin123")

# Create test user if doesn't exist
if not User.objects.filter(username='testuser').exists():
    user = User.objects.create_user('testuser', 'testuser@example.com', 'testuser123')
    UserProfile.objects.get_or_create(user=user, defaults={'role': 'user'})
    print("Test user created: testuser@example.com / testuser123")

print("Setup users complete!")
