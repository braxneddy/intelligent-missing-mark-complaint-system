from accounts.models import User
from .models import CourseAssignment


def assign_lecturer(course_code):

    """
    Finds lecturer responsible for a course.
    """

    assignment = CourseAssignment.objects.filter(
        course_code=course_code
    ).first()

    if assignment:
        return assignment.lecturer

    return None