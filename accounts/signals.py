# accounts/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from complaints.models import Complaint
from accounts.models import Notification


@receiver(post_save, sender=Complaint)
def complaint_created_signal(sender, instance, created, **kwargs):

    if created:

        Notification.objects.create(
            user=instance.student,
            message=f"New complaint submitted: {instance.title}"
        )