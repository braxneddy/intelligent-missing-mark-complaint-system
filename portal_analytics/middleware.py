import time
from django.utils.deprecation import MiddlewareMixin
from django.db.models import Count
from django.utils.timezone import now

from .models import PortalLog


class PortalAnalyticsMiddleware(MiddlewareMixin):

    def process_request(self, request):
        request.start_time = time.time()

        # Track failed login attempts roughly
        if request.path.startswith("/accounts/login"):
            request.session["login_attempt"] = True

    def process_response(self, request, response):
        try:
            response_time = 0
            if hasattr(request, "start_time"):
                response_time = int((time.time() - request.start_time) * 1000)

            # Count active users (simple approximation)
            active_users = 1  # we improve this later

            PortalLog.objects.create(
                log_time=now(),
                active_users=active_users,
                request_count=1,
                response_time_ms=response_time,
                error_count=1 if response.status_code >= 400 else 0,
                failed_login_count=1 if request.path.startswith("/accounts/login") and response.status_code == 200 else 0,
                notes=request.path[:100],
            )

        except Exception:
            pass

        return response