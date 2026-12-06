import secrets
import string

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


# ==========================================================
# SUBJECT CODE GENERATOR
# ==========================================================

def generate_subject_code(name):
    prefix = "".join(
        char for char in name.upper() if char.isalnum()
    )[:4] or "SUBJ"

    characters = string.ascii_uppercase + string.digits

    while True:
        suffix = "".join(secrets.choice(characters) for _ in range(6))
        code = f"{prefix}-{suffix}"

        if not Subject.objects.filter(code=code).exists():
            return code


# ==========================================================
# SUBJECT
# ==========================================================

class Subject(models.Model):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teaching_subjects",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, unique=True, editable=False)
    term = models.CharField(max_length=30)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = generate_subject_code(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} - {self.name}"


# ==========================================================
# ENROLLMENT
# ==========================================================

class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subject_enrollments",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-enrolled_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "subject"],
                name="unique_student_subject_enrollment",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.subject}"


# ==========================================================
# TASK
# ==========================================================

class Task(models.Model):

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    title = models.CharField(max_length=200)
    instructions = models.TextField(blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PUBLISHED,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


# ==========================================================
# TASK ATTACHMENTS (TEACHER UPLOADS)
# ==========================================================

class TaskAttachment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    file = models.FileField(
        upload_to="task_attachments/%Y/%m/%d/",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name


# ==========================================================
# SUBJECT MATERIALS (TEACHER UPLOADS)
# ==========================================================

class SubjectMaterial(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="materials",
    )
    title = models.CharField(
        max_length=200,
        blank=True,
    )
    file = models.FileField(
        upload_to="subject_materials/%Y/%m/%d/",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title or self.file.name


# ==========================================================
# STUDENT SUBMISSIONS
# ==========================================================

class Submission(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="task_submissions",
    )
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="submissions",
    )
    comment = models.TextField(blank=True)

    # TEACHER GRADING
    points = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )
    feedback = models.TextField(blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "task"],
                name="unique_student_task_submission",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(points__isnull=True)
                    | models.Q(points__gte=0, points__lte=100)
                ),
                name="submission_points_between_0_and_100",
            ),
        ]

    def __str__(self):
        return f"{self.student} - {self.task.title}"


# ==========================================================
# SUBMISSION FILES
# ==========================================================

class SubmissionFile(models.Model):
    submission = models.ForeignKey(
        Submission,
        on_delete=models.CASCADE,
        related_name="files",
    )
    file = models.FileField(
        upload_to="submissions/%Y/%m/%d/",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name


# ==========================================================
# SUBJECT SCHEDULE
# ==========================================================

class SubjectSchedule(models.Model):

    class DayOfWeek(models.TextChoices):
        MONDAY = "monday", "Monday"
        TUESDAY = "tuesday", "Tuesday"
        WEDNESDAY = "wednesday", "Wednesday"
        THURSDAY = "thursday", "Thursday"
        FRIDAY = "friday", "Friday"
        SATURDAY = "saturday", "Saturday"
        SUNDAY = "sunday", "Sunday"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="schedules",
    )
    day_of_week = models.CharField(
        max_length=10,
        choices=DayOfWeek.choices,
    )
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return f"{self.subject.name} - {self.get_day_of_week_display()}"