from django.urls import path
from .views import (
    ClassroomlyLoginView,
    ClassroomlyLogoutView,
    register_view,
)

app_name = 'accounts'

urlpatterns = [
    path('', ClassroomlyLoginView.as_view(), name='accounts_home'),
    path('login/', ClassroomlyLoginView.as_view(), name='login'),
    path('register/', register_view, name='register'),
    path('logout/', ClassroomlyLogoutView.as_view(), name='logout'),
]

