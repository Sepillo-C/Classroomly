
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

    # Student class schedule
    path(
        "schedule/",
        views.class_schedule,
        name="class_schedule",
    ),

    # Student directory
    path(
        "students/",
        views.student_directory,
        name="student_directory",
    ),
    
    # Student important dates
    path(
        "important-dates/",
        views.important_dates,
        name="important_dates",
    ),
    
    # Student documents and files
    path(
        "documents/",
        views.student_documents,
        name="student_documents"
    ),

    # Student activities
    path(
        "activities/", 
        views.student_activities, 
        name="student_activities"
    ),
    
    # Teacher section
    path(
        "teacher/",
        views.teacher_sections,
        name="teacher_sections",
    ),
]
