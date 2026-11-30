from django.urls import path
from . import views

app_name = "subjects"

urlpatterns = [

    # ======================================================
    # TEACHER SUBJECT URLS
    # ======================================================

    path(
        "teacher/",
        views.teacher_subject_list,
        name="teacher_subjects",
    ),

    path(
        "teacher/add/",
        views.teacher_subject_create,
        name="teacher_subject_create",
    ),

    path(
        "teacher/<slug:subject_code>/delete/",
        views.teacher_subject_delete,
        name="teacher_subject_delete",
    ),

    # ======================================================
    # TEACHER TASK URLS
    # ======================================================

    path(
        "teacher/<slug:subject_code>/tasks/add/",
        views.teacher_task_create,
        name="teacher_task_create",
    ),

    path(
        "teacher/<slug:subject_code>/tasks/<int:task_id>/edit/",
        views.teacher_task_edit,
        name="teacher_task_edit",
    ),

    path(
        "teacher/<slug:subject_code>/tasks/<int:task_id>/delete/",
        views.teacher_task_delete,
        name="teacher_task_delete",
    ),

    # ======================================================
    # TEACHER SUBJECT OVERVIEW
    # ======================================================

    path(
        "teacher/<slug:subject_code>/",
        views.teacher_subject_overview,
        name="teacher_overview",
    ),

    # ======================================================
    # STUDENT SUBJECT URLS
    # ======================================================

    path(
        "",
        views.subject_list,
        name="list",
    ),

    path(
        "<slug:subject_code>/",
        views.subject_detail,
        name="detail",
    ),

    # ======================================================
    # STUDENT TASK URLS
    # ======================================================

    path(
        "<slug:subject_code>/tasks/",
        views.subject_tasks,
        name="tasks",
    ),

    path(
        "<slug:subject_code>/tasks/<slug:task_id>/",
        views.subject_task_detail,
        name="task_detail",
    ),
]