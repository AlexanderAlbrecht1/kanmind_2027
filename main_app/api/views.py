from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import BoardListSerializer, UserSerializer, TaskSerializer, CommentSerializer
from main_app.models import Board, Task, Comment
from django.contrib.auth.models import User

@api_view(['GET', 'POST'])
def boards_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert. Der Benutzer muss eingeloggt sein."}, status=401)

    if request.method == 'GET':
        user_id = request.user.id
        boards = [b for b in Board.objects.all() if b.owner_id == user_id or user_id in b.members]
        serializer = BoardListSerializer(boards, many=True)
        return Response(serializer.data, status=200)

    if request.method == 'POST':
        data = request.data
        title = data.get('title')
        members = data.get('members', [])
        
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
            board.members = data['members']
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

def update_board_counters(board_id):
    try:
        board = Board.objects.get(id=board_id)
        tasks = Task.objects.filter(board=board.id)
        board.ticket_count = tasks.count()
        board.tasks_to_do_count = tasks.filter(status='to-do').count()
        board.tasks_high_prio_count = tasks.filter(priority='high').count()
        board.save()
    except Board.DoesNotExist:
        pass

@api_view(['GET'])
def assigned_tasks_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)
    tasks = Task.objects.filter(assignee_id=request.user.id)
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data, status=200)

@api_view(['GET'])
def reviewing_tasks_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)
    tasks = Task.objects.filter(reviewer_id=request.user.id)
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data, status=200)

@api_view(['POST'])
def tasks_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)
    
    data = request.data
    board_id = data.get('board')
    
    try:
        board = Board.objects.get(id=board_id)
    except (Board.DoesNotExist, TypeError, ValueError):
        return Response({"error": "Board nicht gefunden."}, status=404)
        
    if request.user.id != board.owner_id and request.user.id not in board.members:
        return Response({"error": "Verboten. Der Benutzer muss Mitglied des Boards sein."}, status=403)
        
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
def single_task_view(request, task_id):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)
        
    try:
        task = Task.objects.get(id=task_id)
        board = Board.objects.get(id=task.board)
    except (Task.DoesNotExist, Board.DoesNotExist):
        return Response({"error": "Task oder Board nicht gefunden."}, status=404)

    is_board_member = request.user.id in board.members or request.user.id == board.owner_id
    if not is_board_member:
        return Response({"error": "Verboten. Der Benutzer muss Mitglied des Boards sein."}, status=403)
        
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

@api_view(['GET', 'POST'])
def task_comments_view(request, task_id):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)
        
    try:
        task = Task.objects.get(id=task_id)
        board = Board.objects.get(id=task.board)
    except (Task.DoesNotExist, Board.DoesNotExist):
        return Response({"error": "Task oder Board nicht gefunden."}, status=404)
        
    is_board_member = request.user.id in board.members or request.user.id == board.owner_id
    if not is_board_member:
        return Response({"error": "Verboten. Der Benutzer muss Mitglied des Boards sein."}, status=403)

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
def single_task_comment_view(request, task_id, comment_id):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert."}, status=401)
        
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