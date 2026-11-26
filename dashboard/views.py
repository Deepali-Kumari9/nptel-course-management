from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.decorators import admin_required, student_required
from accounts.models import Student
from courses.models import Course
from registrations.models import Registration


def home_view(request):
    """Render public homepage with live MySQL catalog and portal statistics."""
    today = timezone.localdate()
    available_courses = Course.objects.filter(
        status__in=[Course.Status.OPEN, Course.Status.UPCOMING]
    )
    featured_courses = Course.objects.filter(
        status__in=[Course.Status.OPEN, Course.Status.UPCOMING, Course.Status.ONGOING]
    ).order_by('start_date')[:6]

    context = {
        'total_courses': Course.objects.count(),
        'open_courses_count': Course.objects.filter(
            status=Course.Status.OPEN,
            enrollment_deadline__gte=today,
        ).count(),
        'total_students': Student.objects.count(),
        'total_enrollments': Registration.objects.exclude(
            status=Registration.Status.CANCELLED
        ).count(),
        'featured_courses': featured_courses,
        'available_count': available_courses.count(),
    }
    return render(request, 'home.html', context)


@login_required
def redirect_dashboard_view(request):
    """Route authenticated users to their role-appropriate dashboard."""
    if request.user.is_staff or request.user.is_superuser:
        return redirect('dashboard:admin_dashboard')
    if hasattr(request.user, 'student_profile'):
        return redirect('dashboard:student_dashboard')
    return render(
        request,
        '403.html',
        {'reason': 'Your account does not have an assigned Student or Administrator role.'},
        status=403,
    )


@student_required
def student_dashboard_view(request):
    """Student Dashboard showing real-time enrollment and course metrics."""
    student = request.user.student_profile
    today = timezone.localdate()

    available_courses_count = Course.objects.filter(
        status=Course.Status.OPEN,
        enrollment_deadline__gte=today,
    ).count()

    student_registrations = Registration.objects.filter(
        student=student
    ).select_related('course')

    enrolled_count = student_registrations.exclude(
        status=Registration.Status.CANCELLED
    ).count()

    upcoming_courses = Course.objects.filter(
        Q(status=Course.Status.UPCOMING) | Q(status=Course.Status.OPEN, start_date__gt=today)
    ).order_by('start_date')[:5]

    recent_registrations = student_registrations[:5]

    context = {
        'student': student,
        'available_courses_count': available_courses_count,
        'enrolled_count': enrolled_count,
        'upcoming_courses_count': upcoming_courses.count(),
        'upcoming_courses': upcoming_courses,
        'recent_registrations': recent_registrations,
    }
    return render(request, 'dashboard/student_dashboard.html', context)


@admin_required
def admin_dashboard_view(request):
    """Administrator Dashboard with live MySQL statistics and recent activity."""
    today = timezone.localdate()

    total_students = Student.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = Registration.objects.exclude(
        status=Registration.Status.CANCELLED
    ).count()
    active_courses_count = Course.objects.filter(
        status__in=[Course.Status.OPEN, Course.Status.ONGOING]
    ).count()
    upcoming_courses_count = Course.objects.filter(
        Q(status=Course.Status.UPCOMING) | Q(start_date__gt=today)
    ).count()

    recent_registrations = Registration.objects.select_related(
        'student', 'student__user', 'course'
    )[:8]

    category_stats = (
        Course.objects.values('category')
        .annotate(
            course_count=Count('id', distinct=True),
            enrollment_count=Count(
                'registrations',
                filter=~Q(registrations__status=Registration.Status.CANCELLED),
            ),
        )
        .order_by('-enrollment_count', 'category')
    )

    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'active_courses_count': active_courses_count,
        'upcoming_courses_count': upcoming_courses_count,
        'recent_registrations': recent_registrations,
        'category_stats': list(category_stats),
    }
    return render(request, 'dashboard/admin_dashboard.html', context)
