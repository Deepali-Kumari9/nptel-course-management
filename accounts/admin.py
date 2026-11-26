from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'full_name', 'department', 'academic_year', 'phone', 'created_at')
    list_filter = ('department', 'academic_year')
    search_fields = ('registration_number', 'user__first_name', 'user__last_name', 'user__email')
    raw_id_fields = ('user',)
