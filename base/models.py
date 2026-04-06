from django.db import models
from django.utils import timezone

# Create your models here.
class DeviceState(models.Model):
    power = models.BooleanField(default=False)
    speed = models.IntegerField(default=100)
    mode = models.CharField(max_length=20, default="manual")
    timer = models.IntegerField(default=0)
    last_seen = models.DateTimeField(default=timezone.now)
    timer_end = models.DateTimeField(null=True, blank=True)