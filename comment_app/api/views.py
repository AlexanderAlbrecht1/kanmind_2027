from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from comment_app.models import Comment
from comment_app.api.serializers import CommentSerializer
from task_app.models import Task
from task_app.api.utils import get_task_and_board_for_user


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def task_comments_view(request, task_id):
    """
    GET: Returns all comments for a task ordered chronologically.
         Verifies that the requesting user is a member of the board.
    POST: Creates a new comment for the task and increments the task's comments count.
          Requires non-empty 'content'.
    """
    task, board = get_task_and_board_for_user(task_id, request.user)

    if request.method == 'GET':
        comments = Comment.objects.filter(task_id=task_id).order_by('created_at')
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data, status=200)

    if request.method == 'POST':
        content = request.data.get('content')
        if not content:
            return Response({"error": "Content darf nicht leer sein."}, status=400)

        comment = Comment.objects.create(
            task_id=task_id,
            author_id=request.user.id,
            content=content
        )
        task.comments_count += 1
        task.save()
        serializer = CommentSerializer(comment)
        return Response(serializer.data, status=201)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def single_task_comment_view(request, task_id, comment_id):
    """
    DELETE: Deletes a task comment and decrements the task's comments count.
            Restricted to the author of the comment.
    """
    try:
        task = Task.objects.get(id=task_id)
        comment = Comment.objects.get(id=comment_id, task_id=task_id)
    except (Task.DoesNotExist, Comment.DoesNotExist):
        return Response({"error": "Task oder Kommentar nicht gefunden."}, status=404)

    if comment.author_id != request.user.id:
        return Response({"error": "Verboten. Nur der Ersteller darf den Kommentar löschen."}, status=403)

    comment.delete()
    if task.comments_count > 0:
        task.comments_count -= 1
        task.save()

    return Response(None, status=204)
