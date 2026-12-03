from django.contrib import admin

from .models import SectionAnnouncement


@admin.register(SectionAnnouncement)
class SectionAnnouncementAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "section",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "section",
        "created_at",
    )

    search_fields = (
        "title",
        "message",
        "section__name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)