"""Template access to panel.vocabulary — templates hold no Persian for enum
values, so the wording stays editable in one place."""

from datetime import datetime

from django import template

from panel import vocabulary

register = template.Library()


@register.filter
def duration_fa(start: datetime | None, end: datetime | None) -> str:
    return vocabulary.duration_label(start, end)


@register.filter
def security_alert_fa(alert_type: str) -> str:
    return vocabulary.security_alert_label(alert_type)
