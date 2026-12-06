import re

from django import forms

from .models import (
    Subject,
    Task,
    Submission,
    SubjectSchedule,
    SubjectMaterial,
)


# ==========================================================
# MULTIPLE FILE UPLOAD
# ==========================================================

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []

        if isinstance(data, (list, tuple)):
            return [
                super(MultipleFileField, self).clean(file, initial)
                for file in data
            ]

        return [
            super(MultipleFileField, self).clean(data, initial)
        ]


# ==========================================================
# FILE VALIDATION
# ==========================================================

def validate_uploaded_files(uploaded_files):
    allowed_extensions = {
        "pdf", "doc", "docx",
        "ppt", "pptx",
        "xls", "xlsx",
        "txt",
        "jpg", "jpeg", "png", "gif", "webp",
        "zip",
    }

    max_size = 10 * 1024 * 1024

    for uploaded_file in uploaded_files:
        extension = uploaded_file.name.rsplit(".", 1)[-1].lower()

        if extension not in allowed_extensions:
            raise forms.ValidationError(
                f"{uploaded_file.name} is not an allowed file type."
            )

        if uploaded_file.size > max_size:
            raise forms.ValidationError(
                f"{uploaded_file.name} exceeds the 10 MB file limit."
            )

    return uploaded_files


# ==========================================================
# SUBJECT FORM
# ==========================================================

class SubjectForm(forms.ModelForm):

    def __init__(self, *args, teacher=None, **kwargs):
        self.teacher = teacher
        super().__init__(*args, **kwargs)

    class Meta:
        model = Subject
        fields = [
            "name",
            "term",
            "description",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Enter subject name",
                "maxlength": 150,
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "term": forms.TextInput(attrs={
                "placeholder": "e.g. 2026-27",
                "maxlength": 30,
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "description": forms.Textarea(attrs={
                "placeholder": "Describe this subject...",
                "rows": 4,
                "class": "w-full px-[12px] py-[10px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none resize-none focus:border-[#2864F0]",
            }),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError(
                "Subject name is required."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9 .&()'-]*",
            name,
        ):
            raise forms.ValidationError(
                "Special characters are not allowed. "
                "Please enter a valid subject name."
            )

        return name

    def clean_term(self):
        term = self.cleaned_data["term"].strip()

        if not term:
            raise forms.ValidationError(
                "Academic term is required."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9 -]*",
            term,
        ):
            raise forms.ValidationError(
                "Only letters, numbers, spaces, and hyphens are allowed."
            )

        return term

    def clean_description(self):
        description = self.cleaned_data["description"].strip()

        if not re.fullmatch(
            r"[A-Za-z0-9\s.,!?;:'\"()&/@#%+-]*",
            description,
        ):
            raise forms.ValidationError(
                "Some characters are not allowed. "
                "Please use valid text and punctuation."
            )

        return description


# ==========================================================
# TEACHER TASK FORM
# ==========================================================

class TaskForm(forms.ModelForm):

    attachments = MultipleFileField(
        required=False,
        widget=MultipleFileInput(attrs={
            "id": "task-attachments",
            "data-preview": "task-file-list",
            "multiple": True,
            "accept": (
                ".pdf,.doc,.docx,.ppt,.pptx,"
                ".xls,.xlsx,.txt,"
                ".jpg,.jpeg,.png,.gif,.webp,.zip"
            ),
            "class": "hidden",
        }),
    )

    class Meta:
        model = Task
        fields = [
            "title",
            "instructions",
            "due_date",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter task title",
                "maxlength": 200,
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "instructions": forms.Textarea(attrs={
                "placeholder": "Write the task instructions...",
                "rows": 4,
                "class": "w-full px-[12px] py-[10px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none resize-none focus:border-[#2864F0]",
            }),
            "due_date": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={
                    "type": "datetime-local",
                    "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
                },
            ),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError(
                "Task title is required."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9 .,&()'!?-]*",
            title,
        ):
            raise forms.ValidationError(
                "Special characters are not allowed. "
                "Please enter a valid task title."
            )

        return title

    def clean_instructions(self):
        instructions = self.cleaned_data["instructions"].strip()

        if not re.fullmatch(
            r"[A-Za-z0-9\s.,!?;:'\"()&/@#%+-]*",
            instructions,
        ):
            raise forms.ValidationError(
                "Some characters are not allowed. "
                "Please use valid text and punctuation."
            )

        return instructions

    def clean_attachments(self):
        uploaded_files = self.cleaned_data.get(
            "attachments",
            [],
        )

        return validate_uploaded_files(uploaded_files)


# ==========================================================
# SUBJECT MATERIAL FORM
# ==========================================================

class SubjectMaterialForm(forms.ModelForm):

    files = MultipleFileField(
        required=True,
        widget=MultipleFileInput(attrs={
            "id": "subject-material-files",
            "multiple": True,
            "accept": (
                ".pdf,.doc,.docx,.ppt,.pptx,"
                ".xls,.xlsx,.txt,"
                ".jpg,.jpeg,.png,.gif,.webp,.zip"
            ),
            "class": "hidden",
        }),
    )

    class Meta:
        model = SubjectMaterial
        fields = []

    def clean_files(self):
        uploaded_files = self.cleaned_data.get(
            "files",
            [],
        )

        return validate_uploaded_files(uploaded_files)


# ==========================================================
# STUDENT TASK SUBMISSION FORM
# ==========================================================

class SubmissionForm(forms.ModelForm):

    files = MultipleFileField(
        required=False,
        widget=MultipleFileInput(attrs={
            "id": "submission-files",
            "data-preview": "submission-file-list",
            "multiple": True,
            "class": "hidden",
            "accept": (
                ".pdf,.doc,.docx,.ppt,.pptx,"
                ".xls,.xlsx,.txt,"
                ".jpg,.jpeg,.png,.gif,.webp,.zip"
            ),
        }),
    )

    class Meta:
        model = Submission
        fields = ["comment"]

        widgets = {
            "comment": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Add a comment about your submission (optional)...",
                "class": (
                    "w-full rounded-lg border border-slate-200 "
                    "px-4 py-3 text-sm text-slate-700 "
                    "outline-none transition focus:border-blue-500 "
                    "focus:ring-2 focus:ring-blue-100"
                ),
            }),
        }

    def clean_files(self):
        uploaded_files = self.cleaned_data.get(
            "files",
            [],
        )

        return validate_uploaded_files(uploaded_files)


# ==========================================================
# SUBJECT SCHEDULE FORM
# ==========================================================

class SubjectScheduleForm(forms.ModelForm):

    class Meta:
        model = SubjectSchedule
        fields = [
            "day_of_week",
            "start_time",
            "end_time",
            "room",
        ]

        widgets = {
            "day_of_week": forms.Select(attrs={
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "start_time": forms.TimeInput(
                format="%H:%M",
                attrs={
                    "type": "time",
                    "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
                },
            ),
            "end_time": forms.TimeInput(
                format="%H:%M",
                attrs={
                    "type": "time",
                    "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
                },
            ),
            "room": forms.TextInput(attrs={
                "placeholder": "e.g. Room 201 (optional)",
                "maxlength": 100,
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and end_time and end_time <= start_time:
            self.add_error(
                "end_time",
                "End time must be later than start time."
            )

        return cleaned_data