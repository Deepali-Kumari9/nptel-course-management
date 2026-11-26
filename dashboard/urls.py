from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.redirect_dashboard_view, name='redirect_dashboard'),
    path('student/', views.student_dashboard_view, name='student_dashboard'),
    path('admin-panel/', views.admin_dashboard_view, name='admin_dashboard'),
]
