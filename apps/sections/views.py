from functools import wraps

from django.db.models import Case, When, Value, IntegerField
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404

from .models import (
    Section,
    SectionEnrollment,
    ClassSchedule,
    ImportantDate,
)

from .forms import (
    SectionForm,
    ClassScheduleForm,
    ImportantDateForm,
)

from apps.announcements.models import SectionAnnouncement
from apps.announcements.forms import AnnouncementForm

from apps.subjects.models import (
    Enrollment,
    SubjectSchedule,
    SubjectMaterial,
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

    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related(
            "section",
            "section__school_year",
        )
        .order_by("-enrolled_at")
        .first()
    )

    if enrollment:
        enrolled_section = enrollment.section

        section = {
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
            "school_year": (
                enrolled_section.school_year.name
                if enrolled_section.school_year
                else "Not assigned"
            ),
        }
    else:
        section = None

    schedules = (
        SubjectSchedule.objects
        .filter(subject__enrollments__student=request.user)
        .select_related(
            "subject",
            "subject__teacher",
        )
        .annotate(
            day_order=Case(
                When(day_of_week="monday", then=Value(1)),
                When(day_of_week="tuesday", then=Value(2)),
                When(day_of_week="wednesday", then=Value(3)),
                When(day_of_week="thursday", then=Value(4)),
                When(day_of_week="friday", then=Value(5)),
                When(day_of_week="saturday", then=Value(6)),
                When(day_of_week="sunday", then=Value(7)),
                output_field=IntegerField(),
            )
        )
        .order_by("day_order", "start_time")
        .distinct()
    )

    total_subjects = Enrollment.objects.filter(
        student=request.user
    ).count()

    school_days = (
        schedules
        .values("day_of_week")
        .distinct()
        .count()
    )

    rooms = list(
        schedules
        .exclude(room="")
        .values_list("room", flat=True)
        .distinct()
    )

    if not rooms:
        classroom = "Not assigned"
    elif len(rooms) == 1:
        classroom = rooms[0]
    else:
        classroom = "Multiple rooms"

    return render(
        request,
        "sections/class_schedule_student.html",
        {
            "page_title": "Class Schedule",
            "section": section,
            "schedules": schedules,
            "total_subjects": total_subjects,
            "school_days": school_days,
            "total_classes": schedules.count(),
            "classroom": classroom,
        }
    )


# ==========================================================
# STUDENT DIRECTORY
# ==========================================================

@login_required
def student_directory(request):

    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related("section", "section__school_year")
        .order_by("-enrolled_at")
        .first()
    )

    if enrollment:
        enrolled_section = enrollment.section

        section = {
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
            "school_year": (
                enrolled_section.school_year.name
                if enrolled_section.school_year else "Not assigned"
            ),
        }

        students = (
            SectionEnrollment.objects
            .filter(section=enrolled_section)
            .select_related("student")
            .order_by(
                "student__first_name",
                "student__last_name"
            )
        )
    else:
        section = None
        students = SectionEnrollment.objects.none()

    return render(
        request,
        "sections/student_directory_student.html",
        {
            "page_title": "Student Directory",
            "section": section,
            "students": students,
            "student_count": students.count(),
        }
    )


# ==========================================================
# STUDENT IMPORTANT DATES
# ==========================================================

