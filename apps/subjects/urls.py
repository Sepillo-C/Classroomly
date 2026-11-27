from django.urls import path
from . import views

app_name = "subjects"

urlpatterns = [

    # TEACHER
    path(
        "teacher/",
        views.overview_teacher,
        name="teacher_subjects",
    ),

    # STUDENT
    path("", views.subject_list, name="list"),

    path(
        "<slug:subject_code>/",
        views.subject_detail,
        name="detail",
    ),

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