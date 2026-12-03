
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.sections.models import SectionEnrollment
from apps.announcements.models import SectionAnnouncement

@login_required
def dashboard(request):
    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related("section")
        .order_by("-enrolled_at")
        .first()
    )

    announcements = SectionAnnouncement.objects.none()

    if enrollment:
        announcements = (
            SectionAnnouncement.objects
            .filter(section=enrollment.section)
            .order_by("-created_at")
        )

    context = {
        "new_announcements": announcements[:2],
        "earlier_announcements": announcements[2:5],
    }

    return render(
        request,
        "dashboard/student_dashboard.html",
        context
    )


def teacher_dashboard(request):
    return render(request, "dashboard/teacher_dashboard.html")
