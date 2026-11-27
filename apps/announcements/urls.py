
from django.urls import path
from . import views

app_name = "announcements"

urlpatterns = [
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
