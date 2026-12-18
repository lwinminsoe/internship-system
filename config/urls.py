from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("internships.urls")),
    path("api-auth/", include("rest_framework.urls")),  # DRF Browsable API Login
    path("", include("accounts.urls")),
]
