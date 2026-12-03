from django import forms

from .models import SectionAnnouncement, SubjectAnnouncement


class AnnouncementForm(forms.ModelForm):

    class Meta:
        model = SectionAnnouncement
        fields = [
            "title",
            "message",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter announcement title",
                "maxlength": "150",
                "class": (
                    "w-full px-4 py-3 rounded-lg border border-[#E2E8F0] "
                    "text-sm text-[#1E293B] outline-none "
                    "focus:border-[#2864F0] focus:ring-2 "
                    "focus:ring-[#2864F0]/10"
                ),
            }),
            "message": forms.Textarea(attrs={
                "placeholder": "Write your announcement here...",
                "rows": 5,
                "class": (
                    "w-full px-4 py-3 rounded-lg border border-[#E2E8F0] "
                    "text-sm text-[#1E293B] outline-none resize-y "
                    "focus:border-[#2864F0] focus:ring-2 "
                    "focus:ring-[#2864F0]/10"
                ),
            }),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError(
                "Announcement title is required."
            )

        return title

    def clean_message(self):
        message = self.cleaned_data["message"].strip()

        if not message:
            raise forms.ValidationError(
                "Announcement message is required."
            )

        return message


class SubjectAnnouncementForm(forms.ModelForm):

    class Meta:
        model = SubjectAnnouncement
        fields = [
            "title",
            "message",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter announcement title",
                "maxlength": "150",
                "class": (
                    "w-full px-4 py-3 rounded-lg border border-[#E2E8F0] "
                    "text-sm text-[#1E293B] outline-none "
                    "focus:border-[#2864F0] focus:ring-2 "
                    "focus:ring-[#2864F0]/10"
                ),
            }),
            "message": forms.Textarea(attrs={
                "placeholder": "Write your announcement here...",
                "rows": 5,
                "class": (
                    "w-full px-4 py-3 rounded-lg border border-[#E2E8F0] "
                    "text-sm text-[#1E293B] outline-none resize-y "
                    "focus:border-[#2864F0] focus:ring-2 "
                    "focus:ring-[#2864F0]/10"
                ),
            }),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError(
                "Announcement title is required."
            )

        return title

    def clean_message(self):
        message = self.cleaned_data["message"].strip()

        if not message:
            raise forms.ValidationError(
                "Announcement message is required."
            )

        return message