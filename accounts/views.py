from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import LoginForm, ProfileForm, RegisterForm, UserForm


def register(request):
    if request.user.is_authenticated:
        return redirect('courses:home')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        if user.profile.is_tutor:
            messages.info(request, 'Account created. An admin must approve you before students can see you.')
        else:
            messages.success(request, 'Welcome to EduLink!')
        return redirect('courses:home')
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    next_url = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'You are now logged in.')
        # Only follow "next" if it points to this site (no open redirect).
        if url_has_allowed_host_and_scheme(next_url, {request.get_host()}, request.is_secure()):
            return redirect(next_url)
        return redirect('courses:home')
    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('courses:home')


@login_required
def profile(request):
    user_profile = getattr(request.user, 'profile', None)
    if user_profile is None:  # the admin has no student/tutor profile
        return redirect('admin:index')

    user_form = UserForm(request.POST or None, instance=request.user)
    profile_form = ProfileForm(request.POST or None, instance=user_profile)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        messages.success(request, 'Profile updated.')
        return redirect('accounts:profile')

    context = {'user_form': user_form, 'profile_form': profile_form}
    return render(request, 'accounts/profile.html', context)
