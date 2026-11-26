from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.student_register_view, name='register'),
    path('login/', views.student_login_view, name='login'),
    path('admin-login/', views.admin_login_view, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.student_profile_view, name='profile'),
    path('profile/password/', views.student_password_change_view, name='change_password'),
]
