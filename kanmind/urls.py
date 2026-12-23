"""
Main URL configuration for the Kanmind project.

Routes administrative paths and domain application API endpoints:
- /admin/ -> Django Admin interface
- /api/   -> auth_app, board_app, task_app, comment_app
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('auth_app.api.urls')),
    path('api/', include('board_app.api.urls')),
    path('api/', include('task_app.api.urls')),
    path('api/', include('comment_app.api.urls')),
]
