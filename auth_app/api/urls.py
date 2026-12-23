"""
URL routing for authentication and user management endpoints:
- /api/registration/
- /api/login/
- /api/email-check/
"""
from django.urls import path
from .views import registration_view, login_view, email_check_view

urlpatterns = [
    path('registration/', registration_view, name='registration'),
    path('login/', login_view, name='login'),
    path('email-check/', email_check_view, name='email-check'),
]
