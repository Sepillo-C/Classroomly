from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Profile


class RegisterForm(forms.Form):

    full_name = forms.CharField(
        max_length=150,
        error_messages={
            'required': 'Please enter your full name.'
        }
    )

    email = forms.EmailField(
        error_messages={
            'required': 'Please enter your email address.',
            'invalid': 'Please enter a valid email address.'
        }
    )

    role = forms.ChoiceField(
        choices=Profile.ROLE_CHOICES,
        error_messages={
            'required': 'Please select an account type.',
            'invalid_choice': 'Please select a valid account type.'
        }
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        error_messages={
            'required': 'Please enter a password.'
        }
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        error_messages={
            'required': 'Please confirm your password.'
        }
    )

    agree_terms = forms.BooleanField(
        error_messages={
            'required': 'You must agree to the Terms of Service and Privacy Policy.'
        }
    )

    def clean_full_name(self):
        full_name = self.cleaned_data['full_name'].strip()

        if not full_name:
            raise forms.ValidationError('Please enter your full name.')

        return full_name

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email already exists.'
            )

        return email

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error(
                'confirm_password',
                'The passwords do not match.'
            )

        if password:
            try:
                validate_password(password)
            except ValidationError as error:
                self.add_error('password', error)

        return cleaned_data

    def save(self):
        full_name = self.cleaned_data['full_name']
        name_parts = full_name.split(maxsplit=1)

        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        email = self.cleaned_data['email']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=self.cleaned_data['password'],
            first_name=first_name,
            last_name=last_name
        )

        Profile.objects.create(
            user=user,
            role=self.cleaned_data['role']
        )

        return user