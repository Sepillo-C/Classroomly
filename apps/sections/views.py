from datetime import date
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404

from .models import (
    Section,
    SectionEnrollment,
    SectionAnnouncement,
    ClassSchedule,
    ImportantDate,
)

from .forms import (
    SectionForm,
    AnnouncementForm,
    ClassScheduleForm,
    ImportantDateForm,
)


# ==========================================================
# PERMISSIONS
# ==========================================================

def teacher_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, "profile"):
            raise PermissionDenied

        if request.user.profile.role != "teacher":
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper


# ==========================================================
# STUDENT SECTION
# ==========================================================

@login_required
def student_section(request):

    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related(
            "section",
            "section__school_year",
            "section__adviser"
        )
        .order_by("-enrolled_at")
        .first()
    )

    # JOIN SECTION
    if request.method == "POST":

        code = request.POST.get("enrollment_code", "").strip().upper()

        if not code:
            messages.error(request, "Please enter a section code.")

        else:
            section = (
                Section.objects
                .select_related("school_year", "adviser")
                .filter(enrollment_code=code)
                .first()
            )

            if not section:
                messages.error(request, "Invalid section code.")

            elif not section.school_year:
                messages.error(
                    request,
                    "This section does not have a school year assigned."
                )

            else:
                existing_enrollment = (
                    SectionEnrollment.objects
                    .filter(
                        student=request.user,
                        school_year=section.school_year
                    )
                    .select_related("section")
                    .first()
                )

                if existing_enrollment:

                    if existing_enrollment.section_id == section.id:
                        messages.warning(
                            request,
                            "You have already joined this section."
                        )

                    else:
                        messages.error(
                            request,
                            "You are already enrolled in another section "
                            "for this school year."
                        )

                else:
                    try:
                        with transaction.atomic():
                            SectionEnrollment.objects.create(
                                student=request.user,
                                section=section,
                                school_year=section.school_year
                            )

                        messages.success(
                            request,
                            f"You successfully joined {section.name}!"
                        )

                        return redirect("sections:student_section")

                    except IntegrityError:
                        messages.error(
                            request,
                            "Unable to join this section. "
                            "You may already be enrolled in another section."
                        )

        enrollment = (
            SectionEnrollment.objects
            .filter(student=request.user)
            .select_related(
                "section",
                "section__school_year",
                "section__adviser"
            )
            .order_by("-enrolled_at")
            .first()
        )

    section = None

    if enrollment:
        enrolled_section = enrollment.section
        adviser = enrolled_section.adviser

        section = {
            "code": enrolled_section.enrollment_code,
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
            "school_year": (
                enrolled_section.school_year.name
                if enrolled_section.school_year else ""
            ),
            "adviser": (
                adviser.get_full_name() or adviser.username
                if adviser else "No adviser assigned"
            ),
            "student_count": enrolled_section.enrollments.count(),
        }

    return render(
        request,
        "sections/sections_student.html",
        {
            "page_title": "Section",
            "section": section,
        }
    )


# ==========================================================
# STUDENT CLASS SCHEDULE
# ==========================================================

@login_required
def class_schedule(request):

    section = {
        "grade_level": "Grade 10",
        "section_name": "Section A",
        "school_year": "2026–2027",
    }

    return render(
        request,
        "sections/class_schedule_student.html",
        {
            "page_title": "Class Schedule",
            "section": section,
        }
    )


# ==========================================================
# STUDENT DIRECTORY
# ==========================================================

@login_required
def student_directory(request):

    section = {
        "grade_level": "Grade 10",
        "section_name": "Section A",
        "school_year": "2026–2027",
        "adviser": "Ms. Priya Nair",
    }

    students = [
        {
            "student_id": "2026-1001",
            "first_name": "Avery",
            "last_name": "Morgan",
        },
        {
            "student_id": "2026-1002",
            "first_name": "Ethan",
            "last_name": "Carter",
        },
        {
            "student_id": "2026-1003",
            "first_name": "Sophia",
            "last_name": "Reyes",
        },
        {
            "student_id": "2026-1004",
            "first_name": "Liam",
            "last_name": "Anderson",
        },
        {
            "student_id": "2026-1005",
            "first_name": "Isabella",
            "last_name": "Garcia",
        },
        {
            "student_id": "2026-1006",
            "first_name": "Noah",
            "last_name": "Williams",
        },
        {
            "student_id": "2026-1007",
            "first_name": "Mia",
            "last_name": "Santos",
        },
        {
            "student_id": "2026-1008",
            "first_name": "Lucas",
            "last_name": "Brown",
        },
    ]

    return render(
        request,
        "sections/student_directory_student.html",
        {
            "page_title": "Student Directory",
            "section": section,
            "students": students,
            "student_count": len(students),
        }
    )


