from django.contrib import admin
from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'title', 'instructor', 'category', 'duration', 'start_date', 'enrollment_deadline', 'status')
    list_filter = ('status', 'category', 'duration')
    search_fields = ('course_code', 'title', 'instructor')
    ordering = ('start_date', 'title')
