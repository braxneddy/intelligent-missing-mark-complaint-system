from django.db import models


class RiskLevel(models.TextChoices):
    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"


class PortalLog(models.Model):
    log_time = models.DateTimeField()
    active_users = models.PositiveIntegerField()
    request_count = models.PositiveIntegerField()
    response_time_ms = models.PositiveIntegerField()
    error_count = models.PositiveIntegerField(default=0)
    failed_login_count = models.PositiveIntegerField(default=0)
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-log_time"]

    def __str__(self):
        return f"Portal log at {self.log_time:%Y-%m-%d %H:%M}"


class TrafficPrediction(models.Model):
    source_log = models.ForeignKey(
        PortalLog,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="predictions",
    )
    prediction_time = models.DateTimeField()
    predicted_load = models.PositiveIntegerField()
    risk_level = models.CharField(max_length=10, choices=RiskLevel.choices)
    confidence_score = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
    )
    recommended_action = models.TextField(blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-prediction_time"]

    def __str__(self):
        return f"{self.prediction_time:%Y-%m-%d %H:%M} - {self.risk_level}"
