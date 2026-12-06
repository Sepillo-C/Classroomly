from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import (
    Subject, Task, Enrollment,
    TaskAttachment, Submission, SubmissionFile,
    SubjectSchedule, SubjectMaterial,
)

from .forms import (
    SubjectForm, TaskForm, SubmissionForm,
    SubjectScheduleForm, SubjectMaterialForm,
)

from apps.announcements.models import SubjectAnnouncement
from apps.announcements.forms import SubjectAnnouncementForm


# ==========================================================
# HELPERS
# ==========================================================

def _get_enrolled_subject_or_404(request, subject_code):
    if not request.user.is_authenticated:
        raise Http404("Subject not found.")

    return get_object_or_404(
        Subject.objects.filter(
            enrollments__student=request.user
        ).select_related("teacher"),
        code__iexact=subject_code,
    )


def _get_teacher_subject_or_404(request, subject_code):
    return get_object_or_404(
        Subject,
        teacher=request.user,
        code__iexact=subject_code,
    )


def _get_teacher_overview_context(
    subject,
    task_form=None,
    show_task_modal=False,
    edit_task=None,
    edit_task_form=None,
    show_edit_modal=False,
    announcement_form=None,
    show_announcement_modal=False,
    edit_announcement=None,
    edit_announcement_form=None,
    show_edit_announcement_modal=False,
    material_form=None,
    show_material_modal=False,
):
    tasks = subject.tasks.all().prefetch_related(
        "attachments",
        "submissions__student",
    )

    published_tasks = tasks.filter(
        status=Task.Status.PUBLISHED
    ).count()

    announcements = subject.announcements.all()

    return {
        "subject": subject,
        "schedules": subject.schedules.all(),
        "schedule_form": SubjectScheduleForm(),
        "tasks": tasks,
        "task_form": task_form if task_form is not None else TaskForm(),
        "total_tasks": tasks.count(),
        "published_tasks": published_tasks,
        "active_tasks": published_tasks,
        "total_students": Enrollment.objects.filter(
            subject=subject
        ).count(),
        "show_task_modal": show_task_modal,
        "edit_task": edit_task,
        "edit_task_form": (
            edit_task_form
            if edit_task_form is not None
            else TaskForm(instance=edit_task) if edit_task else None
        ),
        "show_edit_modal": show_edit_modal,

        # SUBJECT ANNOUNCEMENTS
        "announcements": announcements,
        "announcement_form": (
            announcement_form
            if announcement_form is not None
            else SubjectAnnouncementForm()
        ),
        "show_announcement_modal": show_announcement_modal,
        "edit_announcement": edit_announcement,
        "edit_announcement_form": (
            edit_announcement_form
            if edit_announcement_form is not None
            else SubjectAnnouncementForm(instance=edit_announcement)
            if edit_announcement else None
        ),
        "show_edit_announcement_modal": show_edit_announcement_modal,

        # SUBJECT MATERIALS
        "subject_materials": subject.materials.all(),
        "material_form": (
            material_form
            if material_form is not None
            else SubjectMaterialForm()
        ),
        "show_material_modal": show_material_modal,
    }


def _get_teacher_subject_context(request, form=None):
    search_query = request.GET.get("q", "").strip()
    selected_term = request.GET.get("term", "").strip()

    all_subjects = Subject.objects.filter(teacher=request.user)
    subjects = all_subjects

    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query)
            | Q(code__icontains=search_query)
        )

    if selected_term:
        subjects = subjects.filter(term=selected_term)

    terms = (
        all_subjects.values_list("term", flat=True)
        .distinct()
        .order_by("term")
    )

    return {
        "subjects": subjects,
        "search_query": search_query,
        "selected_term": selected_term,
        "terms": terms,
        "form": form if form is not None else SubjectForm(
            teacher=request.user
        ),
    }


# ==========================================================
# STUDENT SUBJECTS
# ==========================================================

@login_required
def subject_list(request):
    if request.method == "POST":
        subject_code = request.POST.get("subject_code", "").strip()

        if not subject_code:
            messages.error(request, "Please enter a subject code.")
            return redirect("subjects:list")

        subject = Subject.objects.filter(
            code__iexact=subject_code
        ).first()

        if not subject:
            messages.error(
                request,
                "Subject code not found. Please check the code and try again."
            )
            return redirect("subjects:list")

        try:
            with transaction.atomic():
                _, created = Enrollment.objects.get_or_create(
                    student=request.user,
                    subject=subject,
                )

            if created:
                messages.success(
                    request,
                    f"You have successfully joined {subject.name}."
                )
            else:
                messages.warning(
                    request,
                    "You are already enrolled in this subject."
                )

        except IntegrityError:
            messages.warning(
                request,
                "You are already enrolled in this subject."
            )

        return redirect("subjects:list")

    subjects = (
        Subject.objects.filter(enrollments__student=request.user)
        .select_related("teacher")
        .prefetch_related("tasks")
        .distinct()
    )

    return render(
        request,
        "subjects/list_student.html",
        {"subjects": subjects},
    )


