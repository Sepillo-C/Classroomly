
from django.http import Http404
from django.shortcuts import render


# ==========================================================
# STUDENT SUBJECT DATA
# ==========================================================

STUDENT_SUBJECTS = {
    "MATH-10": {
        "name": "Mathematics",
        "code": "MATH-10",
        "teacher": "Dr. Sofia Chen",
        "section": "Section 10-A",
        "description": (
            "Quadratic functions, geometry, statistics, "
            "and real-world problem solving."
        ),
        "progress": 72,
        "pending_tasks": 2,
        "latest": "Review sheet for Unit 3 posted",
        "upcoming_tasks": [],
        "updates": [],
        "tasks": [],
    },

    "SCI-10": {
        "name": "Science",
        "code": "SCI-10",
        "teacher": "Ms. Priya Nair",
        "section": "Section 10-A",
        "description": (
            "Biology, chemistry, laboratory inquiry, "
            "and scientific research methods."
        ),
        "progress": 64,
        "pending_tasks": 3,
        "latest": "Science Fair groups announced",
        "upcoming_tasks": [
            {
                "title": "Genetics problem set",
                "due": "Due Sep 30",
                "status": "In Progress",
            },
            {
                "title": "Lab report: DNA extraction",
                "due": "Due Oct 3",
                "status": "Not Started",
            },
        ],
        "updates": [
            {
                "title": "Ms. Priya Nair",
                "description": "Room 204 · Tue & Thu office hours",
            },
            {
                "title": "Unread: Science Fair groups and topics",
                "description": "",
            },
            {
                "title": (
                    "Materials: Unit 3 study guide.pdf · "
                    "DNA extraction demo.mp4"
                ),
                "description": "",
            },
        ],
        "tasks": [
            {
                "id": "genetics-problem-set",
                "title": "Genetics problem set",
                "status": "In Progress",
                "due": "Sep 30, 2026 · 11:59 PM",
                "detail": "12 questions",
                "points": 20,
                "attachment": "problem-set.pdf",
            },
            {
                "id": "lab-report-dna-extraction",
                "title": "Lab report: DNA extraction",
                "status": "Not Started",
                "due": "Oct 3, 2026 · 11:59 PM",
                "detail": "Report template",
                "points": 40,
                "attachment": "lab-template.docx",
            },
            {
                "id": "cell-division-reflection",
                "title": "Cell division reflection",
                "status": "Submitted",
                "due": "Sep 26, 2026 · 6:00 PM",
                "detail": "Written response",
                "points": 10,
                "attachment": "submission-receipt.pdf",
            },
            {
                "id": "microscope-diagram",
                "title": "Microscope diagram",
                "status": "Overdue",
                "due": "Sep 22, 2026 · 11:59 PM",
                "detail": "Labelled diagram",
                "points": 15,
                "attachment": "diagram-guide.pdf",
            },
        ],
    },

    "ENG-10": {
        "name": "English",
        "code": "ENG-10",
        "teacher": "Mr. Lucas Bennett",
        "section": "Section 10-A",
        "description": (
            "World literature, academic writing, speaking, "
            "and critical reading."
        ),
        "progress": 81,
        "pending_tasks": 1,
        "latest": "Essay outline feedback posted",
        "upcoming_tasks": [],
        "updates": [],
        "tasks": [],
    },

    "CS-10": {
        "name": "Computer Science",
        "code": "CS-10",
        "teacher": "Ms. Amara Okafor",
        "section": "Section 10-A",
        "description": (
            "Programming fundamentals, web systems, data, "
            "and responsible technology."
        ),
        "progress": 58,
        "pending_tasks": 2,
        "latest": "Python lab resources uploaded",
        "upcoming_tasks": [],
        "updates": [],
        "tasks": [],
    },

    "HIST-10": {
        "name": "History",
        "code": "HIST-10",
        "teacher": "Mr. Mateo Santos",
        "section": "Section 10-A",
        "description": (
            "Modern world history through evidence, inquiry, "
            "and historical interpretation."
        ),
        "progress": 76,
        "pending_tasks": 0,
        "latest": "Primary source guide available",
        "upcoming_tasks": [],
        "updates": [],
        "tasks": [],
    },
}


# ==========================================================
# TEACHER SUBJECT DATA
# ==========================================================

