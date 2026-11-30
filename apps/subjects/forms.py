import re

from django import forms
from .models import Subject, Task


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


class TaskForm(forms.ModelForm):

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