@login_required
def important_dates(request):

    enrollment = (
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

    if enrollment:
        enrolled_section = enrollment.section
        adviser = enrolled_section.adviser

        section = {
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
            "school_year": (
                enrolled_section.school_year.name
                if enrolled_section.school_year
                else "Not assigned"
            ),
            "adviser": (
                adviser.get_full_name() or adviser.username
                if adviser
                else "No adviser assigned"
            ),
        }

        events = (
            ImportantDate.objects
            .filter(
                section=enrolled_section,
                date__gte=timezone.localdate(),
            )
            .order_by("date", "title")
        )

    else:
        section = None
        events = ImportantDate.objects.none()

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

    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related("section", "section__school_year")
        .order_by("-enrolled_at")
        .first()
    )

    if enrollment:
        enrolled_section = enrollment.section

        section = {
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
            "school_year": (
                enrolled_section.school_year.name
                if enrolled_section.school_year else "Not assigned"
            ),
        }
    else:
        section = None

    # GET MATERIALS FROM SUBJECTS THE STUDENT IS ENROLLED IN
    materials = (
        SubjectMaterial.objects
        .filter(subject__enrollments__student=request.user)
        .select_related(
            "subject",
            "subject__teacher",
        )
        .order_by("-uploaded_at")
        .distinct()
    )

    documents = []

    for material in materials:

        filename = material.file.name.split("/")[-1]

        file_type = (
            filename.rsplit(".", 1)[-1].upper()
            if "." in filename
            else "FILE"
        )

        teacher = material.subject.teacher

        documents.append({
            "title": material.title or filename,
            "file_name": filename,
            "uploaded_by": (
                teacher.get_full_name() or teacher.username
            ),
            "date": material.uploaded_at,
            "category": material.subject.name,
            "file_type": file_type,
            "url": material.file.url,
            "subject_code": material.subject.code,
        })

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

    enrollment = (
        SectionEnrollment.objects
        .filter(student=request.user)
        .select_related("section", "section__school_year")
        .order_by("-enrolled_at")
        .first()
    )

    if enrollment:
        enrolled_section = enrollment.section

        section = {
            "grade_level": enrolled_section.get_grade_level_display(),
            "section_name": enrolled_section.name,
            "school_year": (
                enrolled_section.school_year.name
                if enrolled_section.school_year
                else "Not assigned"
            ),
        }
    else:
        section = None

    activities = []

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

    # STUDENT ROSTER
    section_enrollments = SectionEnrollment.objects.none()

    if section:
        section_enrollments = (
            SectionEnrollment.objects
            .filter(section=section)
            .select_related("student")
            .order_by(
                "student__first_name",
                "student__last_name"
            )
        )

    representative_count = section_enrollments.filter(
        is_representative=True
    ).count()
    representative_limit = SectionEnrollment.MAX_REPRESENTATIVES
    remaining_representative_slots = max(
        0,
        representative_limit - representative_count
    )

    announcements = get_section_announcements(section)
    class_schedules = get_class_schedules(section)
    important_dates = get_important_dates(section)

    # SECTION FORMS
    form = SectionForm()
    edit_form = SectionForm(instance=section) if section else None

    # ANNOUNCEMENT FORMS
    announcement_form = AnnouncementForm()
    edit_announcement_form = None
    editing_announcement = None

    # CLASS SCHEDULE FORMS
    schedule_form = ClassScheduleForm()
    edit_schedule_form = None
    editing_schedule = None

    # IMPORTANT DATE FORMS
    important_date_form = ImportantDateForm()
    edit_important_date_form = None
    editing_important_date = None

    # MODAL STATES
    edit_modal_open = False

    announcement_modal_open = False
    edit_announcement_modal_open = False

    schedule_modal_open = False
    edit_schedule_modal_open = False

    important_date_modal_open = False
    edit_important_date_modal_open = False

    if request.method == "POST":

        action = request.POST.get("action")

        # ASSIGN SECTION REPRESENTATIVE
        if action == "assign_representative" and section:
            try:
                with transaction.atomic():
                    locked_section = Section.objects.select_for_update().get(
                        pk=section.pk,
                        adviser=request.user,
                    )
                    enrollment = get_object_or_404(
                        SectionEnrollment.objects.select_for_update(),
                        pk=request.POST.get("enrollment_id"),
                        section=locked_section,
                    )

                    if enrollment.is_representative:
                        messages.info(
                            request,
                            "This student is already a section representative."
                        )
                    else:
                        current_count = SectionEnrollment.objects.filter(
                            section=locked_section,
                            is_representative=True,
                        ).count()

                        if current_count >= SectionEnrollment.MAX_REPRESENTATIVES:
                            messages.error(
                                request,
                                "This section already has the maximum of "
                                f"{SectionEnrollment.MAX_REPRESENTATIVES} representatives."
                            )
                        else:
                            enrollment.is_representative = True
                            enrollment.save(update_fields=["is_representative"])
                            messages.success(
                                request,
                                f"{enrollment.student.get_full_name() or enrollment.student.username} "
                                "has been assigned as a section representative."
                            )
            except Section.DoesNotExist:
                messages.error(request, "Your advisory section could not be found.")

            return redirect("sections:teacher_sections")

        # REMOVE SECTION REPRESENTATIVE
        elif action == "remove_representative" and section:
            enrollment = get_object_or_404(
                SectionEnrollment.objects.select_related("student"),
                pk=request.POST.get("enrollment_id"),
                section=section,
            )

            if enrollment.is_representative:
                enrollment.is_representative = False
                enrollment.save(update_fields=["is_representative"])
                messages.success(
                    request,
                    f"{enrollment.student.get_full_name() or enrollment.student.username} "
                    "is no longer a section representative."
                )
            else:
                messages.info(request, "This student is not a section representative.")

            return redirect("sections:teacher_sections")

        # CREATE SECTION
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

        # EDIT SECTION
        elif action == "edit" and section:

            edit_form, success = update_section(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_modal_open = True

        # DELETE SECTION
        elif action == "delete" and section:

            delete_section(request, section)

            return redirect("sections:teacher_sections")

        # CREATE ANNOUNCEMENT
        elif action == "post_announcement" and section:

            announcement_form, success = create_announcement(
                request,
                section
            )

            if success:
                return redirect("sections:teacher_sections")

            announcement_modal_open = True

        # EDIT ANNOUNCEMENT
        elif action == "edit_announcement" and section:

            (
                edit_announcement_form,
                editing_announcement,
                success,
            ) = update_announcement(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_announcement_modal_open = True

        # DELETE ANNOUNCEMENT
        elif action == "delete_announcement" and section:

            delete_announcement(request, section)

            return redirect("sections:teacher_sections")

        # ADD CLASS SCHEDULE
        elif action in ("add_schedule", "create_schedule") and section:

            schedule_form, success = create_class_schedule(
                request,
                section
            )

            if success:
                return redirect("sections:teacher_sections")

            schedule_modal_open = True

        # EDIT CLASS SCHEDULE
        elif action == "edit_schedule" and section:

            (
                edit_schedule_form,
                editing_schedule,
                success,
            ) = update_class_schedule(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_schedule_modal_open = True

        # DELETE CLASS SCHEDULE
        elif action == "delete_schedule" and section:

            delete_class_schedule(request, section)

            return redirect("sections:teacher_sections")

        # ADD IMPORTANT DATE
        elif action in (
            "add_important_date",
            "create_important_date",
        ) and section:

            important_date_form, success = create_important_date(
                request,
                section
            )

            if success:
                return redirect("sections:teacher_sections")

            important_date_modal_open = True

        # EDIT IMPORTANT DATE
        elif action == "edit_important_date" and section:

            (
                edit_important_date_form,
                editing_important_date,
                success,
            ) = update_important_date(request, section)

            if success:
                return redirect("sections:teacher_sections")

            edit_important_date_modal_open = True

        # DELETE IMPORTANT DATE
        elif action == "delete_important_date" and section:

            delete_important_date(request, section)

            return redirect("sections:teacher_sections")

    return render(
        request,
        "sections/sections_teacher.html",
        {
            # SECTION
            "section": section,
            "form": form,
            "edit_form": edit_form,
            "edit_modal_open": edit_modal_open,

            # STUDENT ROSTER
            "section_enrollments": section_enrollments,
            "representative_count": representative_count,
            "representative_limit": representative_limit,
            "remaining_representative_slots": remaining_representative_slots,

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
            "important_dates": important_dates,
            "important_date_form": important_date_form,
            "important_date_modal_open": important_date_modal_open,
            "editing_important_date": editing_important_date,
            "edit_important_date_form": edit_important_date_form,
            "edit_important_date_modal_open": edit_important_date_modal_open,
        }
    )