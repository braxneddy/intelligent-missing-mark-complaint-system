from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import PortalLog
from .ml_model import predict_system_load


def get_latest_data():
    latest = PortalLog.objects.order_by('-log_time').first()

    if not latest:
        return None

    current_data = [
        latest.active_users,
        latest.request_count,
        latest.response_time_ms,
        latest.error_count,
        latest.failed_login_count
    ]

    try:
        ml_result = predict_system_load(current_data)
    except Exception:
        ml_result = "error"

    return {
        "ml_prediction": ml_result,
        "request_count": latest.request_count,
        "response_time": latest.response_time_ms,
        "active_users": latest.active_users,
    }


def push_live_update():
    """
    Broadcasts live AI + system data to all dashboard clients
    """

    channel_layer = get_channel_layer()
    data = get_latest_data()

    if not data:
        return

    async_to_sync(channel_layer.group_send)(
        "dashboard_group",
        {
            "type": "dashboard.message",
            "data": {
                "type": "live_update",
                "data": data
            }
        }
    )