TEACHER_SUBJECTS = [
    {
        "code": "SCI-10",
        "name": "Science",
        "term": "2026-27",
        "description": (
            "Biology, chemistry, laboratory inquiry, "
            "and scientific research methods."
        ),
        "students": 64,
        "active_tasks": 4,
        "awaiting_review": 8,
        "sections": [
            {
                "name": "Section 10-A",
                "students": 32,
                "schedule": "Mon / Wed · 10:30 AM",
            },
            {
                "name": "Section 10-B",
                "students": 32,
                "schedule": "Tue / Thu · 9:00 AM",
            },
        ],
        "latest_activity": [
            {
                "title": "Cell structure lab report",
                "description": (
                    "Due tomorrow · Sections 10-A and 10-B"
                ),
                "action": "View submissions",
            },
            {
                "title": "Science fair: research topics",
                "description": "Announcement published today",
                "action": "Edit announcement",
            },
        ],
    },

    {
        "code": "BIO-11",
        "name": "Biology",
        "term": "2026-27",
        "description": "Advanced biology and life sciences.",
        "students": 60,
        "active_tasks": 3,
        "awaiting_review": 5,
        "sections": [
            {
                "name": "Section 11-A",
                "students": 30,
                "schedule": "Mon / Wed · 1:00 PM",
            },
            {
                "name": "Section 11-B",
                "students": 30,
                "schedule": "Tue / Thu · 1:00 PM",
            },
        ],
        "latest_activity": [],
    },

    {
        "code": "CHEM-12",
        "name": "Chemistry",
        "term": "2026-27",
        "description": "Chemical principles and laboratory studies.",
        "students": 30,
        "active_tasks": 3,
        "awaiting_review": 4,
        "sections": [
            {
                "name": "Section 12-A",
                "students": 30,
                "schedule": "Mon / Fri · 9:00 AM",
            },
        ],
        "latest_activity": [],
    },

    {
        "code": "RES-12",
        "name": "Research Methods",
        "term": "2026-27",
        "description": "Research methods and academic investigation.",
        "students": 30,
        "active_tasks": 2,
        "awaiting_review": 3,
        "sections": [
            {
                "name": "Section 12-B",
                "students": 30,
                "schedule": "Wed / Fri · 2:00 PM",
            },
        ],
        "latest_activity": [],
    },
]


# ==========================================================
# STUDENT SUBJECT HELPERS
# ==========================================================

def _get_student_subject_or_404(subject_code):
    subject = STUDENT_SUBJECTS.get(subject_code.upper())

    if subject is None:
        raise Http404("Subject not found")

    return subject


# ==========================================================
# TEACHER SUBJECT HELPERS
# ==========================================================

def _get_teacher_subject_or_404(subject_code):
    subject = next(
        (
            subject
            for subject in TEACHER_SUBJECTS
            if subject["code"].upper() == subject_code.upper()
        ),
        None,
    )

    if subject is None:
        raise Http404("Subject not found")

    return subject


# ==========================================================
# STUDENT SUBJECT VIEWS
# ==========================================================

def subject_list(request):
    return render(
        request,
        "subjects/list_student.html",
        {
            "page_title": "Subjects",
            "subjects": STUDENT_SUBJECTS.values(),
        },
    )


def subject_detail(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)

    return render(
        request,
        "subjects/overview_student.html",
        {
            "page_title": "Subject Overview",
            "subject": subject,
        },
    )


def subject_tasks(request, subject_code):
    subject = _get_student_subject_or_404(subject_code)
    tasks = subject.get("tasks", [])

    counts = {
        "todo": sum(
            task["status"] in ("Not Started", "In Progress")
            for task in tasks
        ),
        "in_progress": sum(
            task["status"] == "In Progress"
            for task in tasks
        ),
        "submitted": sum(
            task["status"] == "Submitted"
            for task in tasks
        ),
        "overdue": sum(
            task["status"] == "Overdue"
            for task in tasks
        ),
    }

    return render(
        request,
        "subjects/tasks_student.html",
        {
            "page_title": "Subject Tasks",
            "subject": subject,
            "tasks": tasks,
            "counts": counts,
        },
    )


def subject_task_detail(request, subject_code, task_id):
    subject = _get_student_subject_or_404(subject_code)

    task = next(
        (
            task
            for task in subject.get("tasks", [])
            if task["id"] == task_id
        ),
        None,
    )

    if task is None:
        raise Http404("Task not found")

    return render(
        request,
        "subjects/task_detail_student.html",
        {
            "page_title": "Task Details",
            "subject": subject,
            "task": task,
        },
    )


# ==========================================================
# TEACHER SUBJECT VIEWS
# ==========================================================

def teacher_subject_list(request):
    search_query = request.GET.get("q", "").strip()
    selected_term = request.GET.get("term", "").strip()

    subjects = TEACHER_SUBJECTS.copy()

    if search_query:
        query = search_query.casefold()

        subjects = [
            subject
            for subject in subjects
            if query in subject["name"].casefold()
            or query in subject["code"].casefold()
            or any(
                query in section["name"].casefold()
                for section in subject["sections"]
            )
        ]

    if selected_term:
        subjects = [
            subject
            for subject in subjects
            if subject["term"] == selected_term
        ]

    terms = sorted({
        subject["term"]
        for subject in TEACHER_SUBJECTS
    })

    context = {
        "page_title": "My Subjects",
        "subjects": subjects,
        "terms": terms,
        "search_query": search_query,
        "selected_term": selected_term,
    }

    return render(
        request,
        "subjects/subjects_teacher.html",
        context,
    )


def teacher_subject_overview(request, subject_code):
    subject = _get_teacher_subject_or_404(subject_code)

    context = {
        "page_title": f"{subject['name']} Overview",
        "subject": subject,
    }

    return render(
        request,
        "subjects/subjects_overview_teacher.html",
        context,
    )