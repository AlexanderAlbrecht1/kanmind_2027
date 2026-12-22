from rest_framework import serializers
from main_app.models import Board, Task, Comment
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    fullname = serializers.CharField(source='first_name')

    class Meta:
        model = User
        fields = ['id', 'email', 'fullname']

class TaskSerializer(serializers.ModelSerializer):
    assignee = serializers.SerializerMethodField(read_only=True)
    reviewer = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'board', 'title', 'description', 'status', 'priority', 
                  'assignee_id', 'reviewer_id', 'assignee', 'reviewer', 'due_date', 'comments_count']
        extra_kwargs = {
            'assignee_id': {'write_only': True, 'required': False},
            'reviewer_id': {'write_only': True, 'required': False},
            'board': {'required': True}
        }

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

class BoardListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Board
        fields = ['id', 'title', 'member_count', 'ticket_count', 
                  'tasks_to_do_count', 'tasks_high_prio_count', 'owner_id']

class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'created_at', 'author', 'content']
        
    def get_author(self, obj):
        try:
            user = User.objects.get(id=obj.author_id)
            return user.first_name
        except User.DoesNotExist:
            return "Unknown"