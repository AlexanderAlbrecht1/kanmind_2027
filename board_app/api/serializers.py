from rest_framework import serializers
from django.contrib.auth.models import User
from board_app.models import Board


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for basic user details (ID, email, and full name).
    """
    fullname = serializers.CharField(source='first_name')

    class Meta:
        model = User
        fields = ['id', 'email', 'fullname']


class BoardListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing and creating boards, including aggregate task metrics and owner ID.
    """
    class Meta:
        model = Board
        fields = [
            'id', 'title', 'member_count', 'ticket_count',
            'tasks_to_do_count', 'tasks_high_prio_count', 'owner_id'
        ]
