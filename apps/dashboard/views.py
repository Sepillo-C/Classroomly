from django.shortcuts import render


def dashboard(request):
    return render(request, 'dashboard/student_dashboard.html')

def teacher_dashboard(request):
    return render(request, 'dashboard/teacher_dashboard.html')