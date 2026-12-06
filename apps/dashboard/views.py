from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.sections.models import SectionEnrollment
from apps.announcements.models import SectionAnnouncement
from apps.subjects.models import Subject, Task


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


@login_required
def teacher_dashboard(request):

    total_subjects = Subject.objects.filter(
        teacher=request.user
    ).count()

    active_tasks = Task.objects.filter(
        subject__teacher=request.user,
        status="published"
    ).count()

    recent_announcements = (
        SectionAnnouncement.objects
        .filter(section__adviser=request.user)
        .select_related("section")
        .order_by("-created_at")[:2]
    )

    context = {
        "total_subjects": total_subjects,
        "active_tasks": active_tasks,
        "recent_announcements": recent_announcements,
    }

    return render(
        request,
        "dashboard/teacher_dashboard.html",
        context
    )