
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('tasks/', views.upcoming_tasks_list, name='upcoming_tasks'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
]
