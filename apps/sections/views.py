from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404

from .models import Section, SectionAnnouncement
from .forms import SectionForm, AnnouncementForm


def teacher_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, "profile"):
            raise PermissionDenied

        if request.user.profile.role != "teacher":
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper


@login_required
@teacher_required
def teacher_sections(request):

    section = (
        Section.objects
        .filter(adviser=request.user)
        .select_related("school_year")
        .first()
    )

    announcements = (
        SectionAnnouncement.objects.filter(section=section)
        if section else SectionAnnouncement.objects.none()
    )

    form = SectionForm()
    edit_form = SectionForm(instance=section) if section else None

    announcement_form = AnnouncementForm()
    edit_announcement_form = None

    edit_modal_open = False
    announcement_modal_open = False
    edit_announcement_modal_open = False

    if request.method == "POST":

        action = request.POST.get("action")

        # ==========================================
        # CREATE ADVISORY SECTION
        # ==========================================

        if action == "create":

            if section:
                messages.error(
                    request,
                    "You already have an advisory class assigned."
                )
                return redirect("sections:teacher_sections")

            form = SectionForm(request.POST)

            if form.is_valid():
                new_section = form.save(commit=False)
                new_section.adviser = request.user

                try:
                    new_section.save()

                    messages.success(
                        request,
                        "Your advisory class has been created successfully."
                    )

                    return redirect("sections:teacher_sections")

                except IntegrityError:
                    messages.error(
                        request,
                        "An advisory class with these details already exists."
                    )

        # ==========================================
        # EDIT ADVISORY SECTION
        # ==========================================

        elif action == "edit" and section:

            edit_form = SectionForm(
                request.POST,
                instance=section
            )

            if edit_form.is_valid():

                updated_section = edit_form.save(commit=False)
                updated_section.adviser = request.user

                try:
                    updated_section.save()

                    messages.success(
                        request,
                        "Your advisory class has been updated successfully."
                    )

                    return redirect("sections:teacher_sections")

                except IntegrityError:
                    messages.error(
                        request,
                        "An advisory class with these details already exists."
                    )

            edit_modal_open = True

        # ==========================================
        # DELETE ADVISORY SECTION
        # ==========================================

        elif action == "delete" and section:

            try:
                section.delete()

                messages.success(
                    request,
                    "Your advisory class has been deleted successfully."
                )

            except ProtectedError:
                messages.error(
                    request,
                    "This advisory class cannot be deleted because it "
                    "still has related records, such as student enrollments."
                )

            return redirect("sections:teacher_sections")

        # ==========================================
        # CREATE ANNOUNCEMENT
        # ==========================================

        elif action == "post_announcement" and section:

            announcement_form = AnnouncementForm(request.POST)

            if announcement_form.is_valid():

                announcement = announcement_form.save(commit=False)
                announcement.section = section
                announcement.save()

                messages.success(
                    request,
                    "Your announcement has been posted successfully."
                )

                return redirect("sections:teacher_sections")

            announcement_modal_open = True

        # ==========================================
        # EDIT ANNOUNCEMENT
        # ==========================================

        elif action == "edit_announcement" and section:

            announcement_id = request.POST.get("announcement_id")

            announcement = get_object_or_404(
                SectionAnnouncement,
                pk=announcement_id,
                section=section
            )

            edit_announcement_form = AnnouncementForm(
                request.POST,
                instance=announcement
            )

            if edit_announcement_form.is_valid():

                edit_announcement_form.save()

                messages.success(
                    request,
                    "Your announcement has been updated successfully."
                )

                return redirect("sections:teacher_sections")

            edit_announcement_modal_open = True

        # ==========================================
        # DELETE ANNOUNCEMENT
        # ==========================================

        elif action == "delete_announcement" and section:

            announcement_id = request.POST.get("announcement_id")

            announcement = get_object_or_404(
                SectionAnnouncement,
                pk=announcement_id,
                section=section
            )

            announcement.delete()

            messages.success(
                request,
                "Your announcement has been deleted successfully."
            )

            return redirect("sections:teacher_sections")

    # Preserve the announcement being edited if validation fails.
    editing_announcement = None

    if edit_announcement_modal_open:
        editing_announcement = get_object_or_404(
            SectionAnnouncement,
            pk=request.POST.get("announcement_id"),
            section=section
        )

    return render(
        request,
        "sections/sections_teacher.html",
        {
            "section": section,
            "form": form,
            "edit_form": edit_form,
            "edit_modal_open": edit_modal_open,

            "announcements": announcements,
            "announcement_form": announcement_form,
            "announcement_modal_open": announcement_modal_open,

            "editing_announcement": editing_announcement,
            "edit_announcement_form": edit_announcement_form,
            "edit_announcement_modal_open": edit_announcement_modal_open,
        }
    )