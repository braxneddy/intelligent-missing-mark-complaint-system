# =========================================
# INTELLIGENT LECTURER DASHBOARD ENGINE
# =========================================

from collections import defaultdict
from django.db.models import Count
from .models import Complaint


# =========================================
# 1. DUPLICATE DETECTION ENGINE
# =========================================

def detect_duplicates(complaints):
    """
    Groups complaints that are likely duplicates
    based on course_code + title similarity.
    """

    groups = defaultdict(list)

    for c in complaints:
        key = f"{c.course_code}-{c.title.strip().lower()}"
        groups[key].append(c)

    duplicates = {
        k: v for k, v in groups.items() if len(v) > 1
    }

    return duplicates


# =========================================
# 2. MISSING MARKS DETECTOR
# =========================================

def detect_missing_marks(complaints):
    """
    Detects likely missing marks cases automatically.
    """

    results = []

    for c in complaints:

        text = (c.title + " " + c.description).lower()

        is_missing = any(word in text for word in [
            "missing mark",
            "not recorded",
            "zero mark",
            "absent mark",
            "no result",
            "grade missing"
        ])

        if is_missing:
            results.append({
                "id": c.id,
                "student": c.student.username,
                "course": c.course_code,
                "risk": c.risk_score,
                "status": c.status
            })

    return results


# =========================================
# 3. URGENT INBOX FILTER
# =========================================

def get_urgent_complaints(complaints):
    """
    High priority + unresolved complaints.
    """

    return complaints.filter(
        priority_level="high",
        status="pending"
    ).order_by("-risk_score")


# =========================================
# 4. SMART CLASSIFICATION SUMMARY
# =========================================

def complaint_summary(complaints):
    """
    Returns intelligent classification summary.
    """

    summary = complaints.values("priority_level").annotate(
        total=Count("id")
    )

    return {
        item["priority_level"]: item["total"]
        for item in summary
    }


# =========================================
# 5. RESPONSE SUGGESTION ENGINE
# =========================================

def suggest_action(complaint):
    """
    Suggests lecturer action based on complaint content.
    """

    text = (complaint.title + " " + complaint.description).lower()

    if "missing" in text or "not recorded" in text:
        return "Check marksheet / Upload missing marks"

    if "wrong grade" in text:
        return "Verify grading sheet and recalculate"

    if "system error" in text:
        return "Escalate to system admin"

    if complaint.priority_level == "high":
        return "Urgent review required"

    return "Review manually"


# =========================================
# 6. FULL DASHBOARD INTELLIGENCE PACK
# =========================================

def lecturer_intelligence_dashboard(complaints):
    """
    ONE FUNCTION to power full lecturer dashboard.
    """

    return {
        "total_complaints": complaints.count(),
        "urgent": get_urgent_complaints(complaints),
        "duplicates": detect_duplicates(complaints),
        "missing_marks": detect_missing_marks(complaints),
        "summary": complaint_summary(complaints),
    }