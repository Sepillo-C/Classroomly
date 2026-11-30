from django.contrib import admin

from .models import Subject, Task, Enrollment


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "teacher",
        "term",
        "created_at",
    )

    search_fields = (
        "name",
        "code",
        "teacher__username",
    )

    list_filter = (
        "term",
        "created_at",
    )

    readonly_fields = (
        "code",
        "created_at",
    )


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "subject",
        "status",
        "due_date",
        "created_at",
    )

    search_fields = (
        "title",
        "subject__name",
        "subject__code",
    )

    list_filter = (
        "status",
        "created_at",
    )


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "subject",
        "enrolled_at",
    )

    search_fields = (
        "student__username",
        "subject__name",
        "subject__code",
    )

    list_filter = (
        "enrolled_at",
    )