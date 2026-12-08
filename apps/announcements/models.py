
from django.conf import settings
from django.db import models


class SectionAnnouncement(models.Model):
    section = models.ForeignKey(
        "sections.Section",
        on_delete=models.CASCADE,
        related_name="announcements",
    )

    title = models.CharField(max_length=150)
    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class SectionAnnouncementRead(models.Model):
    announcement = models.ForeignKey(
        SectionAnnouncement,
        on_delete=models.CASCADE,
        related_name="read_records",
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="read_section_announcements",
    )

    read_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["announcement", "student"],
                name="unique_section_announcement_read",
            )
        ]

    def __str__(self):
        return f"{self.student} read {self.announcement}"


class SubjectAnnouncement(models.Model):
    subject = models.ForeignKey(
        "subjects.Subject",
        on_delete=models.CASCADE,
        related_name="announcements",
    )

    title = models.CharField(max_length=150)
    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject.name} - {self.title}"
