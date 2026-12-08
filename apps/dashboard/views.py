
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Exists, OuterRef
from django.shortcuts import render
from django.utils import timezone

from apps.sections.models import SectionEnrollment
from apps.announcements.models import (
    SectionAnnouncement,
    SectionAnnouncementRead,
)
from apps.subjects.models import Subject, Task, Submission


# ==========================================================
# STUDENT DASHBOARD
# ==========================================================

@login_required
def dashboard(request):

    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related("section")
        .order_by("-enrolled_at")
        .first()
    )

    new_announcements = SectionAnnouncement.objects.none()
    earlier_announcements = SectionAnnouncement.objects.none()

    if enrollment:
        student_reads = SectionAnnouncementRead.objects.filter(
            announcement=OuterRef("pk"),
            student=request.user,
        )

        announcements = (
            SectionAnnouncement.objects
            .filter(section=enrollment.section)
            .annotate(
                has_been_read=Exists(student_reads),
            )
        )

        new_announcements = (
            announcements
            .filter(has_been_read=False)
            .order_by("-created_at")[:3]
        )

        earlier_announcements = (
            announcements
            .filter(has_been_read=True)
            .order_by("-created_at")[:3]
        )

    now = timezone.now()
    seven_days_from_now = now + timedelta(days=7)

    student_submission = Submission.objects.filter(
        student=request.user,
        task=OuterRef("pk"),
    )

    upcoming_tasks = (
        Task.objects
        .filter(
            subject__enrollments__student=request.user,
            status=Task.Status.PUBLISHED,
            due_date__gte=now,
            due_date__lte=seven_days_from_now,
        )
        .annotate(
            has_submission=Exists(student_submission),
        )
        .filter(has_submission=False)
        .select_related("subject")
        .order_by("due_date")
    )

    context = {
        "new_announcements": new_announcements,
        "earlier_announcements": earlier_announcements,
        "upcoming_tasks": upcoming_tasks[:3],
        "has_more_tasks": upcoming_tasks.count() > 3,
    }

    return render(
        request,
        "dashboard/student_dashboard.html",
        context
    )


# ==========================================================
# STUDENT UPCOMING TASKS
# ==========================================================

@login_required
def upcoming_tasks_list(request):

    now = timezone.now()
    seven_days_from_now = now + timedelta(days=7)

    student_submission = Submission.objects.filter(
        student=request.user,
        task=OuterRef("pk"),
    )

    upcoming_tasks = (
        Task.objects
        .filter(
            subject__enrollments__student=request.user,
            status=Task.Status.PUBLISHED,
            due_date__gte=now,
            due_date__lte=seven_days_from_now,
        )
        .annotate(
            has_submission=Exists(student_submission),
        )
        .filter(has_submission=False)
        .select_related("subject")
        .order_by("due_date")
    )

    return render(
        request,
        "dashboard/student_dash_upcoming_task.html",
        {
            "upcoming_tasks": upcoming_tasks,
            "page_title": "Upcoming Tasks",
        },
    )


# ==========================================================
# TEACHER DASHBOARD
# ==========================================================

@login_required
def teacher_dashboard(request):

    total_subjects = Subject.objects.filter(
        teacher=request.user
    ).count()

    active_tasks = Task.objects.filter(
        subject__teacher=request.user,
        status=Task.Status.PUBLISHED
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
