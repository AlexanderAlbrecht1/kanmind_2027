from django.apps import AppConfig


class AuthAppConfig(AppConfig):
    """
    Application configuration for auth_app.
    Manages user registration, authentication, and token generation.
    """
    name = 'auth_app'
