from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')
    project_id = models.IntegerField(null=True, blank=True, help_text="Linked Project ID")
    modules = models.JSONField(default=list, blank=True, help_text="List of accessible modules: customer, bill, analysis, settings")

    class Meta:
        db_table = 'sys_user'
