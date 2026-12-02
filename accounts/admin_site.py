from django.contrib.admin import AdminSite
from django.contrib.admin.apps import AdminConfig


class CampusSite(AdminSite):
    site_header = "Campus Placement Office"

    def has_permission(self, request):
        user = request.user
        return user.is_active and (user.is_staff or user.groups.filter(name="Admin").exists())


class CampusAdminConfig(AdminConfig):
    default_site = "accounts.admin_site.CampusSite"
