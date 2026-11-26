from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse


def student_required(view_func):
    """Restrict access to authenticated users who have a Student profile."""

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            login_url = reverse('accounts:login')
            return redirect(f'{login_url}?next={request.get_full_path()}')

        if not hasattr(request.user, 'student_profile'):
            if request.user.is_staff or request.user.is_superuser:
                messages.info(
                    request,
                    'You are signed in as an Administrator. Redirected to the Admin Dashboard.',
                )
                return redirect('dashboard:admin_dashboard')
            return render(
                request,
                '403.html',
                {'reason': 'A registered student profile is required to access this page.'},
                status=403,
            )

        return view_func(request, *args, **kwargs)

    return _wrapped_view


def admin_required(view_func):
    """Restrict access strictly to authenticated staff or superuser administrators."""

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            admin_login_url = reverse('accounts:admin_login')
            return redirect(f'{admin_login_url}?next={request.get_full_path()}')

        if not (request.user.is_staff or request.user.is_superuser):
            return render(
                request,
                '403.html',
                {
                    'reason': (
                        'Administrator privileges are required to access this page. '
                        'Student accounts cannot access management features.'
                    )
                },
                status=403,
            )

        return view_func(request, *args, **kwargs)

    return _wrapped_view
