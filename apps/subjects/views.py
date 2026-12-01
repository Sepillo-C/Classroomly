from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import (
    Subject,
    Task,
    Enrollment,
    TaskAttachment,
    Submission,
    SubmissionFile,
)

from .forms import (
    SubjectForm,
    TaskForm,
    SubmissionForm,
)


# ==========================================================
# STUDENT SUBJECT HELPER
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


# ==========================================================
# STUDENT SUBJECT LIST / JOIN SUBJECT
# ==========================================================

@login_required
def subject_list(request):

    if request.method == "POST":

        subject_code = request.POST.get(
            "subject_code", ""
        ).strip().upper()

        if not subject_code:
            messages.error(
                request,
                "Please enter a subject code."
            )
            return redirect("subjects:list")

        subject = Subject.objects.filter(
            code__iexact=subject_code
        ).first()

        if subject is None:
            messages.error(
                request,
                "Subject code not found. Please check the code and try again."
            )
            return redirect("subjects:list")

        try:
            with transaction.atomic():
                enrollment, created = Enrollment.objects.get_or_create(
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
        Subject.objects
        .filter(enrollments__student=request.user)
        .select_related("teacher")
        .prefetch_related("tasks")
        .distinct()
    )

    return render(
        request,
        "subjects/list_student.html",
        {
            "subjects": subjects,
        },
    )


# ==========================================================
# STUDENT SUBJECT DETAIL
# ==========================================================

@login_required
def subject_detail(request, subject_code):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    tasks = (
        subject.tasks
        .filter(status=Task.Status.PUBLISHED)
        .order_by("due_date")
    )

    return render(
        request,
        "subjects/overview_student.html",
        {
            "subject": subject,
            "tasks": tasks,
        },
    )


# ==========================================================
# STUDENT SUBJECT TASKS
# ==========================================================

@login_required
def subject_tasks(request, subject_code):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    tasks = (
        subject.tasks
        .filter(status=Task.Status.PUBLISHED)
        .order_by("due_date")
    )

    return render(
        request,
        "subjects/tasks_student.html",
        {
            "subject": subject,
            "tasks": tasks,
        },
    )


# ==========================================================
# STUDENT TASK DETAIL
# ==========================================================

@login_required
def subject_task_detail(request, subject_code, task_id):
    subject = _get_enrolled_subject_or_404(
        request,
        subject_code,
    )

    task = get_object_or_404(
        Task,
        pk=task_id,
        subject=subject,
        status=Task.Status.PUBLISHED,
    )

    submission = Submission.objects.filter(
        student=request.user,
        task=task,
    ).first()

    if request.method == "POST":
        form = SubmissionForm(
            request.POST,
            request.FILES,
            instance=submission,
        )

        if form.is_valid():
            uploaded_files = form.cleaned_data.get(
                "files",
                [],
            )

            if (
                not uploaded_files
                and not form.cleaned_data.get("comment", "").strip()
            ):
                form.add_error(
                    None,
                    "Please attach at least one file or write a comment.",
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
                    "Your task submission has been saved successfully.",
                )

                return redirect(
                    "subjects:task_detail",
                    subject_code=subject.code,
                    task_id=task.id,
                )

    else:
        form = SubmissionForm(
            instance=submission,
        )

    return render(
        request,
        "subjects/task_detail_student.html",
        {
            "subject": subject,
            "task": task,
            "task_id": task.id,
            "form": form,
            "submission": submission,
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
    tasks = (
        subject.tasks
        .all()
        .prefetch_related(
            "attachments",
            "submissions__student",
        )
    )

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

    context = _get_teacher_overview_context(
        subject,
    )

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

    form = TaskForm(
        request.POST,
        request.FILES,
    )

    if form.is_valid():
        uploaded_files = form.cleaned_data.get(
            "attachments",
            [],
        )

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
        request.FILES,
        instance=task,
    )

    if form.is_valid():
        uploaded_files = form.cleaned_data.get(
            "attachments",
            [],
        )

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

    return redirect(
        "subjects:teacher_subjects"
    )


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