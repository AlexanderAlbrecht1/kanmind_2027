from django.db import models


class Comment(models.Model):
    """
    Represents a comment posted on a task.

    Stores the associated task ID, author ID, text content, and creation timestamp.
    """
    task_id = models.PositiveIntegerField()
    author_id = models.PositiveIntegerField()
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author_id} on task {self.task_id}"
