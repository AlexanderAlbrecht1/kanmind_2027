from rest_framework import serializers
from main_app.models import Board, Task
from django.contrib.auth.models import User

# Hilfs-Serializer für die Benutzer (wandelt first_name wieder in fullname um)
class UserSerializer(serializers.ModelSerializer):
    fullname = serializers.CharField(source='first_name')

    class Meta:
        model = User
        fields = ['id', 'email', 'fullname']

# Serializer für Tasks, der die Assignee- und Reviewer-IDs in Benutzer-Objekte auflöst
class TaskSerializer(serializers.ModelSerializer):
    assignee = serializers.SerializerMethodField()
    reviewer = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'priority', 
                  'assignee', 'reviewer', 'due_date', 'comments_count']

    def get_user_data(self, user_id):
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                return UserSerializer(user).data
            except User.DoesNotExist:
                return None
        return None

    def get_assignee(self, obj):
        return self.get_user_data(obj.assignee_id)

    def get_reviewer(self, obj):
        return self.get_user_data(obj.reviewer_id)

# Serializer für die einfache Board-Liste (GET und POST /api/boards/)
class BoardListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Board
        fields = ['id', 'title', 'member_count', 'ticket_count', 
                  'tasks_to_do_count', 'tasks_high_prio_count', 'owner_id']