@login_required
def subject_detail(request, subject_code):
    subject = _get_enrolled_subject_or_404(request, subject_code)

    tasks = subject.tasks.filter(
        status=Task.Status.PUBLISHED
    ).order_by("due_date")

    subject_materials = subject.materials.all()

    return render(
        request,
        "subjects/overview_student.html",
        {
            "subject": subject,
            "tasks": tasks,
            "subject_materials": subject_materials,
        },
    )


@login_required
def subject_tasks(request, subject_code):
    subject = _get_enrolled_subject_or_404(request, subject_code)

    tasks = subject.tasks.filter(
        status=Task.Status.PUBLISHED
    ).order_by("due_date")

    return render(
        request,
        "subjects/tasks_student.html",
        {"subject": subject, "tasks": tasks},
    )


@login_required
def subject_task_detail(request, subject_code, task_id):
    subject = _get_enrolled_subject_or_404(request, subject_code)

    task = get_object_or_404(
        Task.objects.prefetch_related("attachments"),
        pk=task_id,
        subject=subject,
        status=Task.Status.PUBLISHED,
    )

    submission = (
        Submission.objects
        .filter(
            student=request.user,
            task=task,
        )
        .prefetch_related("files")
        .first()
    )

    if request.method == "POST":
        form = SubmissionForm(
            request.POST,
            request.FILES,
            instance=submission,
        )

        if form.is_valid():
            uploaded_files = form.cleaned_data.get("files", [])
            comment = form.cleaned_data.get("comment", "").strip()

            if not uploaded_files and not comment and not submission:
                form.add_error(
                    None,
                    "Please attach at least one file or write a comment."
                )
            else:
                submission = form.save(commit=False)
                submission.student = request.user
                submission.task = task
                submission.save()

                for uploaded_file in uploaded_files:
                    SubmissionFile.objects.create(
                        submission=submission,
                        file=uploaded_file,
                    )

                messages.success(
                    request,
                    "Your task submission has been saved successfully."
                )

                return redirect(
                    "subjects:task_detail",
                    subject_code=subject.code,
                    task_id=task.id,
                )
    else:
        form = SubmissionForm(instance=submission)

    if submission:
        submission.refresh_from_db()

    return render(
        request,
        "subjects/task_detail_student.html",
        {
            "subject": subject,
            "task": task,
            "task_id": task.id,
            "form": form,
            "submission": submission,
            "grade": submission.points if submission else None,
            "feedback": submission.feedback if submission else "",
            "is_graded": (
                submission is not None
                and submission.points is not None
            ),
        },
    )


# ==========================================================
# TEACHER SUBJECTS
# ==========================================================

@login_required
def teacher_subject_list(request):
    return render(
        request,
        "subjects/subjects_teacher.html",
        _get_teacher_subject_context(request),
    )


@login_required
@require_POST
def teacher_subject_create(request):
    form = SubjectForm(request.POST, teacher=request.user)

    if form.is_valid():
        try:
            with transaction.atomic():
                subject = form.save(commit=False)
                subject.teacher = request.user
                subject.save()

            messages.success(
                request,
                f"{subject.name} was successfully created. "
                f"Your subject code is {subject.code}."
            )

            return redirect(
                "subjects:teacher_overview",
                subject_code=subject.code,
            )

        except IntegrityError:
            form.add_error(
                None,
                "We couldn't generate a unique subject code. "
                "Please try creating the subject again."
            )

    context = _get_teacher_subject_context(request, form)
    context["show_subject_modal"] = True

    return render(
        request,
        "subjects/subjects_teacher.html",
        context,
    )


@login_required
def teacher_subject_overview(request, subject_code):
    subject = _get_teacher_subject_or_404(request, subject_code)

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        _get_teacher_overview_context(subject),
    )


# ==========================================================
# TEACHER SUBJECT MATERIALS
# ==========================================================

