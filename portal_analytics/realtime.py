import asyncio
import json
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def broadcast_dashboard_update(data):
    """
    Sends real-time updates to all connected dashboard clients
    """

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        "dashboard_group",
        {
            "type": "dashboard.message",
            "data": data
        }
    )