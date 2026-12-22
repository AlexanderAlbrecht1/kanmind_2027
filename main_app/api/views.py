from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import BoardListSerializer, UserSerializer, TaskSerializer
from main_app.models import Board, Task
from django.contrib.auth.models import User

@api_view(['GET', 'POST'])
def boards_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert. Der Benutzer muss eingeloggt sein."}, status=401)

    if request.method == 'GET':
        user_id = request.user.id
        # Hole alle Boards, bei denen der User Owner oder Mitglied ist
        boards = [b for b in Board.objects.all() if b.owner_id == user_id or user_id in b.members]
        serializer = BoardListSerializer(boards, many=True)
        # Gemäß Spezifikation wird hier direkt die Liste zurückgegeben, nicht als {"boards": [...]}
        return Response(serializer.data, status=200)

    if request.method == 'POST':
        data = request.data
        title = data.get('title')
        members = data.get('members', [])
        
        # Sicherstellen, dass der Owner immer auch in der members-Liste ist
        if request.user.id not in members:
            members.append(request.user.id)
            
        board = Board.objects.create(
            title=title,
            owner_id=request.user.id,
            members=members,
            member_count=len(set(members)) # Eindeutige Mitglieder zählen
        )
        
        serializer = BoardListSerializer(board)
        return Response(serializer.data, status=201)

@api_view(['GET', 'PATCH', 'DELETE'])
def single_board_view(request, board_id):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)

    try:
        board = Board.objects.get(id=board_id)
    except Board.DoesNotExist:
        return Response({"error": "Board nicht gefunden."}, status=404)

    is_owner = board.owner_id == request.user.id
    is_member = request.user.id in board.members

    if not is_owner and not is_member:
        return Response({"error": "Verboten. Der Benutzer muss entweder Mitglied oder Eigentümer sein."}, status=403)

    if request.method == 'GET':
        # 1. Members auflösen
        members_users = User.objects.filter(id__in=board.members)
        members_data = UserSerializer(members_users, many=True).data
        
        # 2. Tasks abrufen
        tasks = Task.objects.filter(board=board.id)
        tasks_data = TaskSerializer(tasks, many=True).data
        
        return Response({
            "id": board.id,
            "title": board.title,
            "owner_id": board.owner_id,
            "members": members_data,
            "tasks": tasks_data
        }, status=200)

    if request.method == 'PATCH':
        data = request.data
        if 'title' in data:
            board.title = data['title']
        if 'members' in data:
            board.members = data['members']
            board.member_count = len(set(board.members))
        board.save()
        
        # Owner- und Member-Daten für die Response zusammenbauen
        try:
            owner = User.objects.get(id=board.owner_id)
            owner_data = UserSerializer(owner).data
        except User.DoesNotExist:
            owner_data = None
            
        members_users = User.objects.filter(id__in=board.members)
        members_data = UserSerializer(members_users, many=True).data
        
        return Response({
            "id": board.id,
            "title": board.title,
            "owner_data": owner_data,
            "members_data": members_data
        }, status=200)

    if request.method == 'DELETE':
        if not is_owner:
            return Response({"error": "Verboten. Nur der Eigentümer kann löschen."}, status=403)
            
        # Manuelles Löschen der assoziierten Tasks erforderlich
        Task.objects.filter(board=board.id).delete()
        board.delete()
        
        return Response(None, status=204)
