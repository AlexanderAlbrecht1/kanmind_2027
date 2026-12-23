from django.db import models


class Task(models.Model):
    """
    Represents a task (ticket) on a Kanban board.

    Stores title, description, status ('to-do', 'in-progress', 'review', 'done'),
    priority ('low', 'medium', 'high'), due date, comments count, and assignments
    for creator, assignee, and reviewer.
    """
    board = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=50)
    priority = models.CharField(max_length=50)
    creator_id = models.PositiveIntegerField(null=True, blank=True)
    assignee_id = models.PositiveIntegerField(null=True, blank=True)
    reviewer_id = models.PositiveIntegerField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    comments_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title
