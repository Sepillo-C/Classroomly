from django.urls import path
from . import views

app_name = "announcements"

urlpatterns = [
    # ======================================================
    # TEACHER SUBJECT ANNOUNCEMENTS
    # ======================================================

    path(
        "teacher/<slug:subject_code>/add/",
        views.teacher_announcement_create,
        name="teacher_announcement_create",
    ),
    path(
        "teacher/<slug:subject_code>/<int:announcement_id>/edit/",
        views.teacher_announcement_edit,
        name="teacher_announcement_edit",
    ),
    path(
        "teacher/<slug:subject_code>/<int:announcement_id>/delete/",
        views.teacher_announcement_delete,
        name="teacher_announcement_delete",
    ),

    # ======================================================
    # STUDENT SECTION ANNOUNCEMENTS
    # ======================================================

    path(
        "section/",
        views.section_announcements,
        name="section_announcements",
    ),
    path(
        "section/add/",
        views.section_announcement_create,
        name="section_announcement_create",
    ),
    path(
        "section/<int:announcement_id>/",
        views.section_announcement_detail,
        name="section_announcement_detail",
    ),

    # ======================================================
    # STUDENT SUBJECT ANNOUNCEMENTS
    # ======================================================

    path(
        "<slug:subject_code>/",
        views.subject_announcements,
        name="subject_announcements",
    ),
    path(
        "<slug:subject_code>/<int:announcement_id>/",
        views.announcement_detail,
        name="announcement_detail",
    ),
]