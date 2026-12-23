from rest_framework import serializers
from django.contrib.auth.models import User
from comment_app.models import Comment


class CommentSerializer(serializers.ModelSerializer):
    """
    Serializer for task comments, resolving the author's first name dynamically.
    """
    author = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'created_at', 'author', 'content']

    def get_author(self, obj):
        """
        Retrieves the author's first name from the User model.
        Returns 'Unknown' if the user cannot be found.
        """
        try:
            user = User.objects.get(id=obj.author_id)
            return user.first_name
        except User.DoesNotExist:
            return "Unknown"
