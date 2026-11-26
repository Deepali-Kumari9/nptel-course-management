from django.contrib import admin
from .models import Registration


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('registration_reference', 'student', 'course', 'registration_date', 'status')
    list_filter = ('status', 'course')
    search_fields = ('registration_reference', 'student__registration_number', 'student__user__first_name', 'course__title', 'course__course_code')
    readonly_fields = ('registration_reference', 'registration_date')
