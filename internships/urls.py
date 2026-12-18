from django.urls import path
from .views import InternshipRequestDetailView, InternshipRequestListCreateView
from .views_apiview import InternshipRequestListAPIView

urlpatterns = [
    path("api/v1/internships/", InternshipRequestListCreateView.as_view(), name="internship-list-create"),
    path("api/v1/internships/<int:pk>/", InternshipRequestDetailView.as_view(), name="internship-detail"),
    # Part 3 APIView version of the list endpoint, kept for the APIView vs Generic Views comparison.
    path("api/v1/apiview/internships/", InternshipRequestListAPIView.as_view(), name="internship-list-apiview"),
]
