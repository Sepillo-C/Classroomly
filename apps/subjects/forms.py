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
            "code",
            "term",
            "description",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Enter subject name",
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "code": forms.TextInput(attrs={
                "placeholder": "e.g. MATH-10",
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "term": forms.TextInput(attrs={
                "placeholder": "e.g. 2026-27",
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "description": forms.Textarea(attrs={
                "placeholder": "Describe this subject...",
                "rows": 4,
                "class": "w-full px-[12px] py-[10px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none resize-none focus:border-[#2864F0]",
            }),
        }

    def clean_code(self):
        code = self.cleaned_data["code"].strip().upper()

        existing_subjects = Subject.objects.filter(
            teacher=self.teacher,
            code__iexact=code,
        )

        if self.instance.pk:
            existing_subjects = existing_subjects.exclude(
                pk=self.instance.pk
            )

        if existing_subjects.exists():
            raise forms.ValidationError(
                "You already have a subject with this code."
            )

        return code


class TaskForm(forms.ModelForm):

    class Meta:
        model = Task
        fields = [
            "title",
            "instructions",
            "due_date",
            "status",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter task title",
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "instructions": forms.Textarea(attrs={
                "placeholder": "Write the task instructions...",
                "rows": 4,
                "class": "w-full px-[12px] py-[10px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none resize-none focus:border-[#2864F0]",
            }),
            "due_date": forms.DateTimeInput(attrs={
                "type": "datetime-local",
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
            "status": forms.Select(attrs={
                "class": "w-full h-[42px] px-[12px] border border-[#E2E8F0] rounded-[8px] text-[13px] text-[#1E293B] outline-none focus:border-[#2864F0]",
            }),
        }