"""
URL configuration for classroomly project.
"""

from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('apps.accounts.urls')),

    path('dashboard/', include('apps.dashboard.urls')),
    path('subjects/', include('apps.subjects.urls')),
    path('announcements/', include('apps.announcements.urls')),
    path('sections/', include('apps.sections.urls')),
    path('settings/', include('apps.settings.urls')),
]


# ==========================================================
# MEDIA FILES (DEVELOPMENT ONLY)
# ==========================================================

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )