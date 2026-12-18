from rest_framework import generics
from rest_framework.exceptions import ValidationError
from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    queryset = InternshipRequest.objects.select_related("student")
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        """Challenge B: /api/v1/internships/?status=APPROVED filters by status (case-insensitive)."""
        queryset = super().get_queryset()
        status = self.request.query_params.get("status")
        if status:
            status = status.strip().upper()
            allowed = [value for value, _ in InternshipRequest.STATUS_CHOICES]
            if status not in allowed:
                raise ValidationError({"status": [f"Unknown status. Use one of: {', '.join(allowed)}."]})
            queryset = queryset.filter(status=status)
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.select_related("student")
    serializer_class = InternshipRequestSerializer
