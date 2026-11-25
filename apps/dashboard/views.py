from django.shortcuts import render


def home(request):
    return render(request, 'dashboard/student_dashboard.html')