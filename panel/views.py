"""Staff monitoring panel: read-only Django-template views over account data.

Editing stays in the Django admin; this panel is for watching. Every view is
GET-only and delegates all querying to panel.selectors — a domain app added on
top of this starter follows the same split.
"""

from urllib.parse import urlencode

from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.generic import ListView, TemplateView

from config.constants import PROJECT_NAME
from panel import selectors


def _filter_querystring(**params: str | None) -> str:
    """Active filters as a '&'-prefixed querystring, for pagination links that
    must keep the current filters."""
    active = {name: value for name, value in params.items() if value}
    return f"&{urlencode(active)}" if active else ""


class PanelAccessMixin:
    """Gate every panel page to active staff, reusing the Django admin login
    (same session, no second credential system). never_cache keeps user data
    out of shared/browser caches after logout."""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(project_name=PROJECT_NAME, today=timezone.localdate())
        return context

    @method_decorator([staff_member_required, never_cache])
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class DashboardView(PanelAccessMixin, TemplateView):
    template_name = "panel/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["stats"] = selectors.overview_stats()
        context["recent_users"] = selectors.user_monitor_list()[:10]
        context["recent_alerts"] = selectors.security_alert_list()[:5]
        return context


class UserListView(PanelAccessMixin, ListView):
    template_name = "panel/user_list.html"
    context_object_name = "users"
    paginate_by = 25

    def get_queryset(self):
        return selectors.user_monitor_list(
            query=self.request.GET.get("q", "").strip() or None
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["current_query"] = self.request.GET.get("q", "").strip()
        context["querystring"] = _filter_querystring(q=context["current_query"])
        return context


class UserDetailView(PanelAccessMixin, TemplateView):
    template_name = "panel/user_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["monitored_user"] = selectors.get_monitored_user(self.kwargs["pk"])
        return context


class AlertListView(PanelAccessMixin, ListView):
    """Auth lockouts: which identifier got locked, from which IP, when. No
    filters — searching them by identifier/IP is the Django admin's job."""

    template_name = "panel/alert_list.html"
    context_object_name = "alerts"
    paginate_by = 25

    def get_queryset(self):
        return selectors.security_alert_list()
