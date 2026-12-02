from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    display_name = models.CharField(max_length=80, blank=True)
    avatar_url = models.URLField(blank=True)
    role = models.CharField(max_length=20, default='member', choices=[
        ('member', 'Member'),
        ('moderator', 'Moderator'),
        ('admin', 'Admin'),
    ])
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.display_name or self.username
