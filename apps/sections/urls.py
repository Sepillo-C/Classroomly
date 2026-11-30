from django.urls import path
from . import views

app_name = "sections"

urlpatterns = [
    path("", views.teacher_sections, name="teacher_sections"),
]
