from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest


class StudentSerializer(serializers.ModelSerializer):
    """Challenge A: nested, read-only view of the student who owns a request."""
    role = serializers.ReadOnlyField()

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "email", "role"]
        read_only_fields = fields


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = ["id", "student", "company_name", "position",
                  "start_date", "end_date", "status", "created_at"]
        read_only_fields = ["id", "status", "created_at"]
