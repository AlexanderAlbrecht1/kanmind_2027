from rest_framework.exceptions import NotFound, PermissionDenied
from board_app.models import Board


def get_board_for_user(board_id, user, not_member_message="Verboten. Der Benutzer muss Mitglied des Boards sein."):
    """
    Retrieves a board by ID and verifies user access permission.

    Args:
        board_id: The ID of the requested board.
        user: The requesting user object (request.user).
        not_member_message: Optional custom error message if access is denied.

    Returns:
        Board: The board instance if the user is the owner or a member.

    Raises:
        NotFound: If the board with the given ID does not exist (HTTP 404).
        PermissionDenied: If the user is neither the owner nor a member (HTTP 403).
    """
    try:
        board = Board.objects.get(id=board_id)
    except (Board.DoesNotExist, TypeError, ValueError):
        raise NotFound(detail={"error": "Board nicht gefunden."})

    if user.id != board.owner_id and user.id not in board.members:
        raise PermissionDenied(detail={"error": not_member_message})

    return board
