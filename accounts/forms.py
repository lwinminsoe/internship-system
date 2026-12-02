from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, InternshipRequest

FACULTIES = [(name, name) for name in ("Digital Technology", "Business Administration", "Engineering", "Design")]


class RegistrationForm(UserCreationForm):
    faculty = forms.ChoiceField(choices=FACULTIES)
    student_id = forms.CharField(max_length=10)
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "student_id", "faculty")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "email")


class RequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ("company_name", "position")
