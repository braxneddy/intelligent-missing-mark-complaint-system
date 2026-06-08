# ==================================================
# COMPLAINTS VIEWS (FINAL INTELLIGENT SYSTEM)
# ==================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.db.models import Count
from django.template.loader import get_template
from django.contrib.auth import get_user_model

from xhtml2pdf import pisa
import csv

from .models import Complaint, CourseAssignment
from .forms import ComplaintForm
from .services import get_peak_hours, system_status

from accounts.models import Notification, LoginActivity

User = get_user_model()


# ==================================================
# ROLE HELPERS
# ==================================================
def is_student(user):
    return user.is_authenticated and getattr(user, "role", None) == "student"


def is_staff_role(user):
    return user.is_authenticated and getattr(user, "role", None) in ["lecturer", "admin"]


# ==================================================
# DASHBOARD (SYSTEM OVERVIEW)
# ==================================================
@login_required
def dashboard(request):

    complaints = Complaint.objects.all().order_by("-created_at")[:10]
    stats = system_status()
    peak_hours_data = get_peak_hours()

    peak_hour = None
    if peak_hours_data:
        peak_hour = {
            "hour": peak_hours_data[0][0],
            "count": peak_hours_data[0][1]
        }

    activities = LoginActivity.objects.all().order_by("-login_time")[:10]

    role_counts = {}
    for u in User.objects.all():
        role = getattr(u, "role", "unknown")
        role_counts[role] = role_counts.get(role, 0) + 1

    most_common_role = max(role_counts, key=role_counts.get) if role_counts else "N/A"

    return render(request, "dashboard.html", {
        "complaints": complaints,
        "stats": stats,
        "peak_hours": peak_hours_data,
        "peak_hour": peak_hour,
        "activities": activities,
        "total_users": User.objects.count(),
        "most_common_role": most_common_role,
    })


# ==================================================
# STUDENT SUBMIT COMPLAINT
# ==================================================
@login_required
def submit_complaint(request):

    if not is_student(request.user):
        return HttpResponse("Unauthorized", status=403)

    form = ComplaintForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        complaint = form.save(commit=False)
        complaint.student = request.user
        complaint.status = "pending"

        assignment = CourseAssignment.objects.filter(
            course_code=complaint.course_code
        ).first()

        complaint.lecturer = assignment.lecturer if assignment else None
        complaint.save()

        return redirect("student_complaints")

    return render(request, "submit_complaint.html", {"form": form})


# ==================================================
# STUDENT COMPLAINTS
# ==================================================
@login_required
def student_complaints(request):

    if not is_student(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.filter(student=request.user).order_by("-created_at")

    return render(request, "student_complaints.html", {
        "complaints": complaints
    })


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
        "rejected": complaints.filter(status="rejected").count(),
        "recent": complaints.order_by("-created_at")[:5],
    })


# ==================================================
# LECTURER DASHBOARD (INTELLIGENCE CORE)
# ==================================================
@login_required
def lecturer_dashboard(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.filter(
        lecturer=request.user
    ).select_related("student")

    # Urgent complaints
    urgent = complaints.filter(
        risk_score__gte=70
    ).order_by("-risk_score")

    # Missing marks cases
    missing_marks = complaints.filter(
        auto_category="missing_marks"
    )

    # Priority summary
    summary = {
        "high": complaints.filter(priority_level="high").count(),
        "medium": complaints.filter(priority_level="medium").count(),
        "low": complaints.filter(priority_level="low").count(),
    }

    # Duplicate complaint detection
    duplicates = {}

    for complaint in complaints:
        key = f"{complaint.student_id}_{complaint.course_code}"

        if key not in duplicates:
            duplicates[key] = []

        duplicates[key].append(complaint)

    duplicates = {
        k: v
        for k, v in duplicates.items()
        if len(v) > 1
    }

    return render(request, "lecturer_dashboard.html", {
        # KPI cards
        "total": complaints.count(),
        "pending": complaints.filter(status="pending").count(),
        "resolved": complaints.filter(status="resolved").count(),
        "rejected": complaints.filter(status="rejected").count(),

        # Intelligence panels
        "urgent": urgent,
        "missing_marks": missing_marks,
        "duplicates": duplicates,
        "summary": summary,

        # Recent complaints
        "recent": complaints.order_by("-created_at")[:10],

        # Chart data
        "chart_data": list(
            complaints.values("status").annotate(total=Count("id"))
        ),
    })


# ==================================================
# LECTURER REVIEW PAGE (IMPORTANT UPGRADE)
# ==================================================
@login_required
def review_complaint(request, pk):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaint = get_object_or_404(Complaint, pk=pk)

    # only assigned lecturer or admin
    if request.user.role != "admin" and complaint.lecturer != request.user:
        return HttpResponse("Forbidden", status=403)

    if request.method == "POST":
        complaint.lecturer_remarks = request.POST.get("remarks")
        complaint.updated_marks = request.POST.get("marks")
        complaint.lecturer_decision = request.POST.get("decision")

        # optional auto status sync
        if complaint.lecturer_decision == "resolved":
            complaint.status = "resolved"
        elif complaint.lecturer_decision == "rejected":
            complaint.status = "rejected"

        complaint.save()
        return redirect("lecturer_dashboard")

    return render(request, "review_complaint.html", {
        "complaint": complaint
    })


# ==================================================
# LECTURER COMPLAINT LIST
# ==================================================
@login_required
def lecturer_complaints(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.filter(
        lecturer=request.user
    ).order_by("-created_at")

    return render(request, "lecturer_complaints.html", {
        "complaints": complaints
    })


# ==================================================
# UPDATE STATUS (LEGACY SUPPORT)
# ==================================================
@login_required
def update_complaint_status(request, pk, status):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaint = get_object_or_404(Complaint, pk=pk)

    if complaint.lecturer != request.user:
        return HttpResponse("Forbidden", status=403)

    if status in ["pending", "resolved", "rejected"]:
        complaint.status = status
        complaint.save()

    return redirect("lecturer_dashboard")


# ==================================================
# ACTION ENGINE (FIXED - NO MORE ERROR)
# ==================================================
@login_required
def complaint_action(request, pk, action):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaint = get_object_or_404(Complaint, pk=pk)

    if request.user.role != "admin" and complaint.lecturer != request.user:
        return HttpResponse("Forbidden", status=403)

    if action == "resolve":
        complaint.status = "resolved"
    elif action == "reject":
        complaint.status = "rejected"
    elif action == "pending":
        complaint.status = "pending"
    else:
        return HttpResponse("Invalid action", status=400)

    complaint.save()
    return redirect("lecturer_dashboard")


# ==================================================
# EXPORT PDF
# ==================================================
@login_required
def export_complaints_pdf(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.filter(lecturer=request.user)

    template = get_template("complaints_pdf.html")
    html = template.render({"complaints": complaints})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="complaints.pdf"'

    pisa.CreatePDF(html, dest=response)
    return response


# ==================================================
# EXPORT CSV
# ==================================================
@login_required
def export_complaints_csv(request):

    if not is_staff_role(request.user):
        return HttpResponse("Unauthorized", status=403)

    complaints = Complaint.objects.filter(lecturer=request.user)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="complaints.csv"'

    writer = csv.writer(response)
    writer.writerow(["Student", "Course", "Title", "Priority", "Status", "Date"])

    for c in complaints:
        writer.writerow([
            c.student.username,
            c.course_code,
            c.title,
            c.priority_level,
            c.status,
            c.created_at
        ])

    return response


# ==================================================
# NOTIFICATIONS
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
# NOTIFICATION API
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