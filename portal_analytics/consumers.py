import json
from channels.generic.websocket import AsyncWebsocketConsumer


class DashboardConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        # =========================
        # GLOBAL DEBUG (IMPORTANT)
        # =========================
        print("🔥 WEBSOCKET ENTERED CONSUMER (CONNECT HIT)")

        self.group_name = "dashboard_group"

        # Join group
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

        # Initial handshake message
        await self.send(text_data=json.dumps({
            "type": "init",
            "message": "Live dashboard connected ✅"
        }))

    async def disconnect(self, close_code):
        print("⚠️ WEBSOCKET DISCONNECTED")

        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        print("📩 MESSAGE RECEIVED:", text_data)

        data = json.loads(text_data)

        # Echo test response
        await self.send(text_data=json.dumps({
            "type": "echo",
            "message": data.get("message", "")
        }))

    # =========================
    # BROADCAST HANDLER
    # =========================
    async def dashboard_message(self, event):
        print("📡 BROADCAST RECEIVED")

        await self.send(text_data=json.dumps(event["data"]))