@login_required
@require_POST
def teacher_material_upload(request, subject_code):
    subject = _get_teacher_subject_or_404(request, subject_code)

    form = SubjectMaterialForm(
        request.POST,
        request.FILES,
    )

    if form.is_valid():
        uploaded_files = form.cleaned_data.get("files", [])

        with transaction.atomic():
            for uploaded_file in uploaded_files:
                SubjectMaterial.objects.create(
                    subject=subject,
                    title=uploaded_file.name,
                    file=uploaded_file,
                )

        messages.success(
            request,
            f"{len(uploaded_files)} subject material(s) uploaded successfully."
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_overview_context(
        subject,
        material_form=form,
        show_material_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


@login_required
@require_POST
def teacher_material_delete(request, subject_code, material_id):
    subject = _get_teacher_subject_or_404(request, subject_code)

    material = get_object_or_404(
        SubjectMaterial,
        pk=material_id,
        subject=subject,
    )

    material_title = material.title or material.file.name

    if material.file:
        material.file.delete(save=False)

    material.delete()

    messages.success(
        request,
        f'"{material_title}" was successfully deleted.'
    )

    return redirect(
        "subjects:teacher_overview",
        subject_code=subject.code,
    )


# ==========================================================
# TEACHER SUBJECT ANNOUNCEMENTS
# ==========================================================

@login_required
@require_POST
def teacher_announcement_create(request, subject_code):
    subject = _get_teacher_subject_or_404(request, subject_code)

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

    context = _get_teacher_overview_context(
        subject,
        announcement_form=form,
        show_announcement_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


@login_required
@require_POST
def teacher_announcement_edit(
    request,
    subject_code,
    announcement_id,
):
    subject = _get_teacher_subject_or_404(request, subject_code)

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

    context = _get_teacher_overview_context(
        subject,
        edit_announcement=announcement,
        edit_announcement_form=form,
        show_edit_announcement_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


@login_required
@require_POST
def teacher_announcement_delete(
    request,
    subject_code,
    announcement_id,
):
    subject = _get_teacher_subject_or_404(request, subject_code)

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
# TEACHER SUBJECT SCHEDULE
# ==========================================================

@login_required
@require_POST
def teacher_schedule_create(request, subject_code):
    subject = _get_teacher_subject_or_404(request, subject_code)
    form = SubjectScheduleForm(request.POST)

    if form.is_valid():
        schedule = form.save(commit=False)
        schedule.subject = subject
        schedule.save()

        messages.success(
            request,
            "Class schedule was successfully added."
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_overview_context(subject)
    context["schedule_form"] = form
    context["show_schedule_modal"] = True

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


@login_required
@require_POST
def teacher_schedule_edit(request, subject_code, schedule_id):
    subject = _get_teacher_subject_or_404(request, subject_code)

    schedule = get_object_or_404(
        SubjectSchedule,
        pk=schedule_id,
        subject=subject,
    )

    form = SubjectScheduleForm(
        request.POST,
        instance=schedule,
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            "Class schedule was successfully updated."
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_overview_context(subject)
    context["edit_schedule"] = schedule
    context["schedule_form"] = form
    context["show_edit_schedule_modal"] = True

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


@login_required
@require_POST
def teacher_schedule_delete(request, subject_code, schedule_id):
    subject = _get_teacher_subject_or_404(request, subject_code)

    schedule = get_object_or_404(
        SubjectSchedule,
        pk=schedule_id,
        subject=subject,
    )

    schedule.delete()

    messages.success(
        request,
        "Class schedule was successfully deleted."
    )

    return redirect(
        "subjects:teacher_overview",
        subject_code=subject.code,
    )


# ==========================================================
# TEACHER TASK SUBMISSIONS
# ==========================================================

@login_required
def teacher_task_submissions(request, subject_code, task_id):
    subject = _get_teacher_subject_or_404(request, subject_code)

    task = get_object_or_404(
        Task,
        pk=task_id,
        subject=subject,
    )

    enrollments = (
        Enrollment.objects.filter(subject=subject)
        .select_related("student")
    )

    submissions = (
        Submission.objects.filter(task=task)
        .select_related("student")
        .prefetch_related("files")
    )

    submissions_by_student = {
        submission.student_id: submission
        for submission in submissions
    }

    student_rows = []

    for enrollment in enrollments:
        submission = submissions_by_student.get(
            enrollment.student_id
        )

        student_rows.append({
            "student": enrollment.student,
            "enrollment": enrollment,
            "submission": submission,
            "has_submitted": submission is not None,
            "is_graded": (
                submission is not None
                and submission.points is not None
            ),
        })

    total_students = len(student_rows)
    submitted_count = sum(row["has_submitted"] for row in student_rows)
    graded_count = sum(row["is_graded"] for row in student_rows)

    return render(
        request,
        "subjects/task_submissions_teacher.html",
        {
            "subject": subject,
            "task": task,
            "student_rows": student_rows,
            "total_students": total_students,
            "submitted_count": submitted_count,
            "graded_count": graded_count,
            "pending_count": submitted_count - graded_count,
            "not_submitted_count": total_students - submitted_count,
        },
    )


# ==========================================================
# TEACHER SUBMISSION DETAIL / GRADING
# ==========================================================

@login_required
def teacher_submission_detail(
    request, subject_code, task_id, submission_id
):
    subject = _get_teacher_subject_or_404(request, subject_code)

    task = get_object_or_404(
        Task,
        pk=task_id,
        subject=subject,
    )

    submission = get_object_or_404(
        Submission.objects.select_related("student", "task")
        .prefetch_related("files"),
        pk=submission_id,
        task=task,
    )

    grading_error = None

    if request.method == "POST":
        points_value = request.POST.get("points", "").strip()
        feedback = request.POST.get("feedback", "").strip()

        try:
            points = int(points_value)

            if not 0 <= points <= 100:
                raise ValueError

        except (TypeError, ValueError):
            grading_error = "Please enter a valid grade between 0 and 100."

        if grading_error is None:
            submission.points = points
            submission.feedback = feedback
            submission.save(
                update_fields=["points", "feedback", "updated_at"]
            )

            messages.success(
                request,
                f"Grade for {submission.student} was saved successfully."
            )

            return redirect(
                "subjects:teacher_submission_detail",
                subject_code=subject.code,
                task_id=task.id,
                submission_id=submission.id,
            )

    return render(
        request,
        "subjects/submission_detail_teacher.html",
        {
            "subject": subject,
            "task": task,
            "submission": submission,
            "grading_error": grading_error,
        },
    )


# ==========================================================
# TEACHER CREATE / EDIT TASK
# ==========================================================

@login_required
@require_POST
def teacher_task_create(request, subject_code):
    subject = _get_teacher_subject_or_404(request, subject_code)
    form = TaskForm(request.POST, request.FILES)

    if form.is_valid():
        uploaded_files = form.cleaned_data.get("attachments", [])

        with transaction.atomic():
            task = form.save(commit=False)
            task.subject = subject
            task.status = Task.Status.PUBLISHED
            task.save()

            for uploaded_file in uploaded_files:
                TaskAttachment.objects.create(
                    task=task,
                    file=uploaded_file,
                )

        messages.success(
            request,
            f'Task "{task.title}" was successfully published for {subject.name}.'
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        _get_teacher_overview_context(
            subject,
            task_form=form,
            show_task_modal=True,
        ),
    )


@login_required
@require_POST
def teacher_task_edit(request, subject_code, task_id):
    subject = _get_teacher_subject_or_404(request, subject_code)

    task = get_object_or_404(
        Task,
        pk=task_id,
        subject=subject,
    )

    form = TaskForm(request.POST, request.FILES, instance=task)

    if form.is_valid():
        uploaded_files = form.cleaned_data.get("attachments", [])

        with transaction.atomic():
            task = form.save(commit=False)
            task.subject = subject
            task.status = Task.Status.PUBLISHED
            task.save()

            for uploaded_file in uploaded_files:
                TaskAttachment.objects.create(
                    task=task,
                    file=uploaded_file,
                )

        messages.success(
            request,
            f'Task "{task.title}" was successfully updated.'
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        _get_teacher_overview_context(
            subject,
            edit_task=task,
            edit_task_form=form,
            show_edit_modal=True,
        ),
    )


# ==========================================================
# TEACHER DELETE SUBJECT / TASK
# ==========================================================

@login_required
@require_POST
def teacher_subject_delete(request, subject_code):
    subject = _get_teacher_subject_or_404(request, subject_code)
    subject_name = subject.name

    with transaction.atomic():
        subject.delete()

    messages.success(
        request,
        f"{subject_name} was successfully deleted."
    )

    return redirect("subjects:teacher_subjects")


@login_required
@require_POST
def teacher_task_delete(request, subject_code, task_id):
    subject = _get_teacher_subject_or_404(request, subject_code)

    task = get_object_or_404(
        Task,
        pk=task_id,
        subject=subject,
    )

    task_title = task.title

    with transaction.atomic():
        task.delete()

    messages.success(
        request,
        f'"{task_title}" was successfully deleted.'
    )

    return redirect(
        "subjects:teacher_overview",
        subject_code=subject.code,
    )