from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render, get_object_or_404

from apps.subjects.views import _get_enrolled_subject_or_404
from apps.sections.models import SectionEnrollment

from .models import SectionAnnouncement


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
# STUDENT SUBJECT ANNOUNCEMENTS
# ==========================================================

@login_required
def subject_announcements(request, subject_code):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    return render(
        request,
        "announcements/list_student.html",
        {
            "subject": subject,
            "announcements": [],
            "page_title": "Announcements",
        },
    )


# ==========================================================
# STUDENT SUBJECT ANNOUNCEMENT DETAILS
# ==========================================================

@login_required
def announcement_detail(request, subject_code, announcement_id):
    _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    raise Http404("Announcement not found.")


# ==========================================================
# STUDENT SECTION ANNOUNCEMENTS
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
# STUDENT SECTION ANNOUNCEMENT DETAILS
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