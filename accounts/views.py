from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import ExtractHour
from django.template.loader import get_template

import csv
from xhtml2pdf import pisa

from collections import Counter

# =========================
# LOCAL IMPORTS
# =========================
from complaints.models import Complaint
from .models import LoginActivity, Notification


# ==================================================
# ROLE HELPERS
# ==================================================
def get_role(user):
    return getattr(user, "role", "student")


def is_student(user):
    return user.is_authenticated and get_role(user) == "student"


def is_staff_role(user):
    return user.is_authenticated and get_role(user) in ["lecturer", "admin"]


# ==================================================
# LOGIN VIEW
# ==================================================
def login_view(request):

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)

        role = get_role(user)
        LoginActivity.objects.create(user=user, role=role)

        next_url = request.GET.get("next")

        if role == "student":
            return redirect(next_url or "student_dashboard")

        if role in ["lecturer", "admin"]:
            return redirect(next_url or "lecturer_dashboard")

        return redirect("login")

    return render(request, "login.html", {"form": form})


# ==================================================
# LOGOUT
# ==================================================
def logout_view(request):
    logout(request)
    return redirect("login")


# ==================================================
# STUDENT DASHBOARD
# ==================================================
@login_required
def student_dashboard(request):

    if not is_student(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.filter(student=request.user)

    return render(request, "student_dashboard.html", {
        "total": complaints.count(),
        "pending": complaints.filter(status="pending").count(),
        "resolved": complaints.filter(status="resolved").count(),
        "high_risk": complaints.filter(priority_level="high"),
        "chart_data": list(complaints.values("status").annotate(total=Count("id"))),
        "recent": complaints.order_by("-created_at")[:5],
    })


# ==================================================
# LECTURER DASHBOARD
# ==================================================
@login_required
def lecturer_dashboard(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.all()

    return render(request, "lecturer_dashboard.html", {
        "total": complaints.count(),
        "pending": complaints.filter(status="pending").count(),
        "resolved": complaints.filter(status="resolved").count(),
        "chart_data": list(complaints.values("status").annotate(total=Count("id"))),
        "high_risk": complaints.filter(priority_level="high")[:5],
        "missing_marks": complaints.filter(title__icontains="mark") |
                         complaints.filter(description__icontains="mark"),
        "recent": complaints.order_by("-created_at")[:5],
    })


# ==================================================
# LOGIN ACTIVITY
# ==================================================
@login_required
def login_activity_view(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    activities = LoginActivity.objects.all().order_by("-login_time")

    return render(request, "login_activity.html", {
        "activities": activities
    })


# ==================================================
# LOGIN STATS
# ==================================================
@login_required
def login_stats(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    today = timezone.now().date()

    stats = LoginActivity.objects.filter(
        login_time__date=today
    ).values("role").annotate(total=Count("id"))

    return render(request, "login_stats.html", {
        "stats": stats
    })


# ==================================================
# PEAK HOURS
# ==================================================
@login_required
def peak_hours(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    data = (
        LoginActivity.objects
        .annotate(hour=ExtractHour("login_time"))
        .values("hour")
        .annotate(total=Count("id"))
        .order_by("hour")
    )

    return render(request, "peak_hours.html", {
        "data": data
    })


# ==================================================
# CSV EXPORT
# ==================================================
@login_required
def export_csv(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="login_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Username", "Role", "Login Time"])

    for log in LoginActivity.objects.all():
        writer.writerow([log.user.username, log.role, log.login_time])

    return response


# ==================================================
# PDF EXPORT
# ==================================================
@login_required
def export_pdf(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    activities = LoginActivity.objects.all()

    template = get_template("report.html")
    html = template.render({"activities": activities})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="report.pdf"'

    pisa.CreatePDF(html, dest=response)

    return response


# ==================================================
# NOTIFICATIONS PAGE
# ==================================================
@login_required
def notifications(request):

    notifications = Notification.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "notifications.html", {
        "notifications": notifications
    })


# ==================================================
# NOTIFICATIONS API
# ==================================================
@login_required
def get_notifications(request):

    notifications = Notification.objects.filter(
        user=request.user
    ).order_by("-created_at")

    data = [
        {
            "message": n.message,
            "is_read": n.is_read,
            "time": n.created_at.strftime("%Y-%m-%d %H:%M")
        }
        for n in notifications
    ]

    return JsonResponse(data, safe=False)