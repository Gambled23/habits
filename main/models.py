from django.db import models
from django.conf import settings

# Create your models here.
class Habit(models.Model):
    name = models.TextField()
    color = models.CharField(max_length=7, default='#990033')
    description = models.TextField(null=True)
    goal_times = models.IntegerField(null=True)
    goal_frequency = models.IntegerField(null=True)
    DAYS = "DA"
    WEEKS = "WK"
    MONTHS = "MN"
    GOAL_TYPE_CHOICES = [
        (DAYS, "Days"),
        (WEEKS, "Weeks"),
        (MONTHS, "Months"),
    ]
    goal_type = models.CharField(
        max_length=2,
        choices=GOAL_TYPE_CHOICES,
        default=DAYS,
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

class Completions(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE)
    day = models.DateTimeField()