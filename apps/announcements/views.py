from django.http import Http404
from django.shortcuts import render

from apps.subjects.views import _get_enrolled_subject_or_404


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
# STUDENT SECTION ANNOUNCEMENT DATA
# ==========================================================

SECTION_ANNOUNCEMENTS = {
    "G10-A": [
        {
            "id": 1,
            "title": "Adjusted Dismissal Schedule",
            "author": "Ms. Priya Nair",
            "published_at": "November 28, 2026 · 9:00 AM",
            "sort_date": "2026-11-28T09:00:00",
            "content": (
                "Please be informed that our dismissal time today "
                "will be adjusted. Kindly wait for further instructions "
                "from your class adviser."
            ),
            "attachments": [],
        },
        {
            "id": 2,
            "title": "Parent-Teacher Conference",
            "author": "Ms. Priya Nair",
            "published_at": "November 27, 2026 · 2:30 PM",
            "sort_date": "2026-11-27T14:30:00",
            "content": (
                "A parent-teacher conference will be held next week. "
                "Please inform your parents or guardians and wait "
                "for the official schedule."
            ),
            "attachments": [],
        },
    ],
}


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

def section_announcements(request):
    section_code = "G10-A"

    announcements = list(
        SECTION_ANNOUNCEMENTS.get(section_code, [])
    )

    announcements.sort(
        key=lambda announcement: announcement["sort_date"],
        reverse=True,
    )

    read_ids = request.session.get(
        "read_section_announcements",
        [],
    )

    for announcement in announcements:
        announcement["is_read"] = (
            announcement["id"] in read_ids
        )

    context = {
        "section": {
            "code": section_code,
            "grade_level": "Grade 10",
            "section_name": "Section A",
        },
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

def section_announcement_detail(request, announcement_id):
    section_code = "G10-A"

    announcements = SECTION_ANNOUNCEMENTS.get(
        section_code,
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
        raise Http404("Section announcement not found.")

    read_ids = request.session.get(
        "read_section_announcements",
        [],
    )

    if announcement_id not in read_ids:
        read_ids.append(announcement_id)

        request.session["read_section_announcements"] = read_ids

    context = {
        "section": {
            "code": section_code,
            "grade_level": "Grade 10",
            "section_name": "Section A",
        },
        "announcement": announcement,
        "page_title": "Announcement Details",
    }

    return render(
        request,
        "announcements/detail_section_student.html",
        context,
    )