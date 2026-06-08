from django import forms
from .models import Complaint
from django.contrib.auth import get_user_model

User = get_user_model()


class ComplaintForm(forms.ModelForm):

    lecturer = forms.ModelChoiceField(
        queryset=User.objects.filter(role="lecturer"),
        required=False
    )

    class Meta:
        model = Complaint
        fields = [
            "title",
            "description",
            "course_code",
            "reg_number",
            "exam_number",
            "booklet_number",
            "lecturer",
            "evidence"
        ]