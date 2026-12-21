from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import BoardSerializer
from main_app.models import Board

@api_view(['GET','POST'])
def boards_view(request):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert. Der Benutzer muss eingeloggt sein."}, status=401)

    if request.method == 'GET':
        user_id = request.user.id
        boards = [b for b in Board.objects.all() if b.owner_id == user_id or user_id in b.members]
        serializer = BoardSerializer(boards, many=True)
        return Response({"boards": serializer.data})

    if request.method == 'POST':
        serializer = BoardSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        else:
            return Response(serializer.errors, status=400)

@api_view(['GET','DELETE', 'PUT'])
def single_board_view(request, board_id):
    if not request.user.is_authenticated:
        return Response({"error": "Nicht autorisiert. Der Benutzer muss eingeloggt sein."}, status=401)

    try:
        board = Board.objects.get(id=board_id)
    except Board.DoesNotExist:
        return Response({"error": "Board not found"}, status=404)

    if board.owner_id != request.user.id and request.user.id not in board.members:
        return Response({"error": "Nicht autorisiert. Der Benutzer muss eingeloggt sein."}, status=401)

    if request.method == 'GET':
        serializer = BoardSerializer(board)
        return Response({"board": serializer.data})
    
    if request.method == 'PUT':
        serializer = BoardSerializer(board, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        else:
            return Response(serializer.errors, status=400)

    if request.method == 'DELETE':
        serializer = BoardSerializer(board)
        board.delete()
        return Response({"board": serializer.data})
