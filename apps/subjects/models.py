import secrets
import string

from django.conf import settings
from django.db import models


def generate_subject_code(name):
    prefix = "".join(
        character
        for character in name.upper()
        if character.isalnum()
    )[:4] or "SUBJ"

    characters = string.ascii_uppercase + string.digits

    while True:
        suffix = "".join(
            secrets.choice(characters)
            for _ in range(6)
        )

        code = f"{prefix}-{suffix}"

        if not Subject.objects.filter(code=code).exists():
            return code


class Subject(models.Model):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teaching_subjects",
    )

    name = models.CharField(max_length=150)
    code = models.CharField(
        max_length=30,
        unique=True,
        editable=False,
    )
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