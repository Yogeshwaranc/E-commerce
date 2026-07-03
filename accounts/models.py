from django.db import models
from django.contrib.auth.models import User
import random


class AnonymousProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    anonymous_name = models.CharField(
        max_length=30,
        unique=True
    )

    verified_purchase_count = models.PositiveIntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.anonymous_name:
            self.anonymous_name = f"User_{random.randint(10000, 99999)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.anonymous_name