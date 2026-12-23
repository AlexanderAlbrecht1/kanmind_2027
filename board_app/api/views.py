from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.models import User
from board_app.models import Board
from board_app.api.serializers import BoardListSerializer, UserSerializer
from board_app.api.utils import get_board_for_user
from task_app.models import Task
from task_app.api.serializers import TaskSerializer


def update_board_counters(board_id):
    """
    Updates the aggregate task counters on a board (ticket count, to-do count,
    and high-priority count) based on existing tasks in the database.
    """
    try:
        board = Board.objects.get(id=board_id)
        tasks = Task.objects.filter(board=board.id)
        board.ticket_count = tasks.count()
        board.tasks_to_do_count = tasks.filter(status='to-do').count()
        board.tasks_high_prio_count = tasks.filter(priority='high').count()
        board.save()
    except Board.DoesNotExist:
        pass


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def boards_view(request):
    """
    GET: Returns all boards where the authenticated user is either owner or member.
    POST: Creates a new board with title and member IDs.
          Validates that the member list contains integers only.
    """
    if request.method == 'GET':
        user_id = request.user.id
        boards = [b for b in Board.objects.all() if b.owner_id == user_id or user_id in b.members]
        serializer = BoardListSerializer(boards, many=True)
        return Response(serializer.data, status=200)

    if request.method == 'POST':
        data = request.data
        title = data.get('title')
        members = data.get('members')
        if members is None:
            members = []

        if not isinstance(members, list) or not all(isinstance(m, int) and not isinstance(m, bool) for m in members):
            return Response({"error": "Nur Ganzzahlen sind erlaubt."}, status=400)

        if request.user.id not in members:
            members.append(request.user.id)

        board = Board.objects.create(
            title=title,
            owner_id=request.user.id,
            members=members,
            member_count=len(set(members))
        )

        serializer = BoardListSerializer(board)
        return Response(serializer.data, status=201)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def single_board_view(request, board_id):
    """
    GET: Returns detailed board data including serialized members and tasks.
    PATCH: Updates title and/or members of the board (validates integer-only members).
    DELETE: Deletes the board and all associated tasks (restricted to board owner).
    """
    board = get_board_for_user(
        board_id,
        request.user,
        not_member_message="Verboten. Der Benutzer muss entweder Mitglied oder Eigentümer sein."
    )
    is_owner = board.owner_id == request.user.id

    if request.method == 'GET':
        members_users = User.objects.filter(id__in=board.members)
        members_data = UserSerializer(members_users, many=True).data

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
            members = data['members']
            if not isinstance(members, list) or not all(isinstance(m, int) and not isinstance(m, bool) for m in members):
                return Response({"error": "Nur Ganzzahlen sind erlaubt."}, status=400)
            board.members = members
            board.member_count = len(set(board.members))
        board.save()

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

        Task.objects.filter(board=board.id).delete()
        board.delete()

        return Response(None, status=204)
