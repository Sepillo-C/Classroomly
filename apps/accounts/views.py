
from django.contrib.auth import login, get_user_model
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render, redirect
from django.urls import reverse

from .forms import RegisterForm


def get_role_dashboard(user):
    profile = getattr(user, 'profile', None)

    if profile and profile.role == 'teacher':
        return 'dashboard:teacher_dashboard'

    return 'dashboard:home'


class ClassroomlyLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        if self.request.method == 'POST':
            data = kwargs['data'].copy()

            email = data.get('username', '').strip()

            User = get_user_model()

            # Authenticate using email only
            matched_user = User.objects.filter(
                email__iexact=email
            ).first()

            if matched_user:
                data['username'] = matched_user.get_username()
            else:
                # Prevent username-based login fallback
                data['username'] = ''

            kwargs['data'] = data

        return kwargs

    def get_success_url(self):
        return reverse(get_role_dashboard(self.request.user))


class ClassroomlyLogoutView(LogoutView):
    pass


def register_view(request):

    if request.user.is_authenticated:
        return redirect(get_role_dashboard(request.user))

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect(get_role_dashboard(user))

    else:
        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )
