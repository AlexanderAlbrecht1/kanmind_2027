from django.urls import path
from .views import (
    assigned_tasks_view, reviewing_tasks_view,
    tasks_view, single_task_view
)

urlpatterns = [
    path('tasks/', tasks_view, name='tasks_view'),
    path('tasks/assigned-to-me/', assigned_tasks_view, name='assigned_tasks_view'),
    path('tasks/reviewing/', reviewing_tasks_view, name='reviewing_tasks_view'),
    path('tasks/<int:task_id>/', single_task_view, name='single_task_view'),
]
