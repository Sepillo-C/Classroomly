from datetime import date

from django import forms

from .models import ( Section, SchoolYear, SectionAnnouncement, SectionImportantDate, )


class SectionForm(forms.ModelForm):

    start_year = forms.ChoiceField(
        label="Starting Year",
        required=True,
        choices=[],
        widget=forms.Select(attrs={
            "class": "w-full",
        })
    )

    end_year = forms.ChoiceField(
        label="Ending Year",
        required=True,
        choices=[],
        widget=forms.Select(attrs={
            "class": "w-full",
        })
    )

    class Meta:
        model = Section
        fields = [
            "name",
            "grade_level",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "w-full",
                "placeholder": "e.g. Section A",
            }),
            "grade_level": forms.Select(attrs={
                "class": "w-full",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        current_year = date.today().year

        years = {
            str(year)
            for year in range(current_year, current_year + 11)
        }

        for school_year in SchoolYear.objects.all():
            start, end = school_year.name.split("-")
            years.add(start)
            years.add(end)

        year_choices = [("", "Select year")] + [
            (year, year)
            for year in sorted(years)
        ]

        self.fields["start_year"].choices = year_choices
        self.fields["end_year"].choices = year_choices

        if (
            self.instance
            and self.instance.pk
            and self.instance.school_year
        ):
            start, end = self.instance.school_year.name.split("-")

            self.fields["start_year"].initial = start
            self.fields["end_year"].initial = end

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError(
                "Section name is required."
            )

        return name

    def clean(self):
        cleaned_data = super().clean()

        start_year = cleaned_data.get("start_year")
        end_year = cleaned_data.get("end_year")

        if start_year and end_year:
            if int(end_year) <= int(start_year):
                raise forms.ValidationError(
                    "The ending year must be later than the starting year."
                )

        return cleaned_data

    def save(self, commit=True):
        section = super().save(commit=False)

        start_year = self.cleaned_data["start_year"]
        end_year = self.cleaned_data["end_year"]

        school_year_name = f"{start_year}-{end_year}"

        school_year, created = SchoolYear.objects.get_or_create(
            name=school_year_name
        )

        section.school_year = school_year

        if commit:
            section.save()
            self.save_m2m()

        return section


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

class SectionImportantDateForm(forms.ModelForm):

    class Meta:
        model = SectionImportantDate
        fields = [
            "title",
            "date",
            "category",
            "description",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter event title",
                "maxlength": "150",
            }),
            "date": forms.DateInput(attrs={
                "type": "date",
            }),
            "category": forms.Select(),
            "description": forms.Textarea(attrs={
                "placeholder": "Enter event description...",
                "rows": 4,
            }),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError(
                "Event title is required."
            )

        return title

    def clean_description(self):
        description = self.cleaned_data["description"].strip()

        if not description:
            raise forms.ValidationError(
                "Event description is required."
            )

        return description