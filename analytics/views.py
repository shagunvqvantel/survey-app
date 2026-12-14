from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from surveys.models import Survey
from accounts.models import UserProfile
from .utils import get_platform_analytics
import logging

logger = logging.getLogger(__name__)


@login_required(login_url='login')
def analytics_dashboard_view(request):
    """Analytics dashboard for admins"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, role='user')
    if profile.role != 'admin':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    analytics = get_platform_analytics(request.user)

    context = {
        'analytics': analytics,
    }
    return render(request, 'admin/analytics.html', context)
