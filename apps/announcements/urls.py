
from django.urls import path
from . import views

app_name = "announcements"

urlpatterns = [
    # Section announcements
    path(
        "section/",
        views.section_announcements,
        name="section_announcements",
    ),
    path(
        "section/<int:announcement_id>/",
        views.section_announcement_detail,
        name="section_announcement_detail",
    ),

    # Subject announcements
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