# ==========================================================
# STUDENT IMPORTANT DATES
# ==========================================================

@login_required
def important_dates(request):

    section = {
        "grade_level": "Grade 10",
        "section_name": "Section A",
        "school_year": "2026–2027",
        "adviser": "Ms. Priya Nair",
    }

    events = [
        {
            "title": "First Quarter Examination",
            "date": date(2026, 12, 7),
            "day": "Monday",
            "category": "Examination",
            "description": "First quarter assessment for all subjects.",
        },
        {
            "title": "Science Project Submission",
            "date": date(2026, 12, 10),
            "day": "Thursday",
            "category": "Deadline",
            "description": "Submission of the Science project.",
        },
        {
            "title": "Classroom Cleaning",
            "date": date(2026, 12, 14),
            "day": "Monday",
            "category": "Activity",
            "description": "Scheduled classroom cleaning activity.",
        },
        {
            "title": "School Christmas Program",
            "date": date(2026, 12, 18),
            "day": "Friday",
            "category": "School Event",
            "description": "Annual school Christmas celebration.",
        },
    ]

    return render(
        request,
        "sections/important_dates_student.html",
        {
            "page_title": "Important Dates",
            "section": section,
            "events": events,
        }
    )


# ==========================================================
# STUDENT DOCUMENTS & FILES
# ==========================================================

@login_required
def student_documents(request):

    section = {
        "grade_level": "Grade 10",
        "section_name": "Section A",
        "school_year": "2026–2027",
        "adviser": "Ms. Priya Nair",
    }

    documents = [
        {
            "title": "Class Schedule",
            "file_name": "class_schedule.pdf",
            "category": "Academic",
            "file_type": "PDF",
            "uploaded_by": "Ms. Priya Nair",
            "date": "2026-11-20",
        },
        {
            "title": "Student Handbook",
            "file_name": "student_handbook.pdf",
            "category": "Reference",
            "file_type": "PDF",
            "uploaded_by": "Ms. Priya Nair",
            "date": "2026-11-18",
        },
        {
            "title": "Science Project Guidelines",
            "file_name": "science_project_guidelines.pdf",
            "category": "Academic",
            "file_type": "PDF",
            "uploaded_by": "Mr. Daniel Cruz",
            "date": "2026-11-15",
        },
        {
            "title": "Class Officers List",
            "file_name": "class_officers_list.docx",
            "category": "Reference",
            "file_type": "DOCX",
            "uploaded_by": "Ms. Priya Nair",
            "date": "2026-11-12",
        },
    ]

    return render(
        request,
        "sections/student_documents_student.html",
        {
            "page_title": "Documents & Files",
            "section": section,
            "documents": documents,
        }
    )


# ==========================================================
# STUDENT ACTIVITIES & EVENTS
# ==========================================================

@login_required
def student_activities(request):

    section = {
        "grade_level": "Grade 10",
        "section_name": "Section A",
        "school_year": "2026–2027",
        "adviser": "Ms. Priya Nair",
    }

    activities = [
        {
            "title": "Classroom Team Building",
            "date": date(2026, 12, 5),
            "day": "Saturday",
            "category": "Class Activity",
            "description": "A team-building activity for all students in the section.",
            "location": "School Grounds",
            "status": "Upcoming",
        },
        {
            "title": "Science Quiz Bee",
            "date": date(2026, 12, 11),
            "day": "Friday",
            "category": "Academic",
            "description": "A friendly science competition among students.",
            "location": "Science Laboratory",
            "status": "Upcoming",
        },
        {
            "title": "Christmas Party",
            "date": date(2026, 12, 19),
            "day": "Saturday",
            "category": "Celebration",
            "description": "Year-end Christmas celebration with classmates.",
            "location": "Classroom",
            "status": "Upcoming",
        },
        {
            "title": "Sports Fest",
            "date": date(2027, 1, 15),
            "day": "Friday",
            "category": "School Event",
            "description": "Annual school sports festival.",
            "location": "School Gymnasium",
            "status": "Upcoming",
        },
    ]

    return render(
        request,
        "sections/student_activities_student.html",
        {
            "page_title": "Activities & Events",
            "section": section,
            "activities": activities,
        }
    )


# ==========================================================
# TEACHER SECTION HELPERS
# ==========================================================

def get_teacher_section(user):
    return (
        Section.objects
        .filter(adviser=user)
        .select_related("school_year")
        .first()
    )


def get_section_announcements(section):
    if not section:
        return SectionAnnouncement.objects.none()

    return (
        SectionAnnouncement.objects
        .filter(section=section)
        .order_by("-created_at")
    )


def get_class_schedules(section):
    if not section:
        return ClassSchedule.objects.none()

    return (
        ClassSchedule.objects
        .filter(section=section)
        .order_by("day", "start_time")
    )


