from django.urls import path
from . import views

urlpatterns = [

    # =========================
    # STUDENT ROUTES
    # =========================
    path(
        "submit/",
        views.submit_complaint,
        name="submit_complaint"
    ),

    path(
        "my-complaints/",
        views.student_complaints,
        name="student_complaints"
    ),

    path(
        "student-dashboard/",
        views.student_dashboard,
        name="student_dashboard"
    ),

    # =========================
    # LECTURER ROUTES
    # =========================
    path(
        "lecturer-dashboard/",
        views.lecturer_dashboard,
        name="lecturer_dashboard"
    ),

    path(
        "lecturer-complaints/",
        views.lecturer_complaints,
        name="lecturer_complaints"
    ),

    # NEW UPGRADE
    path(
        "review/<int:pk>/",
        views.review_complaint,
        name="review_complaint"
    ),

    # =========================
    # MAIN SYSTEM DASHBOARD
    # =========================
    path(
        "dashboard/",
        views.dashboard,
        name="dashboard"
    ),

    # =========================
    # STATUS UPDATE ENGINE
    # =========================
    path(
        "update/<int:pk>/<str:status>/",
        views.update_complaint_status,
        name="update_complaint"
    ),

    # =========================
    # COMPLAINT ACTION ENGINE
    # =========================
    path(
        "action/<int:pk>/<str:action>/",
        views.complaint_action,
        name="complaint_action"
    ),

    # =========================
    # EXPORTS
    # =========================
    path(
        "export/pdf/",
        views.export_complaints_pdf,
        name="export_pdf"
    ),

    path(
        "export/csv/",
        views.export_complaints_csv,
        name="export_csv"
    ),

    # =========================
    # NOTIFICATIONS
    # =========================
    path(
        "notifications/",
        views.notifications,
        name="notifications"
    ),

    path(
        "api/notifications/",
        views.get_notifications,
        name="get_notifications"
    ),
]