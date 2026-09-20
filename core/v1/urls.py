"""
API v1 URL configuration for core app.
"""

from django.urls import include, path

from . import views

app_name = "core_v1"

urlpatterns = [
    path("health/", views.health_check, name="health-check"),
    path("auth/", include("users.v1.urls")),
    # Add more v1 API endpoints here as needed
]
