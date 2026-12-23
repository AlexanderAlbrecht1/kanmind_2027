from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from task_app.models import Task
from task_app.api.serializers import TaskSerializer
from task_app.api.utils import get_task_and_board_for_user
from board_app.api.views import update_board_counters
from board_app.api.utils import get_board_for_user
from comment_app.models import Comment


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def assigned_tasks_view(request):
    """
    Returns all tasks where the authenticated user is designated as the assignee.
    """
    tasks = Task.objects.filter(assignee_id=request.user.id)
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data, status=200)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reviewing_tasks_view(request):
    """
    Returns all tasks where the authenticated user is designated as the reviewer.
    """
    tasks = Task.objects.filter(reviewer_id=request.user.id)
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data, status=200)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def tasks_view(request):
    """
    Creates a new task on a board.

    Validates:
    - Board existence and user membership.
    - Valid status ('to-do', 'in-progress', 'review', 'done') and priority ('low', 'medium', 'high').
    - Assignee and reviewer belonging to board members.
    Updates board aggregate statistics upon successful creation.
    """
    data = request.data
    board = get_board_for_user(data.get('board'), request.user)

    status_val = data.get('status')
    priority_val = data.get('priority')

    if status_val not in ['to-do', 'in-progress', 'review', 'done'] or priority_val not in ['low', 'medium', 'high']:
        return Response({"error": "Ungültige Status- oder Prioritätswerte."}, status=400)

    assignee_id = data.get('assignee_id')
    reviewer_id = data.get('reviewer_id')

    board_users = board.members + [board.owner_id]
    if assignee_id and assignee_id not in board_users:
        return Response({"error": "Assignee ist nicht im Board."}, status=400)
    if reviewer_id and reviewer_id not in board_users:
        return Response({"error": "Reviewer ist nicht im Board."}, status=400)

    serializer = TaskSerializer(data=data)
    if serializer.is_valid():
        serializer.save(creator_id=request.user.id)
        update_board_counters(board.id)
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def single_task_view(request, task_id):
    """
    PATCH: Updates task properties (status, priority, assignments, etc.).
           Board ID cannot be modified. Updates board aggregate counters.
    DELETE: Deletes the task along with all of its comments, updating board counters.
            Restricted to the task creator or the board owner.
    """
    task, board = get_task_and_board_for_user(task_id, request.user)

    if request.method == 'PATCH':
        if 'board' in request.data and request.data['board'] != task.board:
            return Response({"error": "Board-ID darf nicht geändert werden."}, status=400)

        data = request.data
        if 'status' in data and data['status'] not in ['to-do', 'in-progress', 'review', 'done']:
            return Response({"error": "Ungültiger Status."}, status=400)
        if 'priority' in data and data['priority'] not in ['low', 'medium', 'high']:
            return Response({"error": "Ungültige Priorität."}, status=400)

        assignee_id = data.get('assignee_id', task.assignee_id)
        reviewer_id = data.get('reviewer_id', task.reviewer_id)
        board_users = board.members + [board.owner_id]

        if assignee_id and assignee_id not in board_users:
            return Response({"error": "Assignee ist nicht im Board."}, status=400)
        if reviewer_id and reviewer_id not in board_users:
            return Response({"error": "Reviewer ist nicht im Board."}, status=400)

        serializer = TaskSerializer(task, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            update_board_counters(board.id)
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=400)

    if request.method == 'DELETE':
        if task.creator_id != request.user.id and board.owner_id != request.user.id:
            return Response({"error": "Verboten. Nur der Ersteller oder Owner darf löschen."}, status=403)

        task.delete()
        Comment.objects.filter(task_id=task_id).delete()
        update_board_counters(board.id)
        return Response(None, status=204)
