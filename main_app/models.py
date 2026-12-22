from django.db import models

class Board(models.Model):
    title = models.CharField(max_length=100)
    member_count = models.PositiveIntegerField(default=1)
    ticket_count = models.PositiveIntegerField(default=0)
    tasks_to_do_count = models.PositiveIntegerField(default=0)
    tasks_high_prio_count = models.PositiveIntegerField(default=0)
    owner_id = models.PositiveIntegerField()
    members = models.JSONField(default=list, blank=True)

    def __str__(self):
        return self.title
    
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

class Comment(models.Model):
    task_id = models.PositiveIntegerField()
    author_id = models.PositiveIntegerField()
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author_id} on task {self.task_id}"