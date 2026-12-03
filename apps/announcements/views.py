
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render, get_object_or_404

from apps.subjects.views import _get_enrolled_subject_or_404
from apps.sections.models import SectionEnrollment, SectionAnnouncement


# ==========================================================
# STUDENT SUBJECT ANNOUNCEMENT DATA
# ==========================================================

ANNOUNCEMENTS = {
    "SCI-10": [
        {
            "id": 1,
            "title": "Laboratory Activity Reminder",
            "teacher": "Ms. Priya Nair",
            "published_at": "November 27, 2026 · 8:30 AM",
            "sort_date": "2026-11-27T08:30:00",
            "content": (
                "Please remember to bring your laboratory notebook "
                "for our upcoming chemistry activity. Make sure your "
                "previous activity is also completed."
            ),
            "attachments": [
                {"name": "Laboratory_Guide.pdf", "size": "285 KB"},
                {"name": "Experiment_Instructions.docx", "size": "94 KB"},
            ],
            "is_read": False,
        },
        {
            "id": 2,
            "title": "Upcoming Science Quiz",
            "teacher": "Ms. Priya Nair",
            "published_at": "November 26, 2026 · 2:15 PM",
            "sort_date": "2026-11-26T14:15:00",
            "content": (
                "Our next science quiz will cover the topics discussed "
                "in our recent lessons. Please review your notes."
            ),
            "attachments": [],
            "is_read": False,
        },
        {
            "id": 3,
            "title": "Class Materials Available",
            "teacher": "Ms. Priya Nair",
            "published_at": "November 24, 2026 · 9:00 AM",
            "sort_date": "2026-11-24T09:00:00",
            "content": (
                "The supplementary learning materials for this week's "
                "lessons are now available. You may use them as "
                "additional references."
            ),
            "attachments": [
                {"name": "Science_Review_Notes.pdf", "size": "150 KB"},
            ],
            "is_read": True,
        },
    ],
}


# ==========================================================
# STUDENT SECTION ENROLLMENT HELPER
# ==========================================================

def get_student_section_enrollment(request):
    return (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related(
            "section",
            "section__school_year",
            "section__adviser",
        )
        .order_by("-enrolled_at")
        .first()
    )


# ==========================================================
# STUDENT SUBJECT ANNOUNCEMENTS VIEW
# ==========================================================

def subject_announcements(request, subject_code):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    announcements = list(
        ANNOUNCEMENTS.get(subject.code, [])
    )

    announcements.sort(
        key=lambda announcement: announcement["sort_date"],
        reverse=True,
    )

    announcements.sort(
        key=lambda announcement: announcement["is_read"]
    )

    context = {
        "subject": subject,
        "announcements": announcements,
        "page_title": "Announcements",
    }

    return render(
        request,
        "announcements/list_student.html",
        context,
    )


# ==========================================================
# STUDENT SUBJECT ANNOUNCEMENT DETAILS VIEW
# ==========================================================

def announcement_detail(request, subject_code, announcement_id):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    announcements = ANNOUNCEMENTS.get(
        subject.code,
        []
    )

    announcement = next(
        (
            item
            for item in announcements
            if item["id"] == announcement_id
        ),
        None,
    )

    if announcement is None:
        raise Http404("Announcement not found.")

    announcement["is_read"] = True

    context = {
        "subject": subject,
        "announcement": announcement,
        "page_title": "Announcement Details",
    }

    return render(
        request,
        "announcements/detail_student.html",
        context,
    )


# ==========================================================
# STUDENT SECTION ANNOUNCEMENTS VIEW
# ==========================================================

@login_required
def section_announcements(request):
    enrollment = get_student_section_enrollment(request)

    announcements = SectionAnnouncement.objects.none()
    section = None

    if enrollment:
        enrolled_section = enrollment.section

        announcements = (
            SectionAnnouncement.objects
            .filter(section=enrolled_section)
            .order_by("-created_at")
        )

        section = {
            "code": enrolled_section.enrollment_code,
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
        }

    context = {
        "section": section,
        "announcements": announcements,
        "page_title": "Section Announcements",
    }

    return render(
        request,
        "announcements/list_section_student.html",
        context,
    )


# ==========================================================
# STUDENT SECTION ANNOUNCEMENT DETAILS VIEW
# ==========================================================

@login_required
def section_announcement_detail(request, announcement_id):
    enrollment = get_student_section_enrollment(request)

    if not enrollment:
        raise Http404("You are not enrolled in a section.")

    enrolled_section = enrollment.section

    announcement = get_object_or_404(
        SectionAnnouncement,
        pk=announcement_id,
        section=enrolled_section,
    )

    section = {
        "code": enrolled_section.enrollment_code,
        "grade_level": enrolled_section.get_grade_level_display(),
        "section_name": enrolled_section.name,
    }

    context = {
        "section": section,
        "announcement": announcement,
        "page_title": "Announcement Details",
    }

    return render(
        request,
        "announcements/detail_section_student.html",
        context,
    )
