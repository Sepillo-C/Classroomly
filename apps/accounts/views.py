from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render


class ClassroomlyLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True


class ClassroomlyLogoutView(LogoutView):
    pass


def register_view(request):
    return render(request, 'accounts/register.html')