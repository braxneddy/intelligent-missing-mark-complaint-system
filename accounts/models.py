from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.conf import settings


# ==================================================
# CUSTOM USER MODEL
# ==================================================
class User(AbstractUser):

    ROLE_CHOICES = (
        ("student", "Student"),
        ("lecturer", "Lecturer"),
        ("admin", "Admin"),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="student"
    )

    def __str__(self):
        return self.username


# ==================================================
# LOGIN ACTIVITY MODEL
# ==================================================
class LoginActivity(models.Model):

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE
    )

    role = models.CharField(max_length=20)
    login_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.login_time}"


# ==================================================
# NOTIFICATION MODEL
# ==================================================
class Notification(models.Model):

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.message[:30]}"


# ==================================================
# SYSTEM ALERT MODEL (SMART AI LAYER)
# ==================================================
class SystemAlert(models.Model):

    ALERT_TYPES = (
        ("high_priority", "High Priority Complaint"),
        ("spike", "Complaint Spike"),
        ("overload", "Lecturer Overload"),
        ("system", "System Alert"),
    )

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    alert_type = models.CharField(
        max_length=30,
        choices=ALERT_TYPES
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.alert_type} - {self.message[:40]}"