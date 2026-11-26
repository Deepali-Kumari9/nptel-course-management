from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from accounts.decorators import admin_required, student_required
from accounts.models import Student
from courses.models import Course
from .models import Registration


@student_required
@require_POST
def enroll_view(request, course_id):
    student = request.user.student_profile
    course = get_object_or_404(Course, pk=course_id)
    if not course.is_enrollment_open:
        messages.error(request, 'Enrollment is not currently available for this course.')
        return redirect('courses:detail', pk=course.pk)
    existing = Registration.objects.filter(student=student, course=course).first()
    if existing:
        if existing.status != Registration.Status.CANCELLED:
            messages.warning(request, 'You are already registered for this course.')
            return redirect('registrations:my_registrations')
        existing.status = Registration.Status.CONFIRMED
        existing.registration_date = timezone.now()
        existing.save(update_fields=['status', 'registration_date', 'updated_at'])
        messages.success(request, 'Your previous registration has been reactivated.')
        return redirect('registrations:my_registrations')
    try:
        with transaction.atomic():
            registration = Registration.objects.create(student=student, course=course)
        messages.success(request, f'Enrollment successful! Your reference number is {registration.registration_reference}.')
    except IntegrityError:
        messages.error(request, 'You are already registered for this course.')
    return redirect('registrations:my_registrations')


@student_required
def my_registrations_view(request):
    registrations = Registration.objects.filter(student=request.user.student_profile).select_related('course')
    status = request.GET.get('status', '')
    if status in dict(Registration.Status.choices):
        registrations = registrations.filter(status=status)
    return render(request, 'registrations/my_registrations.html', {
        'registrations': registrations, 'statuses': Registration.Status.choices, 'selected_status': status,
    })


@student_required
@require_POST
def cancel_registration_view(request, pk):
    registration = get_object_or_404(Registration, pk=pk, student=request.user.student_profile)
    if registration.can_cancel:
        registration.status = Registration.Status.CANCELLED
        registration.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Your course registration has been cancelled.')
    else:
        messages.error(request, 'This registration can no longer be cancelled.')
    return redirect('registrations:my_registrations')


@admin_required
def admin_registrations_view(request):
    registrations = Registration.objects.select_related('student', 'student__user', 'course')
    q = request.GET.get('q', '').strip()
    course_id = request.GET.get('course', '')
    status = request.GET.get('status', '')
    if q:
        registrations = registrations.filter(
            Q(student__registration_number__icontains=q) |
            Q(student__user__first_name__icontains=q) |
            Q(student__user__last_name__icontains=q) |
            Q(registration_reference__icontains=q) |
            Q(course__title__icontains=q)
        )
    if course_id:
        registrations = registrations.filter(course_id=course_id)
    if status in dict(Registration.Status.choices):
        registrations = registrations.filter(status=status)
    page = Paginator(registrations, 20).get_page(request.GET.get('page'))
    return render(request, 'registrations/admin_list.html', {
        'registrations': page, 'page_obj': page, 'query': q,
        'courses': Course.objects.order_by('title'), 'selected_course': course_id,
        'statuses': Registration.Status.choices, 'selected_status': status,
    })


@admin_required
@require_POST
def admin_update_registration_status(request, pk):
    registration = get_object_or_404(Registration, pk=pk)
    status = request.POST.get('status')
    if status in dict(Registration.Status.choices):
        registration.status = status
        registration.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Registration status updated.')
    else:
        messages.error(request, 'Invalid registration status.')
    return redirect('registrations:admin_list')


@admin_required
def admin_students_view(request):
    students = Student.objects.select_related('user').prefetch_related('registrations')
    q = request.GET.get('q', '').strip()
    department = request.GET.get('department', '')
    if q:
        students = students.filter(
            Q(registration_number__icontains=q) | Q(user__first_name__icontains=q) |
            Q(user__last_name__icontains=q) | Q(user__email__icontains=q)
        )
    if department:
        students = students.filter(department=department)
    page = Paginator(students, 20).get_page(request.GET.get('page'))
    return render(request, 'registrations/students.html', {
        'students': page, 'page_obj': page, 'query': q, 'department': department,
        'departments': Student.Department.choices,
    })