def get_important_dates(section):
    if not section:
        return ImportantDate.objects.none()

    return (
        ImportantDate.objects
        .filter(section=section)
        .order_by("date", "title")
    )


# ==========================================================
# SECTION CRUD
# ==========================================================

def create_section(request):

    form = SectionForm(request.POST)

    if not form.is_valid():
        return form, False

    section = form.save(commit=False)
    section.adviser = request.user

    try:
        section.save()

        messages.success(
            request,
            "Your advisory class has been created successfully."
        )

        return form, True

    except IntegrityError:
        messages.error(
            request,
            "An advisory class with these details already exists."
        )

        return form, False


def update_section(request, section):

    form = SectionForm(
        request.POST,
        instance=section
    )

    if not form.is_valid():
        return form, False

    updated_section = form.save(commit=False)
    updated_section.adviser = request.user

    try:
        updated_section.save()

        messages.success(
            request,
            "Your advisory class has been updated successfully."
        )

        return form, True

    except IntegrityError:
        messages.error(
            request,
            "An advisory class with these details already exists."
        )

        return form, False


def delete_section(request, section):

    try:
        section.delete()

        messages.success(
            request,
            "Your advisory class has been deleted successfully."
        )

    except ProtectedError:
        messages.error(
            request,
            "This advisory class cannot be deleted because it "
            "still has related records, such as student enrollments."
        )


# ==========================================================
# ANNOUNCEMENT CRUD
# ==========================================================

def create_announcement(request, section):

    form = AnnouncementForm(request.POST)

    if form.is_valid():
        announcement = form.save(commit=False)
        announcement.section = section
        announcement.save()

        messages.success(
            request,
            "Your announcement has been posted successfully."
        )

        return form, True

    return form, False


def update_announcement(request, section):

    announcement = get_object_or_404(
        SectionAnnouncement,
        pk=request.POST.get("announcement_id"),
        section=section
    )

    form = AnnouncementForm(
        request.POST,
        instance=announcement
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            "Your announcement has been updated successfully."
        )

        return form, announcement, True

    return form, announcement, False


def delete_announcement(request, section):

    announcement = get_object_or_404(
        SectionAnnouncement,
        pk=request.POST.get("announcement_id"),
        section=section
    )

    announcement.delete()

    messages.success(
        request,
        "Your announcement has been deleted successfully."
    )


# ==========================================================
# CLASS SCHEDULE CRUD
# ==========================================================

def create_class_schedule(request, section):

    form = ClassScheduleForm(request.POST)

    if form.is_valid():
        schedule = form.save(commit=False)
        schedule.section = section
        schedule.save()

        messages.success(
            request,
            "Class schedule added successfully."
        )

        return form, True

    return form, False


def update_class_schedule(request, section):

    schedule = get_object_or_404(
        ClassSchedule,
        pk=request.POST.get("schedule_id"),
        section=section
    )

    form = ClassScheduleForm(
        request.POST,
        instance=schedule
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            "Class schedule updated successfully."
        )

        return form, schedule, True

    return form, schedule, False


def delete_class_schedule(request, section):

    schedule = get_object_or_404(
        ClassSchedule,
        pk=request.POST.get("schedule_id"),
        section=section
    )

    schedule.delete()

    messages.success(
        request,
        "Class schedule deleted successfully."
    )


# ==========================================================
# IMPORTANT DATE CRUD
# ==========================================================

def create_important_date(request, section):

    form = ImportantDateForm(request.POST)

    if form.is_valid():
        important_date = form.save(commit=False)
        important_date.section = section
        important_date.save()

        messages.success(
            request,
            "Important date added successfully."
        )

        return form, True

    return form, False


def update_important_date(request, section):

    important_date = get_object_or_404(
        ImportantDate,
        pk=request.POST.get("important_date_id"),
        section=section
    )

    form = ImportantDateForm(
        request.POST,
        instance=important_date
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            "Important date updated successfully."
        )

        return form, important_date, True

    return form, important_date, False


def delete_important_date(request, section):

    important_date = get_object_or_404(
        ImportantDate,
        pk=request.POST.get("important_date_id"),
        section=section
    )

    important_date.delete()

    messages.success(
        request,
        "Important date deleted successfully."
    )


# ==========================================================
# TEACHER SECTION MANAGEMENT
# ==========================================================

