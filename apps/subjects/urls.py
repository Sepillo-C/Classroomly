from django.urls import path
from . import views

app_name = "subjects"

urlpatterns = [
    # TEACHER SUBJECT LIST
    path(
        "teacher/",
        views.list_teacher,
        name="teacher_subjects"
    ),

    # INDIVIDUAL TEACHER SUBJECT OVERVIEW
    path(
        "teacher/<slug:subject_code>/",
        views.overview_teacher,
        name="teacher_overview"
    ),

    # STUDENT SUBJECT LIST
    path(
        "",
        views.subject_list,
        name="list"
    ),

    # STUDENT SUBJECT OVERVIEW
    path(
        "<slug:subject_code>/",
        views.subject_detail,
        name="detail"
    ),

    # STUDENT TASKS
    path(
        "<slug:subject_code>/tasks/",
        views.subject_tasks,
        name="tasks"
    ),

    # STUDENT TASK DETAILS
    path(
        "<slug:subject_code>/tasks/<slug:task_id>/",
        views.subject_task_detail,
        name="task_detail"
    ),
]