
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import redirect, render

from apps.accounts.views import get_role_dashboard


@login_required
def settings_home(request):
    user = request.user

    if request.method == 'POST':

        form_type = request.POST.get('form_type')

        # UPDATE PROFILE
        if form_type == 'update_profile':
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            email = request.POST.get('email', '').strip()

            if not first_name or not last_name or not email:
                messages.error(
                    request,
                    'Please fill in all profile fields.'
                )
            elif user.__class__.objects.filter(
                email__iexact=email
            ).exclude(pk=user.pk).exists():
                messages.error(
                    request,
                    'This email address is already in use.'
                )
            else:
                user.first_name = first_name
                user.last_name = last_name
                user.email = email
                user.save()

                messages.success(
                    request,
                    'Your profile has been updated successfully.'
                )

            return redirect('settings:home')

        # CHANGE PASSWORD
        elif form_type == 'change_password':
            password_form = PasswordChangeForm(
                user,
                request.POST
            )

            if password_form.is_valid():
                updated_user = password_form.save()

                update_session_auth_hash(
                    request,
                    updated_user
                )

                messages.success(
                    request,
                    'Your password has been changed successfully.'
                )

                return redirect('settings:home')

            messages.error(
                request,
                'Please correct the errors in the password form.'
            )

    else:
        password_form = PasswordChangeForm(user)

    context = {
        'page_title': 'Settings',
        'user': user,
        'profile': user.profile,
        'password_form': password_form,
    }

    return render(
        request,
        'settings/settings.html',
        context
    )


@login_required
def settings_logout(request):
    return redirect('accounts:logout')
