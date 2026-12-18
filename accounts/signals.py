import os
from decouple import config
from django.db.models.signals import post_save
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile


def _get_admin_emails():
    raw = (
        os.environ.get('ADMIN_EMAILS')
        or os.environ.get('ADMIN_EMAIL')
        or config('ADMIN_EMAILS', default='')
        or config('ADMIN_EMAIL', default='')
    )
    return {email.strip().strip('"\'').lower() for email in raw.split(',') if email.strip().strip('"\'')}


def _is_admin_email(user):
    return bool(user.email and user.email.strip().lower() in _get_admin_emails())


def ensure_admin_role_if_eligible(user):
    if _is_admin_email(user):
        profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'role': 'admin'})
        if profile.role != 'admin':
            profile.role = 'admin'
            profile.save(update_fields=['role'])
        if not (user.is_staff and user.is_superuser):
            User.objects.filter(pk=user.pk).update(is_staff=True, is_superuser=True)
        return profile
    return None


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        is_admin = _is_admin_email(instance) or instance.is_superuser
        role = 'admin' if is_admin else 'user'
        UserProfile.objects.get_or_create(user=instance, defaults={'role': role})
        if _is_admin_email(instance) and not (instance.is_staff and instance.is_superuser):
            User.objects.filter(pk=instance.pk).update(is_staff=True, is_superuser=True)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()


@receiver(user_logged_in)
def sync_admin_role_on_login(sender, request, user, **kwargs):
    ensure_admin_role_if_eligible(user)
