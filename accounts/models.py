from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    student_id = models.CharField(max_length=10, blank=True, null=True)
    faculty = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or 'User'})"

    @property
    def role(self):
        groups = set(self.groups.values_list("name", flat=True))
        if self.is_superuser or "Admin" in groups:
            return "Admin"
        return next((role for role in ("Lecturer", "Student") if role in groups), "Unassigned")


class InternshipRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending"
        APPROVED = "Approved"
        REJECTED = "Rejected"

    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="requests")
    company_name = models.CharField(max_length=150)
    position = models.CharField(max_length=150)
    status = models.CharField(max_length=10, choices=Status, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.position} at {self.company_name}"
