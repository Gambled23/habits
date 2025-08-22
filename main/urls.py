from django.urls import path

from . import views
from .models import Habit

urlpatterns = [
    path("", views.index, name="index"),
    path("create_habit", views.create_habit, name="create_habit"),
    path("update_completion", views.update_completion, name="update_completion"),
    path("delete_habit", views.delete_habit, name="delete_habit"),
    path("edit_habit", views.edit_habit, name="edit_habit"),
    path("get_habit_graphs/<int:habit_id>", views.get_habit_graphs, name="get_habit_graphs"),
    path("get_close_graphs_button/<int:habit_id>", views.get_close_graphs_button, name="get_close_graphs_button"),
    path("get_open_graphs_button/<int:habit_id>", views.get_open_graphs_button, name="get_open_graphs_button"),
    path("get_goal_percentage/<int:habit_id>", views.get_goal_percentage, name="get_goal_percentage"),
]