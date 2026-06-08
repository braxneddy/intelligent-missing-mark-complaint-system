from django.contrib import admin

from .models import Course, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("department_name", "school_name")
    search_fields = ("department_name", "school_name")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("course_code", "course_title", "department")
    list_filter = ("department",)
    search_fields = ("course_code", "course_title")
