from django.db.models import Count
from django.utils.timezone import now
from datetime import timedelta

from .models import PortalLog
from complaints.models import Complaint


# =========================
# PEAK LOAD PREDICTION
# =========================
def predict_peak_hours():
    """
    Finds busiest hours based on portal activity logs
    """

    last_7_days = now() - timedelta(days=7)

    logs = (
        PortalLog.objects
        .filter(log_time__gte=last_7_days)
        .extra(select={'hour': "EXTRACT(hour FROM log_time)"})
        .values('hour')
        .annotate(total_requests=Count('id'))
        .order_by('-total_requests')
    )

    return list(logs[:3])


# =========================
# MISSING MARKS RISK ENGINE
# =========================
def missing_marks_risk_score(student):
    """
    Predicts likelihood of missing marks issues
    based on complaint behavior patterns
    """

    total = Complaint.objects.filter(student=student).count()

    unresolved = Complaint.objects.filter(
        student=student,
        status="pending"
    ).count()

    resolved = Complaint.objects.filter(
        student=student,
        status="resolved"
    ).count()

    # -------------------------
    # RISK CALCULATION (v1)
    # -------------------------
    if total == 0:
        return 5  # baseline low risk

    unresolved_ratio = unresolved / total
    repeat_factor = resolved * 0.5

    risk_score = (unresolved_ratio * 100) + repeat_factor

    return round(min(risk_score, 100), 2)