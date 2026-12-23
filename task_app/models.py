from django.db import models


class Task(models.Model):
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
