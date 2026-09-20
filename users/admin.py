from django.contrib import admin

from core.admin import jalali_column
from users.models import SecurityAlert, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    date_joined_jalali = jalali_column("date_joined", "تاریخ عضویت")
    last_login_jalali = jalali_column("last_login", "آخرین ورود")

    list_display = (
        "id",
        "username",
        "email",
        "phone",
        "is_active",
        "is_staff",
        "date_joined_jalali",
    )
    list_filter = ("is_active", "is_staff", "is_superuser", "date_joined")
    search_fields = ("username", "email", "phone")
    readonly_fields = ("id", "date_joined_jalali", "last_login_jalali")
    fieldsets = (
        (None, {"fields": ("id", "username", "password")}),
        ("Contact Information", {"fields": ("email", "phone")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("date_joined_jalali", "last_login_jalali")}),
    )


@admin.register(SecurityAlert)
class SecurityAlertAdmin(admin.ModelAdmin):
    """Read-only: alerts are a record of what happened, so nothing here may add,
    edit or remove one. The panel (/panel/alerts/) is the staff-facing view;
    this is the searchable long tail."""

    created_at_jalali = jalali_column("created_at", "زمان")

    list_display = ("created_at_jalali", "type", "identifier", "ip_address")
    list_filter = ("type", "created_at")
    search_fields = ("identifier", "ip_address")
    readonly_fields = ("id", "type", "identifier", "ip_address", "created_at")

    def has_add_permission(self, request) -> bool:
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False
