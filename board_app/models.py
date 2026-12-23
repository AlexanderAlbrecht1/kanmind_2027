from django.db import models


class Board(models.Model):
    """
    Represents a Kanban board in the system.

    Stores member metadata, owner ID, and aggregate task statistics
    (ticket count, to-do count, and high-priority task count).
    """
    title = models.CharField(max_length=100)
    member_count = models.PositiveIntegerField(default=1)
    ticket_count = models.PositiveIntegerField(default=0)
    tasks_to_do_count = models.PositiveIntegerField(default=0)
    tasks_high_prio_count = models.PositiveIntegerField(default=0)
    owner_id = models.PositiveIntegerField()
    members = models.JSONField(default=list, blank=True)

    def __str__(self):
        return self.title
