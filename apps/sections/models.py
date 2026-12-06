import secrets
import string
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


# ==========================================================
# SECTION ENROLLMENT CODE
# ==========================================================

def generate_section_code():
    characters = string.ascii_uppercase + string.digits

    while True:
        code = "CL-" + "".join(
            secrets.choice(characters) for _ in range(6)
        )

        if not Section.objects.filter(enrollment_code=code).exists():
            return code


# ==========================================================
# SCHOOL YEAR
# ==========================================================

class SchoolYear(models.Model):
    name = models.CharField(max_length=9, unique=True)
    is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ["-name"]
        constraints = [
            models.UniqueConstraint(
                fields=["is_active"],
                condition=Q(is_active=True),
                name="one_active_school_year"
            )
        ]

    def clean(self):
        super().clean()

        if not re.fullmatch(r"\d{4}-\d{4}", self.name or ""):
            raise ValidationError({
                "name": "Enter a school year in this format: 2026-2028."
            })

        start_year, end_year = map(int, self.name.split("-"))

        if end_year <= start_year:
            raise ValidationError({
                "name": "The ending year must be later than the starting year."
            })

    def save(self, *args, **kwargs):
        self.name = self.name.strip()
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ==========================================================
# SECTION
# ==========================================================

class Section(models.Model):
    GRADE_LEVEL_CHOICES = [
        ("7", "Grade 7"),
        ("8", "Grade 8"),
        ("9", "Grade 9"),
        ("10", "Grade 10"),
        ("11", "Grade 11"),
        ("12", "Grade 12"),
    ]

    name = models.CharField(max_length=50)
    grade_level = models.CharField(max_length=2, choices=GRADE_LEVEL_CHOICES)

    school_year = models.ForeignKey(
        SchoolYear,
        on_delete=models.PROTECT,
        related_name="sections",
        null=True,
        blank=True
    )

    adviser = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="advisory_sections",
        null=True,
        blank=True
    )

    enrollment_code = models.CharField(
        max_length=9,
        unique=True,
        default=generate_section_code,
        editable=False
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["grade_level", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "grade_level", "school_year"],
                name="unique_section_per_school_year"
            ),
            models.UniqueConstraint(
                fields=["adviser", "school_year"],
                condition=Q(adviser__isnull=False),
                name="one_advisory_section_per_teacher_per_year"
            ),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            original_code = (
                Section.objects
                .filter(pk=self.pk)
                .values_list("enrollment_code", flat=True)
                .first()
            )

            if original_code:
                self.enrollment_code = original_code

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_grade_level_display()} - {self.name}"


# ==========================================================
# SECTION ENROLLMENT
# ==========================================================

class SectionEnrollment(models.Model):

    MAX_REPRESENTATIVES = 5

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="section_enrollments"
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    school_year = models.ForeignKey(
        SchoolYear,
        on_delete=models.PROTECT,
        related_name="student_enrollments"
    )

    # SECTION REPRESENTATIVE
    is_representative = models.BooleanField(default=False)

    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-enrolled_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["student", "school_year"],
                name="one_section_per_student_per_school_year"
            ),
        ]

    def clean(self):
        super().clean()

        # SCHOOL YEAR VALIDATION
        if self.section_id and self.school_year_id:
            if self.section.school_year_id != self.school_year_id:
                raise ValidationError({
                    "school_year": (
                        "The selected school year must match "
                        "the section's school year."
                    )
                })

        # REPRESENTATIVE LIMIT VALIDATION
        if self.is_representative and self.section_id:

            representatives = SectionEnrollment.objects.filter(
                section_id=self.section_id,
                is_representative=True
            )

            if self.pk:
                representatives = representatives.exclude(pk=self.pk)

            if representatives.count() >= self.MAX_REPRESENTATIVES:
                raise ValidationError({
                    "is_representative": (
                        "This section already has the maximum of "
                        f"{self.MAX_REPRESENTATIVES} representatives."
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} - {self.section}"


# ==========================================================
# CLASS SCHEDULE
# ==========================================================

class ClassSchedule(models.Model):
    DAY_CHOICES = [
        ("monday", "Monday"),
        ("tuesday", "Tuesday"),
        ("wednesday", "Wednesday"),
        ("thursday", "Thursday"),
        ("friday", "Friday"),
        ("saturday", "Saturday"),
        ("sunday", "Sunday"),
    ]

    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name="class_schedules"
    )

    subject = models.CharField(max_length=100)
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["day", "start_time"]

    def clean(self):
        super().clean()

        if (
            self.start_time
            and self.end_time
            and self.end_time <= self.start_time
        ):
            raise ValidationError({
                "end_time": "The end time must be later than the starting time."
            })

    def __str__(self):
        return f"{self.subject} - {self.get_day_display()}"


# ==========================================================
# IMPORTANT DATES
# ==========================================================

class ImportantDate(models.Model):
    CATEGORY_CHOICES = [
        ("examination", "Examination"),
        ("deadline", "Deadline"),
        ("activity", "Activity"),
        ("school_event", "School Event"),
        ("other", "Other"),
    ]

    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name="important_dates"
    )

    title = models.CharField(max_length=150)
    date = models.DateField()

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "title"]

    def __str__(self):
        return self.title