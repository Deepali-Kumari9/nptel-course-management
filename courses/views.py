from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from accounts.decorators import admin_required
from .forms import CourseForm
from .models import Course


def course_list_view(request):
    courses = Course.objects.all()
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    duration = request.GET.get('duration', '')
    status = request.GET.get('status', '')
    if query:
        courses = courses.filter(Q(title__icontains=query) | Q(instructor__icontains=query) | Q(course_code__icontains=query))
    if category:
        courses = courses.filter(category=category)
    if duration:
        courses = courses.filter(duration=duration)
    if status:
        courses = courses.filter(status=status)
    page = Paginator(courses, 9).get_page(request.GET.get('page'))
    return render(request, 'courses/catalog.html', {
        'page_obj': page, 'courses': page.object_list, 'query': query,
        'selected_category': category, 'selected_duration': duration, 'selected_status': status,
        'categories': Course.Category.choices, 'durations': Course.Duration.choices,
        'statuses': Course.Status.choices,
    })


def course_detail_view(request, pk):
    course = get_object_or_404(Course, pk=pk)
    already_registered = False
    if request.user.is_authenticated and hasattr(request.user, 'student_profile'):
        already_registered = course.registrations.filter(student=request.user.student_profile).exclude(status='CANCELLED').exists()
    return render(request, 'courses/detail.html', {'course': course, 'already_registered': already_registered})


@admin_required
def manage_courses_view(request):
    courses = Course.objects.all()
    q = request.GET.get('q', '').strip()
    if q:
        courses = courses.filter(Q(title__icontains=q) | Q(course_code__icontains=q) | Q(instructor__icontains=q))
    return render(request, 'courses/manage.html', {'courses': courses, 'query': q})


@admin_required
def course_create_view(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save()
            messages.success(request, f'{course.course_code} was added successfully.')
            return redirect('courses:manage')
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'heading': 'Add New Course'})


@admin_required
def course_update_view(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course details updated successfully.')
            return redirect('courses:manage')
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'heading': 'Edit Course', 'course': course})


@admin_required
@require_POST
def course_delete_view(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if course.registrations.exists():
        messages.error(request, 'This course has registrations and cannot be deleted. Change its status to Closed instead.')
    else:
        code = course.course_code
        course.delete()
        messages.success(request, f'{code} was deleted.')
    return redirect('courses:manage')
