from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.html import escape
from django.urls import reverse

from .models import Subject
from .forms import SubjectForm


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
    return render(request, "subjects/subjects.html", {
        "subjects": STUDENT_SUBJECTS.values(),
    })


def subject_detail(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(request, "subjects/subject_detail.html", {
        "subject": subject,
    })


def subject_tasks(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(request, "subjects/subject_tasks.html", {
        "subject": subject,
    })


def subject_task_detail(request, subject_code, task_id):
    subject = _get_student_subject_or_404(subject_code)

    return render(request, "subjects/task_detail.html", {
        "subject": subject,
        "task_id": task_id,
    })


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
            Q(name__istartswith=search_query)
            | Q(code__istartswith=search_query)
        )

    if selected_term:
        subjects = subjects.filter(term=selected_term)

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
# AJAX SUBJECT CARD HTML
# ==========================================================

def _render_teacher_subject_cards(subjects):
    if not subjects:
        return """
            <div class="col-span-full bg-white border border-[#E2E8F0] rounded-[12px] py-[60px] px-[20px] text-center">
                <div class="w-[50px] h-[50px] rounded-full bg-[#EEF2FF] flex items-center justify-center mx-auto mb-[14px]">
                    <i data-lucide="book-open" class="w-[23px] h-[23px] text-[#2864F0]"></i>
                </div>
                <h3 class="text-[17px] font-semibold text-[#1E293B] mb-[6px]">
                    No subjects found
                </h3>
                <p class="text-[13px] text-[#718096] mb-[17px]">
                    No subjects match your search. Try another name or code.
                </p>
                <button
                    type="button"
                    onclick="openSubjectModal()"
                    class="h-[38px] px-[15px] inline-flex items-center gap-[7px] bg-[#2864F0] text-white text-[12px] font-semibold rounded-[8px] hover:bg-blue-700 transition-colors"
                >
                    <i data-lucide="plus" class="w-[15px] h-[15px]"></i>
                    Create a subject
                </button>
            </div>
        """

    cards = []

    for subject in subjects:
        code = escape(subject.code)
        name = escape(subject.name)
        term = escape(subject.term)
        description = escape(
            subject.description[:107] + "..."
            if len(subject.description) > 110
            else subject.description
        ) if subject.description else "No description provided."

        overview_url = reverse(
            "subjects:teacher_overview",
            kwargs={"subject_code": subject.code},
        )

        cards.append(f"""
            <a
                href="{escape(overview_url)}"
                class="group block min-w-0 bg-white border border-[#E2E8F0] rounded-[12px] p-[20px] shadow-sm hover:shadow-md hover:border-[#2864F0] transition-all"
            >
                <div class="bg-[#EEF2FF] rounded-[7px] px-[11px] py-[9px] mb-[15px]">
                    <p class="text-[11px] font-medium text-[#2864F0]">
                        {code}
                        <span class="mx-[4px]">·</span>
                        Academic year {term}
                    </p>
                </div>

                <h2 class="text-[20px] font-bold text-[#1E293B] mb-[8px] group-hover:text-[#2864F0] transition-colors break-words">
                    {name}
                </h2>

                <p class="text-[12px] text-[#718096] leading-[1.7] mb-[18px] min-h-[40px] break-words">
                    {description}
                </p>

                <div class="w-full min-h-[39px] flex items-center justify-between gap-3 px-[12px] border border-[#DCE4F0] rounded-[7px] text-[12px] font-semibold text-[#2864F0] group-hover:bg-[#EEF4FF] transition-colors">
                    <span>Open &amp; manage subject</span>
                    <i data-lucide="arrow-right" class="w-[16px] h-[16px] shrink-0"></i>
                </div>
            </a>
        """)

    return "\n".join(cards)


# ==========================================================
# TEACHER SUBJECT LIST + AJAX SEARCH
# ==========================================================

@login_required
def teacher_subject_list(request):
    context = _get_teacher_subject_context(request)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "html": _render_teacher_subject_cards(
                context["subjects"]
            )
        })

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

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        {
            "subject": subject,
        },
    )