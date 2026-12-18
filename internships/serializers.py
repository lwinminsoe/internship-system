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

    def validate(self, attrs):
        """Challenge C: start_date must be strictly earlier than end_date.

        On PATCH only one date may be sent, so the other comes from the stored record.
        """
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and start >= end:
            raise serializers.ValidationError({"end_date": ["end_date must be later than start_date."]})
        return attrs
