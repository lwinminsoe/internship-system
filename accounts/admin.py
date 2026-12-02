from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from .models import CustomUser, InternshipRequest


class CreateUser(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = CustomUser


class EditUser(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = CustomUser


@admin.register(CustomUser)
class CampusUserAdmin(UserAdmin):
    form = EditUser
    add_form = CreateUser
    fieldsets = UserAdmin.fieldsets + (("University", {"fields": ("student_id", "faculty")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("University", {"fields": ("student_id", "faculty")}),)
    list_display = ("username", "email", "student_id", "faculty", "role", "is_staff")


@admin.register(InternshipRequest)
class RequestAdmin(admin.ModelAdmin):
    list_display = ("company_name", "position", "student", "status", "created_at")
    list_filter = ("status", "student__faculty")
    search_fields = ("company_name", "position", "student__username")
