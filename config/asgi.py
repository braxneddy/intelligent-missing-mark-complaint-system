import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

# =========================
# ROUTING IMPORTS
# =========================
import portal_analytics.routing
import complaints.routing

# =========================
# DJANGO SETTINGS MODULE
# =========================
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django_asgi_app = get_asgi_application()

# =========================
# APPLICATION ROUTER
# =========================
application = ProtocolTypeRouter({
    # HTTP (normal Django requests)
    "http": django_asgi_app,

    # WEBSOCKETS (REAL-TIME FEATURES)
    "websocket": AuthMiddlewareStack(
        URLRouter(
            portal_analytics.routing.websocket_urlpatterns +
            complaints.routing.websocket_urlpatterns
        )
    ),
})