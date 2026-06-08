# =========================================
# INTELLIGENT COMPLAINT SYSTEM SERVICES
# =========================================

import re
from django.utils import timezone
from datetime import timedelta
from collections import Counter
from .models import Complaint


# =========================================
# INTELLIGENT PRIORITY ENGINE (RULE-BASED AI)
# =========================================

KEYWORDS_HIGH = [
    "missing", "marks", "exam", "results", "grade",
    "not recorded", "error", "incorrect", "failed"
]

KEYWORDS_MEDIUM = [
    "delay", "late", "issue", "system", "problem"
]

KEYWORDS_LOW = [
    "request", "help", "enquiry", "question"
]

CRITICAL_PATTERNS = [
    "missing marks",
    "marks not recorded",
    "wrong grade",
    "exam error",
    "results not showing"
]


def predict_priority(title, description):
    text = f"{title or ''} {description or ''}".lower()
    text = re.sub(r"\s+", " ", text).strip()

    score = 0

    for word in KEYWORDS_HIGH:
        if word in text:
            score += 35

    for word in KEYWORDS_MEDIUM:
        if word in text:
            score += 15

    for word in KEYWORDS_LOW:
        if word in text:
            score += 5

    for pattern in CRITICAL_PATTERNS:
        if pattern in text:
            score += 30

    length = len(description or "")

    if length > 150:
        score += 10
    if length > 300:
        score += 10

    if score >= 70:
        return "high"
    elif score >= 40:
        return "medium"
    else:
        return "low"


# =========================================
# COMPLAINT CREATION SERVICE
# =========================================

def create_complaint(title, description, student):
    complaint = Complaint(
        title=title,
        description=description,
        student=student
    )
    complaint.save()
    return complaint


# =========================================
# PEAK HOURS ANALYTICS ENGINE
# =========================================

def get_peak_hours():
    now = timezone.now()
    last_7_days = now - timedelta(days=7)

    complaints = Complaint.objects.filter(created_at__gte=last_7_days)

    hour_counts = Counter()

    for c in complaints:
        if c.created_at:
            hour_counts[c.created_at.hour] += 1

    return hour_counts.most_common(3)


# =========================================
# SYSTEM STATUS (FIXED + COMPLETE)
# =========================================

def system_status():
    total = Complaint.objects.count()

    high = Complaint.objects.filter(priority_level="high").count()
    medium = Complaint.objects.filter(priority_level="medium").count()
    low = Complaint.objects.filter(priority_level="low").count()

    pending = Complaint.objects.filter(status="pending").count()
    resolved = Complaint.objects.filter(status="resolved").count()
    rejected = Complaint.objects.filter(status="rejected").count()

    return {
        "total_complaints": total,
        "high_priority": high,
        "medium_priority": medium,
        "low_priority": low,
        "pending": pending,
        "resolved": resolved,
        "rejected": rejected,
    }