@login_required
@teacher_required
def teacher_sections(request):

    section = get_teacher_section(request.user)

    # EXISTING DATA
    announcements = get_section_announcements(section)
    class_schedules = get_class_schedules(section)
    important_dates_list = get_important_dates(section)

    # SECTION FORMS
    form = SectionForm()
    edit_form = SectionForm(instance=section) if section else None

    # ANNOUNCEMENT FORMS
    announcement_form = AnnouncementForm()
    edit_announcement_form = None

    # SCHEDULE FORMS
    schedule_form = ClassScheduleForm()
    edit_schedule_form = None

    # IMPORTANT DATE FORMS
    important_date_form = ImportantDateForm()
    edit_important_date_form = None

    # MODAL STATES
    edit_modal_open = False

    announcement_modal_open = False
    edit_announcement_modal_open = False

    schedule_modal_open = False
    edit_schedule_modal_open = False

    important_date_modal_open = False
    edit_important_date_modal_open = False

    # EDITING OBJECTS
    editing_announcement = None
    editing_schedule = None
    editing_important_date = None

    if request.method == "POST":

        action = request.POST.get("action")

        # ==========================================
        # CREATE SECTION
        # ==========================================

        if action == "create":

            if section:
                messages.error(
                    request,
                    "You already have an advisory class assigned."
                )

                return redirect("sections:teacher_sections")

            form, success = create_section(request)

            if success:
                return redirect("sections:teacher_sections")

        # ==========================================
        # EDIT SECTION
        # ==========================================

        elif action == "edit" and section:

            edit_form, success = update_section(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_modal_open = True

        # ==========================================
        # DELETE SECTION
        # ==========================================

        elif action == "delete" and section:

            delete_section(request, section)

            return redirect("sections:teacher_sections")

        # ==========================================
        # CREATE ANNOUNCEMENT
        # ==========================================

        elif action == "post_announcement" and section:

            announcement_form, success = create_announcement(
                request,
                section
            )

            if success:
                return redirect("sections:teacher_sections")

            announcement_modal_open = True

        # ==========================================
        # EDIT ANNOUNCEMENT
        # ==========================================

        elif action == "edit_announcement" and section:

            (
                edit_announcement_form,
                editing_announcement,
                success,
            ) = update_announcement(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_announcement_modal_open = True

        # ==========================================
        # DELETE ANNOUNCEMENT
        # ==========================================

        elif action == "delete_announcement" and section:

            delete_announcement(request, section)

            return redirect("sections:teacher_sections")

        # ==========================================
        # ADD CLASS SCHEDULE
        # ==========================================

        elif action == "add_schedule" and section:

            schedule_form, success = create_class_schedule(
                request,
                section
            )

            if success:
                return redirect("sections:teacher_sections")

            schedule_modal_open = True

        # ==========================================
        # EDIT CLASS SCHEDULE
        # ==========================================

        elif action == "edit_schedule" and section:

            (
                edit_schedule_form,
                editing_schedule,
                success,
            ) = update_class_schedule(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_schedule_modal_open = True

        # ==========================================
        # DELETE CLASS SCHEDULE
        # ==========================================

        elif action == "delete_schedule" and section:

            delete_class_schedule(request, section)

            return redirect("sections:teacher_sections")

        # ==========================================
        # ADD IMPORTANT DATE
        # ==========================================

        elif action == "add_important_date" and section:

            important_date_form, success = create_important_date(
                request,
                section
            )

            if success:
                return redirect("sections:teacher_sections")

            important_date_modal_open = True

        # ==========================================
        # EDIT IMPORTANT DATE
        # ==========================================

        elif action == "edit_important_date" and section:

            (
                edit_important_date_form,
                editing_important_date,
                success,
            ) = update_important_date(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_important_date_modal_open = True

        # ==========================================
        # DELETE IMPORTANT DATE
        # ==========================================

        elif action == "delete_important_date" and section:

            delete_important_date(request, section)

            return redirect("sections:teacher_sections")

    # ======================================================
    # TEACHER SECTION PAGE
    # ======================================================

    return render(
        request,
        "sections/sections_teacher.html",
        {
            # SECTION
            "section": section,
            "form": form,
            "edit_form": edit_form,
            "edit_modal_open": edit_modal_open,

            # ANNOUNCEMENTS
            "announcements": announcements,
            "announcement_form": announcement_form,
            "announcement_modal_open": announcement_modal_open,
            "editing_announcement": editing_announcement,
            "edit_announcement_form": edit_announcement_form,
            "edit_announcement_modal_open": edit_announcement_modal_open,

            # CLASS SCHEDULES
            "class_schedules": class_schedules,
            "schedule_form": schedule_form,
            "schedule_modal_open": schedule_modal_open,
            "editing_schedule": editing_schedule,
            "edit_schedule_form": edit_schedule_form,
            "edit_schedule_modal_open": edit_schedule_modal_open,

            # IMPORTANT DATES
            "important_dates": important_dates_list,
            "important_date_form": important_date_form,
            "important_date_modal_open": important_date_modal_open,
            "editing_important_date": editing_important_date,
            "edit_important_date_form": edit_important_date_form,
            "edit_important_date_modal_open": edit_important_date_modal_open,
        }
    )