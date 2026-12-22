from django.urls import path
from .views import (
    boards_view, single_board_view,
    assigned_tasks_view, reviewing_tasks_view,
    tasks_view, single_task_view,
    task_comments_view, single_task_comment_view
)

urlpatterns = [
    # Boards
    path('boards/', boards_view, name='boards_view'),
    path('boards/<int:board_id>/', single_board_view, name='single_board_view'),
    
    # Tasks
    path('tasks/', tasks_view, name='tasks_view'),
    path('tasks/assigned-to-me/', assigned_tasks_view, name='assigned_tasks_view'),
    path('tasks/reviewing/', reviewing_tasks_view, name='reviewing_tasks_view'),
    path('tasks/<int:task_id>/', single_task_view, name='single_task_view'),
    
    # Comments
    path('tasks/<int:task_id>/comments/', task_comments_view, name='task_comments_view'),
    path('tasks/<int:task_id>/comments/<int:comment_id>/', single_task_comment_view, name='single_task_comment_view'),
]