
from django.urls import path
from . import views

app_name = "subjects"

urlpatterns = [
    # TEACHER SUBJECTS
    path("teacher/", views.teacher_subject_list, name="teacher_subjects"),
    path("teacher/add/", views.teacher_subject_create, name="teacher_subject_create"),
    path("teacher/<slug:subject_code>/", views.teacher_subject_overview, name="teacher_overview"),
    path("teacher/<slug:subject_code>/delete/", views.teacher_subject_delete, name="teacher_subject_delete"),

    # TEACHER SCHEDULE
    path("teacher/<slug:subject_code>/schedule/add/", views.teacher_schedule_create, name="teacher_schedule_create"),
    path("teacher/<slug:subject_code>/schedule/<int:schedule_id>/edit/", views.teacher_schedule_edit, name="teacher_schedule_edit"),
    path("teacher/<slug:subject_code>/schedule/<int:schedule_id>/delete/", views.teacher_schedule_delete, name="teacher_schedule_delete"),

    # TEACHER SUBJECT MATERIALS
    path("teacher/<slug:subject_code>/materials/upload/", views.teacher_material_upload, name="teacher_material_upload"),
    path("teacher/<slug:subject_code>/materials/<int:material_id>/delete/", views.teacher_material_delete, name="teacher_material_delete"),

    # TEACHER TASKS
    path("teacher/<slug:subject_code>/tasks/add/", views.teacher_task_create, name="teacher_task_create"),
    path("teacher/<slug:subject_code>/tasks/<int:task_id>/edit/", views.teacher_task_edit, name="teacher_task_edit"),
    path("teacher/<slug:subject_code>/tasks/<int:task_id>/delete/", views.teacher_task_delete, name="teacher_task_delete"),

    # TEACHER SUBMISSIONS
    path("teacher/<slug:subject_code>/tasks/<int:task_id>/submissions/", views.teacher_task_submissions, name="teacher_task_submissions"),
    path("teacher/<slug:subject_code>/tasks/<int:task_id>/submissions/<int:submission_id>/", views.teacher_submission_detail, name="teacher_submission_detail"),

    # STUDENT SUBJECTS
    path("", views.subject_list, name="list"),
    path("<slug:subject_code>/", views.subject_detail, name="detail"),

    # STUDENT TASKS
    path("<slug:subject_code>/tasks/", views.subject_tasks, name="tasks"),
    path("<slug:subject_code>/tasks/<slug:task_id>/", views.subject_task_detail, name="task_detail"),
]