# =========================================
# COMPLAINT SYSTEM MODELS (FULL UPGRADED VERSION)
# =========================================

from django.db import models
from django.conf import settings


# =========================================
# COURSE ASSIGNMENT MODEL
# =========================================
class CourseAssignment(models.Model):
    course_code = models.CharField(max_length=20, unique=True)

    lecturer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="courses"
    )

    def __str__(self):
        return f"{self.course_code} → {self.lecturer.username}"


# =========================================
# COMPLAINT MODEL (FULL INTELLIGENCE + WORKFLOW)
# =========================================
class Complaint(models.Model):

    # =========================
    # STATUS
    # =========================
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("resolved", "Resolved"),
        ("rejected", "Rejected"),
    )

    LECTURER_DECISION_CHOICES = (
        ("pending", "Pending Review"),
        ("reviewed", "Reviewed"),
        ("resolved", "Resolved"),
        ("rejected", "Rejected"),
        ("needs_info", "Needs More Info"),
    )

    PRIORITY_CHOICES = (
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    )

    # =========================
    # RELATIONSHIPS
    # =========================
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="complaints"
    )

    lecturer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_complaints"
    )

    # =========================
    # COMPLAINT DATA
    # =========================
    title = models.CharField(max_length=255)
    description = models.TextField()

    course_code = models.CharField(max_length=20)
    reg_number = models.CharField(max_length=30)

    exam_number = models.CharField(max_length=50, blank=True, null=True)
    booklet_number = models.CharField(max_length=50, blank=True, null=True)

    evidence = models.FileField(
        upload_to="complaints_evidence/",
        blank=True,
        null=True
    )

    # =========================
    # SYSTEM STATUS
    # =========================
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    # =========================
    # INTELLIGENCE ENGINE
    # =========================
    risk_score = models.IntegerField(default=0)

    priority_level = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="low"
    )

    auto_category = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    # =========================
    # LECTURER ACTION SYSTEM (NEW UPGRADE)
    # =========================
    lecturer_remarks = models.TextField(blank=True, null=True)

    updated_marks = models.CharField(max_length=50, blank=True, null=True)

    lecturer_decision = models.CharField(
        max_length=20,
        choices=LECTURER_DECISION_CHOICES,
        default="pending"
    )

    # =========================
    # TIMESTAMP
    # =========================
    created_at = models.DateTimeField(auto_now_add=True)

    # =========================
    # DISPLAY
    # =========================
    def __str__(self):
        return f"{self.course_code} - {self.student.username}"

    # =========================
    # ASSIGN LECTURER
    # =========================
    def assign_lecturer(self):
        assignment = CourseAssignment.objects.filter(
            course_code=self.course_code
        ).first()

        if assignment:
            self.lecturer = assignment.lecturer

    # =========================
    # RISK CALCULATION ENGINE
    # =========================
    def calculate_risk(self):

        from .services import predict_priority

        predicted = predict_priority(self.title, self.description)

        mapping = {
            "high": 85,
            "medium": 60,
            "low": 30
        }

        self.priority_level = predicted
        self.risk_score = mapping.get(predicted, 30)

        # adjustments
        if self.status == "pending":
            self.risk_score += 5
        elif self.status == "resolved":
            self.risk_score -= 10

        self.risk_score = max(0, min(self.risk_score, 100))

    # =========================
    # SAVE PIPELINE (INTELLIGENCE CORE)
    # =========================
    def save(self, *args, **kwargs):

        # assign lecturer automatically
        self.assign_lecturer()

        # calculate risk
        self.calculate_risk()

        # auto category detection
        try:
            from .services import detect_missing_mark_intent

            self.auto_category = detect_missing_mark_intent(
                self.title,
                self.description,
                self.course_code
            )
        except Exception:
            self.auto_category = "general"

        super().save(*args, **kwargs)