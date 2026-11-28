from django.conf import settings
from django.db import models


class Subject(models.Model):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teaching_subjects",
    )

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30)
    term = models.CharField(max_length=30)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "code"],
                name="unique_subject_code_per_teacher",
            )
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"
