from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import Complaint
from accounts.models import Notification

User = get_user_model()


@receiver(post_save, sender=Complaint)
def complaint_intelligence_engine(sender, instance, created, **kwargs):

    # Only trigger on creation
    if not created:
        return

    # ================================
    # 🟢 ALWAYS NOTIFY STUDENT
    # ================================
    Notification.objects.create(
        user=instance.student,
        message=f"✅ Your complaint '{instance.title}' has been received."
    )

    # ================================
    # 🧠 IGNORE LOW RISK
    # ================================
    if instance.risk_score < 50:
        return

    # ================================
    # 🧠 PRIORITY CLASSIFICATION
    # ================================
    if instance.risk_score >= 80:
        message = f"🚨 HIGH PRIORITY complaint: {instance.title}"
    else:
        message = f"⚠️ MEDIUM PRIORITY complaint: {instance.title}"

    # ================================
    # 👨‍🏫 NOTIFY STAFF (LECTURER + ADMIN)
    # ================================
    staff_users = User.objects.filter(role__in=["lecturer", "admin"])

    for user in staff_users:
        Notification.objects.create(
            user=user,
            message=message
        )