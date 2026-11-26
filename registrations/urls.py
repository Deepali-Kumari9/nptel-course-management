from django.urls import path
from . import views

app_name = 'registrations'
urlpatterns = [
    path('my/', views.my_registrations_view, name='my_registrations'),
    path('enroll/<int:course_id>/', views.enroll_view, name='enroll'),
    path('my/<int:pk>/cancel/', views.cancel_registration_view, name='cancel'),
    path('manage/all/', views.admin_registrations_view, name='admin_list'),
    path('manage/<int:pk>/status/', views.admin_update_registration_status, name='update_status'),
    path('manage/students/', views.admin_students_view, name='students'),
]
