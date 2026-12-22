from django.contrib.auth import authenticate
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.db import IntegrityError

@api_view(['POST'])
@permission_classes([AllowAny])
def registration_view(request):
    data = request.data
    fullname = data.get('fullname')
    email = data.get('email')
    password = data.get('password')
    repeated_password = data.get('repeated_password')

    if not fullname or not email or not password or not repeated_password:
        return Response({"error": "Alle Felder müssen ausgefüllt sein."}, status=400)

    if password != repeated_password:
        return Response({"error": "Passwörter stimmen nicht überein."}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({"error": "Ein Benutzer mit dieser E-Mail existiert bereits."}, status=400)

    try:
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=fullname
        )
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            "token": token.key,
            "fullname": user.first_name,
            "email": user.email,
            "user_id": user.id
        }, status=201)
    except IntegrityError:
        return Response({"error": "Fehler beim Erstellen des Benutzers."}, status=400)
    except Exception as e:
        return Response({"error": "Interner Serverfehler."}, status=500)

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    data = request.data
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return Response({"error": "E-Mail und Passwort müssen angegeben werden."}, status=400)

    user = authenticate(username=email, password=password)

    if user is not None:
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            "token": token.key,
            "fullname": user.first_name,
            "email": user.email,
            "user_id": user.id
        }, status=200)
    else:
        return Response({"error": "Ungültige Anmeldedaten."}, status=401)

@api_view(['GET'])
def email_check_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert. Der Benutzer muss eingeloggt sein."}, status=401)

    email = request.query_params.get('email')
    if not email:
        return Response({"error": "Ungültige Anfrage. E-Mail-Adresse fehlt."}, status=400)

    try:
        user = User.objects.get(email=email)
        return Response({
            "id": user.id,
            "email": user.email,
            "fullname": user.first_name
        }, status=200)
    except User.DoesNotExist:
        return Response({"error": "Email nicht gefunden."}, status=404)

