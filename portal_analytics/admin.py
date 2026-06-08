from django.contrib import admin

from .models import PortalLog, TrafficPrediction


@admin.register(PortalLog)
class PortalLogAdmin(admin.ModelAdmin):
    list_display = (
        "log_time",
        "active_users",
        "request_count",
        "response_time_ms",
        "error_count",
    )
    list_filter = ("log_time",)


@admin.register(TrafficPrediction)
class TrafficPredictionAdmin(admin.ModelAdmin):
    list_display = (
        "prediction_time",
        "predicted_load",
        "risk_level",
        "confidence_score",
        "generated_at",
    )
    list_filter = ("risk_level",)
