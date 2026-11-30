import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Subject, Task, Enrollment
from .forms import SubjectForm, TaskForm


# ==========================================================
# STUDENT SUBJECT DATA
# ==========================================================

STUDENT_SUBJECTS = {
    "MATH-10": {
        "name": "Mathematics",
        "code": "MATH-10",
        "teacher": "Dr. Sofia Chen",
        "section": "Section 10-A",
        "progress": 72,
        "pending_tasks": 2,
        "latest_update": "Review sheet for Unit 3 posted",
    },
    "SCI-10": {
        "name": "Science",
        "code": "SCI-10",
        "teacher": "Ms. Priya Nair",
        "section": "Section 10-A",
        "progress": 64,
        "pending_tasks": 3,
        "latest_update": "New activity posted",
    },
    "ENG-10": {
        "name": "English",
        "code": "ENG-10",
        "teacher": "Mr. James Lee",
        "section": "Section 10-A",
        "progress": 80,
        "pending_tasks": 1,
        "latest_update": "Reading assignment posted",
    },
    "CS-10": {
        "name": "Computer Science",
        "code": "CS-10",
        "teacher": "Ms. Angela Cruz",
        "section": "Section 10-A",
        "progress": 90,
        "pending_tasks": 0,
        "latest_update": "No new updates",
    },
    "HIST-10": {
        "name": "History",
        "code": "HIST-10",
        "teacher": "Mr. David Kim",
        "section": "Section 10-A",
        "progress": 58,
        "pending_tasks": 2,
        "latest_update": "Chapter 4 materials posted",
    },
}


# ==========================================================
# SHARED VALIDATION
# ==========================================================

def _is_valid_subject_code(subject_code):
    if not isinstance(subject_code, str):
        return False

    return bool(
        re.fullmatch(r"[-a-zA-Z0-9_]+", subject_code)
    )


# ==========================================================
# STUDENT SUBJECT HELPER
# ==========================================================

def _get_student_subject_or_404(subject_code):
    if not _is_valid_subject_code(subject_code):
        raise Http404("Subject not found.")

    subject = STUDENT_SUBJECTS.get(subject_code.upper())

    if subject is None:
        raise Http404("Subject not found.")

    return subject


# ==========================================================
# STUDENT VIEWS
# ==========================================================

def subject_list(request):
    return render(
        request,
        "subjects/list_student.html",
        {
            "subjects": STUDENT_SUBJECTS.values(),
        },
    )


def subject_detail(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(
        request,
        "subjects/overview_student.html",
        {
            "subject": subject,
        },
    )


def subject_tasks(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(
        request,
        "subjects/task_detail_student.html",
        {
            "subject": subject,
        },
    )


def subject_task_detail(request, subject_code, task_id):
    subject = _get_student_subject_or_404(subject_code)

    return render(
        request,
        "subjects/task_detail.html",
        {
            "subject": subject,
            "task_id": task_id,
        },
    )


# ==========================================================
# TEACHER SUBJECT HELPER
# ==========================================================

def _get_teacher_subject_or_404(request, subject_code):
    if not _is_valid_subject_code(subject_code):
        raise Http404("Subject not found.")

    return get_object_or_404(
        Subject,
        teacher=request.user,
        code__iexact=subject_code,
    )


def _get_teacher_subject_context(request, form=None):
    search_query = request.GET.get("q", "").strip()
    selected_term = request.GET.get("term", "").strip()

    all_subjects = Subject.objects.filter(
        teacher=request.user
    )

    subjects = all_subjects

    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query)
            | Q(code__icontains=search_query)
        )

    if selected_term:
        subjects = subjects.filter(
            term=selected_term
        )

    terms = (
        all_subjects
        .values_list("term", flat=True)
        .distinct()
        .order_by("term")
    )

    return {
        "subjects": subjects,
        "search_query": search_query,
        "selected_term": selected_term,
        "terms": terms,
        "form": (
            form
            if form is not None
            else SubjectForm(teacher=request.user)
        ),
    }


# ==========================================================
# TEACHER SUBJECT LIST
# ==========================================================

@login_required
def teacher_subject_list(request):
    context = _get_teacher_subject_context(request)

    return render(
        request,
        "subjects/subjects_teacher.html",
        context,
    )


# ==========================================================
# TEACHER CREATE SUBJECT
# ==========================================================

@login_required
@require_POST
def teacher_subject_create(request):
    form = SubjectForm(
        request.POST,
        teacher=request.user,
    )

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

    context = _get_teacher_subject_context(
        request,
        form=form,
    )

    context["show_subject_modal"] = True

    return render(
        request,
        "subjects/subjects_teacher.html",
        context,
    )


# ==========================================================
# TEACHER SUBJECT OVERVIEW CONTEXT
# ==========================================================

def _get_teacher_overview_context(
    subject,
    task_form=None,
    show_task_modal=False,
    edit_task=None,
    edit_task_form=None,
    show_edit_modal=False,
):
    tasks = subject.tasks.all()

    published_tasks = tasks.filter(
        status=Task.Status.PUBLISHED
    ).count()

    return {
        "subject": subject,
        "tasks": tasks,

        "task_form": (
            task_form
            if task_form is not None
            else TaskForm()
        ),

        "total_tasks": tasks.count(),

        "published_tasks": published_tasks,

        # Kept for compatibility with the existing template.
        "active_tasks": published_tasks,

        "total_students": Enrollment.objects.filter(
            subject=subject
        ).count(),

        "show_task_modal": show_task_modal,

        "edit_task": edit_task,

        "edit_task_form": (
            edit_task_form
            if edit_task_form is not None
            else (
                TaskForm(instance=edit_task)
                if edit_task is not None
                else None
            )
        ),

        "show_edit_modal": show_edit_modal,
    }


# ==========================================================
# TEACHER SUBJECT OVERVIEW
# ==========================================================

@login_required
def teacher_subject_overview(request, subject_code):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    context = _get_teacher_overview_context(subject)

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


# ==========================================================
# TEACHER CREATE TASK
# ==========================================================

@login_required
@require_POST
def teacher_task_create(request, subject_code):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    form = TaskForm(request.POST)

    if form.is_valid():
        task = form.save(commit=False)

        task.subject = subject
        task.status = Task.Status.PUBLISHED

        task.save()

        messages.success(
            request,
            f'Task "{task.title}" was successfully published '
            f'for {subject.name}.'
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_overview_context(
        subject,
        task_form=form,
        show_task_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


# ==========================================================
# TEACHER EDIT TASK
# ==========================================================

@login_required
@require_POST
def teacher_task_edit(request, subject_code, task_id):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    task = get_object_or_404(
        Task,
        pk=task_id,
        subject=subject,
    )

    form = TaskForm(
        request.POST,
        instance=task,
    )

    if form.is_valid():
        task = form.save(commit=False)

        task.subject = subject
        task.status = Task.Status.PUBLISHED

        task.save()

        messages.success(
            request,
            f'Task "{task.title}" was successfully updated.'
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    context = _get_teacher_overview_context(
        subject,
        edit_task=task,
        edit_task_form=form,
        show_edit_modal=True,
    )

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


# ==========================================================
# TEACHER DELETE SUBJECT
# ==========================================================

@login_required
@require_POST
def teacher_subject_delete(request, subject_code):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    subject_name = subject.name

    with transaction.atomic():
        subject.delete()

    messages.success(
        request,
        f"{subject_name} was successfully deleted."
    )

    return redirect("subjects:teacher_subjects")


# ==========================================================
# TEACHER DELETE TASK
# ==========================================================

@login_required
@require_POST
def teacher_task_delete(request, subject_code, task_id):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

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