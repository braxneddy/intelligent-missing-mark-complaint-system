from django.shortcuts import render
from django.utils.timezone import now
from django.contrib.auth.models import User
from django.db.models import Count

from .models import PortalLog
from .utils import predict_peak_hours
from .ml_model import predict_system_load
from accounts.models import LoginActivity


def analytics_dashboard(request):

    # =========================
    # PEAK HOURS (AI MODULE)
    # =========================
    peak_hours = predict_peak_hours()

    # =========================
    # ALERT ENGINE (RULE-BASED AI)
    # =========================
    alert_message = "🟢 System load is stable."

    if peak_hours:
        top_hour = int(peak_hours[0].get("hour", 0))

        if top_hour in [10, 11, 12, 13]:
            alert_message = "⚠️ High system load expected between 10AM–1PM. Possible slowdown."
        elif top_hour in [18, 19, 20]:
            alert_message = "⚠️ Evening peak detected. Monitor server performance."
        else:
            alert_message = "🟢 System load is stable."

    # =========================
    # TOTAL LOGINS TODAY
    # =========================
    today = now().date()

    total_logins_today = LoginActivity.objects.filter(
        login_time__date=today
    ).count()

    # =========================
    # TOTAL USERS
    # =========================
    total_users = User.objects.count()

    # =========================
    # MOST COMMON ROLE
    # =========================
    most_common_role = (
        LoginActivity.objects
        .values('role')
        .annotate(total=Count('id'))
        .order_by('-total')
        .first()
    )

    most_common_role_value = (
        most_common_role['role'] if most_common_role else "N/A"
    )

    # =========================
    # RECENT ACTIVITY
    # =========================
    activities = LoginActivity.objects.order_by('-login_time')[:20]

    # =========================
    # ML MODULE (SYSTEM LOAD PREDICTION)
    # =========================
    ml_prediction = "NO DATA"

    latest_log = PortalLog.objects.order_by('-log_time').first()

    # =========================
    # LIVE SYSTEM STATUS ENGINE
    # =========================
    system_status = "UNKNOWN"
    response_time_status = "NORMAL"
    load_score = 0

    if latest_log:

        # ML INPUT
        current_data = [
            latest_log.active_users,
            latest_log.request_count,
            latest_log.response_time_ms,
            latest_log.error_count,
            latest_log.failed_login_count
        ]

        ml_prediction = predict_system_load(current_data)

        # LIVE STATUS LOGIC
        load_score = latest_log.request_count

        if load_score > 100:
            system_status = "HIGH LOAD 🔴"
        elif load_score > 50:
            system_status = "MEDIUM LOAD 🟡"
        else:
            system_status = "LOW LOAD 🟢"

        if latest_log.response_time_ms > 800:
            response_time_status = "SLOW ⚠️"
        else:
            response_time_status = "FAST ✅"

    # =========================
    # FINAL CONTEXT
    # =========================
    context = {
        "peak_hours": peak_hours,
        "total_logins_today": total_logins_today,
        "total_users": total_users,
        "most_common_role": most_common_role_value,
        "activities": activities,
        "alert_message": alert_message,
        "ml_prediction": ml_prediction,
        "system_status": system_status,
        "response_time_status": response_time_status,
        "load_score": load_score,
    }

    return render(request, "portal_analytics/dashboard.html", context)