from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import SignUpForm, LoginForm
from .models import UserProfile
from .signals import ensure_admin_role_if_eligible
import logging

logger = logging.getLogger(__name__)


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please log in.')
            logger.info(f"New user registered: {user.email}")
            return redirect('/accounts/login/')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = SignUpForm()

    return render(request, 'user/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            try:
                user = User.objects.get(email=email)
                user = authenticate(request, username=user.username, password=password)

                if user is not None:
                    login(request, user)
                    logger.info(f"User logged in: {email}")
                    return redirect('/dashboard/')
                else:
                    messages.error(request, 'Invalid email or password.')
            except User.DoesNotExist:
                messages.error(request, 'Invalid email or password.')
    else:
        form = LoginForm()

    return render(request, 'user/login.html', {'form': form})


def logout_view(request):
    logger.info(f"User logged out: {request.user.email}")
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('/')


@login_required(login_url='login')
def profile_view(request):
    profile = ensure_admin_role_if_eligible(request.user)
    if profile is None:
        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user, role='user')

    return render(request, 'user/profile.html', {'profile': profile})
