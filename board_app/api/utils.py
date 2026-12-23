from rest_framework.exceptions import NotFound, PermissionDenied
from board_app.models import Board


def get_board_for_user(board_id, user, not_member_message="Verboten. Der Benutzer muss Mitglied des Boards sein."):
    try:
        board = Board.objects.get(id=board_id)
    except (Board.DoesNotExist, TypeError, ValueError):
        raise NotFound(detail={"error": "Board nicht gefunden."})

    if user.id != board.owner_id and user.id not in board.members:
        raise PermissionDenied(detail={"error": not_member_message})

    return board
