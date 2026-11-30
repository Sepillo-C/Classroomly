from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404

from .models import Subject, Task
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
# STUDENT SUBJECT HELPER
# ==========================================================

def _get_student_subject_or_404(subject_code):
    subject = STUDENT_SUBJECTS.get(subject_code)

    if not subject:
        raise Http404("Subject not found")

    return subject


# ==========================================================
# STUDENT VIEWS
# ==========================================================

def subject_list(request):
    return render(
        request,
        "subjects/subjects.html",
        {
            "subjects": STUDENT_SUBJECTS.values(),
        },
    )


def subject_detail(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(
        request,
        "subjects/subject_detail.html",
        {
            "subject": subject,
        },
    )


def subject_tasks(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(
        request,
        "subjects/subject_tasks.html",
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
    return get_object_or_404(
        Subject,
        teacher=request.user,
        code__iexact=subject_code,
    )


def _get_teacher_subject_context(request, form=None):
    search_query = request.GET.get("q", "").strip()
    selected_term = request.GET.get("term", "").strip()

    subjects = Subject.objects.filter(
        teacher=request.user
    )

    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query)
            | Q(code__icontains=search_query)
        )

    if selected_term:
        subjects = subjects.filter(
            term=selected_term
        )

    all_subjects = Subject.objects.filter(
        teacher=request.user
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
        "form": form if form is not None else SubjectForm(
            teacher=request.user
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
def teacher_subject_create(request):
    if request.method != "POST":
        return redirect("subjects:teacher_subjects")

    form = SubjectForm(
        request.POST,
        teacher=request.user,
    )

    if form.is_valid():
        subject = form.save(commit=False)
        subject.teacher = request.user
        subject.save()

        messages.success(
            request,
            f"{subject.name} was successfully created."
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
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
# TEACHER SUBJECT OVERVIEW
# ==========================================================

@login_required
def teacher_subject_overview(request, subject_code):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    tasks = subject.tasks.all()

    context = {
        "subject": subject,
        "tasks": tasks,
        "task_form": TaskForm(),

        "total_tasks": tasks.count(),

        "active_tasks": tasks.filter(
            status=Task.Status.PUBLISHED
        ).count(),

        "draft_tasks": tasks.filter(
            status=Task.Status.DRAFT
        ).count(),

        "show_task_modal": False,
    }

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )


# ==========================================================
# TEACHER CREATE TASK
# ==========================================================

@login_required
def teacher_task_create(request, subject_code):
    subject = _get_teacher_subject_or_404(
        request,
        subject_code,
    )

    if request.method != "POST":
        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    form = TaskForm(request.POST)

    if form.is_valid():
        task = form.save(commit=False)

        # Always attach the task to the subject in the URL.
        task.subject = subject
        task.save()

        messages.success(
            request,
            f'Task "{task.title}" was successfully created for {subject.name}.'
        )

        return redirect(
            "subjects:teacher_overview",
            subject_code=subject.code,
        )

    tasks = subject.tasks.all()

    context = {
        "subject": subject,
        "tasks": tasks,
        "task_form": form,

        "total_tasks": tasks.count(),

        "active_tasks": tasks.filter(
            status=Task.Status.PUBLISHED
        ).count(),

        "draft_tasks": tasks.filter(
            status=Task.Status.DRAFT
        ).count(),

        "show_task_modal": True,
    }

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )