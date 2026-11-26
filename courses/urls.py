from django.urls import path
from . import views

app_name = 'courses'
urlpatterns = [
    path('', views.course_list_view, name='catalog'),
    path('<int:pk>/', views.course_detail_view, name='detail'),
    path('manage/all/', views.manage_courses_view, name='manage'),
    path('manage/add/', views.course_create_view, name='create'),
    path('manage/<int:pk>/edit/', views.course_update_view, name='update'),
    path('manage/<int:pk>/delete/', views.course_delete_view, name='delete'),
]
