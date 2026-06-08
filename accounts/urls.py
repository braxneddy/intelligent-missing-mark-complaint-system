from django.urls import path
from . import views

urlpatterns = [

    # =========================
    # AUTH
    # =========================
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # =========================
    # DASHBOARDS
    # =========================
    path("", views.login_view, name="home"),  # optional default landing
    path("student-dashboard/", views.student_dashboard, name="student_dashboard"),
    path("lecturer-dashboard/", views.lecturer_dashboard, name="lecturer_dashboard"),

    # =========================
    # ANALYTICS (LECTURER/ADMIN ONLY)
    # =========================
    path("login-activity/", views.login_activity_view, name="login_activity"),
    path("login-stats/", views.login_stats, name="login_stats"),
    path("peak-hours/", views.peak_hours, name="peak_hours"),

    # =========================
    # EXPORTS
    # =========================
    path("export/csv/", views.export_csv, name="export_csv"),
    path("export/pdf/", views.export_pdf, name="export_pdf"),

    # =========================
    # NOTIFICATIONS
    # =========================
    path("notifications/", views.notifications, name="notifications"),
    path("api/notifications/", views.get_notifications, name="api_notifications"),
]