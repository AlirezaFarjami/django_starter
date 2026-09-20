from django.urls import path

from panel.views import (
    AlertListView,
    DashboardView,
    UserDetailView,
    UserListView,
)

app_name = "panel"

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("users/", UserListView.as_view(), name="user-list"),
    path("users/<uuid:pk>/", UserDetailView.as_view(), name="user-detail"),
    path("alerts/", AlertListView.as_view(), name="alert-list"),
]
