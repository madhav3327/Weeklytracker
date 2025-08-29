from django.db import models
from django.contrib.auth.models import User

class TrackerItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tracker_items")
    week_key = models.CharField(max_length=10)  # e.g., 2025-W35
    name = models.CharField(max_length=64)
    goal = models.IntegerField(null=True, blank=True)
    count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["user", "week_key"])]
        unique_together = ("user", "week_key", "name")  # optional, avoids dup names per week

    def __str__(self):
        return f"{self.user.username}:{self.week_key}:{self.name}"