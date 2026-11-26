from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .decorators import student_required
from .forms import (
    AdminLoginForm,
    StudentLoginForm,
    StudentPasswordChangeForm,
    StudentProfileUpdateForm,
    StudentRegistrationForm,
)


def _get_safe_next_url(request, default_url_name):
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None


def student_register_view(request):
    """Handle student account creation and persist User + Student in MySQL."""
    if request.user.is_authenticated:
        return redirect('dashboard:redirect_dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(
                request,
                f'Account registered successfully for {student.full_name} '
                f'({student.registration_number}). You can now log in.',
            )
            return redirect('accounts:login')
        messages.error(request, 'Please correct the highlighted errors below.')
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def student_login_view(request):
    """Authenticate student credentials and redirect to Student Dashboard."""
    if request.user.is_authenticated:
        return redirect('dashboard:redirect_dashboard')

    if request.method == 'POST':
        form = StudentLoginForm(request=request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(
                request,
                f'Welcome back, {user.student_profile.full_name}!',
            )
            safe_next = _get_safe_next_url(request, 'dashboard:student_dashboard')
            return redirect(safe_next or 'dashboard:student_dashboard')
        messages.error(request, 'Login failed. Please check your credentials.')
    else:
        form = StudentLoginForm(request=request)

    return render(
        request,
        'accounts/login.html',
        {'form': form, 'next': request.GET.get('next', '')},
    )


def admin_login_view(request):
    """Separate authentication interface strictly for staff/superuser administrators."""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('dashboard:admin_dashboard')
        return redirect('dashboard:student_dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request=request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Administrator session started for {user.username}.')
            safe_next = _get_safe_next_url(request, 'dashboard:admin_dashboard')
            return redirect(safe_next or 'dashboard:admin_dashboard')
        messages.error(request, 'Administrator authentication failed.')
    else:
        form = AdminLoginForm(request=request)

    return render(
        request,
        'accounts/admin_login.html',
        {'form': form, 'next': request.GET.get('next', '')},
    )


@require_POST
def logout_view(request):
    """Securely end the active user session."""
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, 'You have been logged out securely.')
    return redirect('home')


@student_required
def student_profile_view(request):
    """Display and update the authenticated student's profile details."""
    student = request.user.student_profile
    if request.method == 'POST':
        form = StudentProfileUpdateForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile details have been updated.')
            return redirect('accounts:profile')
        messages.error(request, 'Could not update profile. Please review the form errors.')
    else:
        form = StudentProfileUpdateForm(instance=student)

    return render(
        request,
        'accounts/profile.html',
        {'form': form, 'student': student},
    )


@student_required
def student_password_change_view(request):
    """Allow authenticated students to securely change their password."""
    if request.method == 'POST':
        form = StudentPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been updated securely.')
            return redirect('accounts:profile')
        messages.error(request, 'Password update failed. Please check the errors below.')
    else:
        form = StudentPasswordChangeForm(user=request.user)

    return render(
        request,
        'accounts/change_password.html',
        {'form': form, 'student': request.user.student_profile},
    )
