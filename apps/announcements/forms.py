from django import forms

from .models import SectionAnnouncement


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
            }),
            "message": forms.Textarea(attrs={
                "placeholder": "Write your announcement here...",
                "rows": 5,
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