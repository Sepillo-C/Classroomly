from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from apps.subjects.views import (
    _get_enrolled_subject_or_404,
    _get_teacher_subject_or_404,
    _get_teacher_overview_context,
)
from apps.sections.models import SectionEnrollment

from .models import SectionAnnouncement, SectionAnnouncementRead, SubjectAnnouncement
from .forms import (
    AnnouncementForm,
    SubjectAnnouncementForm,
    
)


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
# TEACHER SUBJECT ANNOUNCEMENT CONTEXT
# ==========================================================

def _get_teacher_announcement_context(
    subject,
    form=None,
    edit_announcement=None,
    show_announcement_modal=False,
):
    context = _get_teacher_overview_context(subject)

    context.update({
        "announcements": (
            SubjectAnnouncement.objects
            .filter(subject=subject)
            .order_by("-created_at")
        ),
        "announcement_form": (
            form if form is not None else SubjectAnnouncementForm()
        ),
        "edit_announcement": edit_announcement,
        "show_announcement_modal": show_announcement_modal,
    })

    return context


# ==========================================================
# TEACHER CREATE SUBJECT ANNOUNCEMENT
# ==========================================================

@login_required
@require_POST
def teacher_announcement_create(request, subject_code):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    form = SubjectAnnouncementForm(request.POST)

    if form.is_valid():
        announcement = form.save(commit=False)
        announcement.subject = subject
        announcement.save()

        messages.success(
            request,
            "Announcement was successfully published."
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_announcement_context(
        subject,
        form=form,
        show_announcement_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


# ==========================================================
# TEACHER EDIT SUBJECT ANNOUNCEMENT
# ==========================================================

@login_required
@require_POST
def teacher_announcement_edit(
    request,
    subject_code,
    announcement_id,
):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    announcement = get_object_or_404(
        SubjectAnnouncement,
        pk=announcement_id,
        subject=subject,
    )

    form = SubjectAnnouncementForm(
        request.POST,
        instance=announcement,
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            "Announcement was successfully updated."
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_announcement_context(
        subject,
        form=form,
        edit_announcement=announcement,
        show_announcement_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


# ==========================================================
# TEACHER DELETE SUBJECT ANNOUNCEMENT
# ==========================================================

@login_required
@require_POST
def teacher_announcement_delete(
    request,
    subject_code,
    announcement_id,
):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    announcement = get_object_or_404(
        SubjectAnnouncement,
        pk=announcement_id,
        subject=subject,
    )

    announcement.delete()

    messages.success(
        request,
        "Announcement was successfully deleted."
    )

    return redirect(
        "subjects:teacher_overview",
        subject_code=subject.code,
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

    announcements = (
        SubjectAnnouncement.objects
        .filter(subject=subject)
        .order_by("-created_at")
    )

    return render(
        request,
        "announcements/list_student.html",
        {
            "subject": subject,
            "announcements": announcements,
            "page_title": "Announcements",
        },
    )


# ==========================================================
# STUDENT SUBJECT ANNOUNCEMENT DETAILS
# ==========================================================

@login_required
def announcement_detail(
    request,
    subject_code,
    announcement_id,
):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    announcement = get_object_or_404(
        SubjectAnnouncement,
        pk=announcement_id,
        subject=subject,
    )

    return render(
        request,
        "announcements/detail_student.html",
        {
            "subject": subject,
            "announcement": announcement,
            "page_title": "Announcement Details",
        },
    )


# ==========================================================
# STUDENT SECTION ANNOUNCEMENTS
# ==========================================================

@login_required
def section_announcements(request):
    enrollment = get_student_section_enrollment(request)

    announcements = SectionAnnouncement.objects.none()
    section = None
    is_representative = False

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

        is_representative = enrollment.is_representative

    return render(
        request,
        "announcements/list_section_student.html",
        {
            "section": section,
            "announcements": announcements,
            "is_representative": is_representative,
            "announcement_form": AnnouncementForm(),
            "page_title": "Section Announcements",
        },
    )


# ==========================================================
# STUDENT CREATE SECTION ANNOUNCEMENT
# REPRESENTATIVES ONLY
# ==========================================================

@login_required
@require_POST
def section_announcement_create(request):
    enrollment = get_student_section_enrollment(request)

    if not enrollment:
        raise Http404("You are not enrolled in a section.")

    if not enrollment.is_representative:
        raise Http404("You are not allowed to post announcements.")

    form = AnnouncementForm(request.POST)

    if form.is_valid():
        announcement = form.save(commit=False)
        announcement.section = enrollment.section
        announcement.save()

        messages.success(
            request,
            "Your section announcement was successfully published."
        )

        return redirect("announcements:section_announcements")

    announcements = (
        SectionAnnouncement.objects
        .filter(section=enrollment.section)
        .order_by("-created_at")
    )

    section = {
        "code": enrollment.section.enrollment_code,
        "grade_level": enrollment.section.get_grade_level_display(),
        "section_name": enrollment.section.name,
    }

    return render(
        request,
        "announcements/list_section_student.html",
        {
            "section": section,
            "announcements": announcements,
            "is_representative": True,
            "announcement_form": form,
            "show_announcement_modal": True,
            "page_title": "Section Announcements",
        },
    )


# ==========================================================
# STUDENT SECTION ANNOUNCEMENT DETAILS
# ==========================================================


@login_required
def section_announcement_detail(
    request,
    announcement_id,
):
    enrollment = get_student_section_enrollment(request)

    if not enrollment:
        raise Http404(
            "You are not enrolled in a section."
        )

    enrolled_section = enrollment.section

    announcement = get_object_or_404(
        SectionAnnouncement,
        pk=announcement_id,
        section=enrolled_section,
    )

    SectionAnnouncementRead.objects.get_or_create(
        announcement=announcement,
        student=request.user,
    )

    section = {
        "code": enrolled_section.enrollment_code,
        "grade_level": enrolled_section.get_grade_level_display(),
        "section_name": enrolled_section.name,
    }

    return render(
        request,
        "announcements/detail_section_student.html",
        {
            "section": section,
            "announcement": announcement,
            "page_title": "Announcement Details",
        },
    )
