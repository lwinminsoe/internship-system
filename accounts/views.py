from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProfileForm, RegistrationForm, RequestForm
from .models import CustomUser, InternshipRequest


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            user.groups.add(Group.objects.get(name="Student"))
        messages.success(request, "Account created. Sign in to your student dashboard.")
        return redirect("login")
    return render(request, "form.html", {"form": form, "title": "Create a student account", "action": "Register"})


@login_required
def profile(request):
    form = ProfileForm(request.POST if request.method == "POST" else None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("profile")
    return render(request, "profile.html", {"form": form})


def review_scope(user):
    records = InternshipRequest.objects.select_related("student")
    if user.is_superuser:
        return records
    if not user.groups.filter(name="Lecturer").exists():
        raise PermissionDenied
    return records.filter(student__faculty=user.faculty) if user.faculty else records.none()


@login_required
def dashboard(request):
    role = request.user.role
    if role == "Admin":
        records = InternshipRequest.objects.select_related("student")
    elif role == "Lecturer":
        records = review_scope(request.user)
    elif role == "Student":
        records = request.user.requests.all()
    else:
        raise PermissionDenied
    return render(request, "dashboard.html", {"records": records, "role": role, "user_count":
        CustomUser.objects.count() if role == "Admin" else None})


@login_required
def lecturer_dashboard(request):
    return render(request, "dashboard.html", {"records": review_scope(request.user), "role": "Lecturer"})


@login_required
def create_request(request):
    if request.user.role != "Student":
        raise PermissionDenied
    form = RequestForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.student = request.user
        item.save()
        messages.success(request, "Request submitted for faculty review.")
        return redirect("dashboard")
    return render(request, "form.html", {"form": form, "title": "New internship request", "action": "Submit request"})


@login_required
@require_POST
def review(request, pk):
    records = review_scope(request.user)
    get_object_or_404(records, pk=pk)
    decision = request.POST.get("status")
    if decision not in (InternshipRequest.Status.APPROVED, InternshipRequest.Status.REJECTED):
        from django.http import HttpResponseBadRequest
        return HttpResponseBadRequest("Select Approve or Reject.")
    if records.filter(pk=pk, status=InternshipRequest.Status.PENDING).update(status=decision):
        messages.success(request, "Decision saved.")
    else:
        messages.info(request, "This request has already been reviewed.")
    return redirect("lecturer")
