from rest_framework.exceptions import NotFound, PermissionDenied
from task_app.models import Task
from board_app.models import Board


def get_task_and_board_for_user(task_id, user):
    """
    Retrieves a task and its parent board by task ID, validating user access permission.

    Args:
        task_id: The ID of the requested task.
        user: The requesting user object (request.user).

    Returns:
        tuple[Task, Board]: The task and board instances if the user is owner or member.

    Raises:
        NotFound: If the task or board does not exist (HTTP 404).
        PermissionDenied: If the user is not a member of the board (HTTP 403).
    """
    try:
        task = Task.objects.get(id=task_id)
        board = Board.objects.get(id=task.board)
    except (Task.DoesNotExist, Board.DoesNotExist, TypeError, ValueError):
        raise NotFound(detail={"error": "Task oder Board nicht gefunden."})

    if user.id != board.owner_id and user.id not in board.members:
        raise PermissionDenied(detail={"error": "Verboten. Der Benutzer muss Mitglied des Boards sein."})

    return task, board
