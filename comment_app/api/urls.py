from django.urls import path
from .views import task_comments_view, single_task_comment_view

urlpatterns = [
    path('tasks/<int:task_id>/comments/', task_comments_view, name='task_comments_view'),
    path('tasks/<int:task_id>/comments/<int:comment_id>/', single_task_comment_view, name='single_task_comment_view'),
]
