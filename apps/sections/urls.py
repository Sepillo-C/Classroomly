
from django.urls import path
from . import views

app_name = "sections"

urlpatterns = [
    # Student section
    path(
        "",
        views.student_section,
        name="student_section",
    ),

    # Teacher section
    path(
        "teacher/",
        views.teacher_sections,
        name="teacher_sections",
    ),
]
