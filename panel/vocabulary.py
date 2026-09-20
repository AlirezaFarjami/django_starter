"""Persian words the panel shows.

Model choice labels stay English: those are the API/developer vocabulary and
travel in payloads and logs. The panel is staff-facing Persian, so each value
gets its wording here — one place to edit, and templates hold no Persian for
enum values.

Every lookup falls back to the raw value, so a choice added later shows up
untranslated instead of blank.
"""

from datetime import datetime

from users.types import SecurityAlertType

_SECURITY_ALERT = {
    SecurityAlertType.OTP_LOCKOUT: "قفل کد یکبارمصرف",
    SecurityAlertType.LOGIN_LOCKOUT: "قفل ورود با رمز عبور",
}


def duration_label(start: datetime | None, end: datetime | None) -> str:
    """How long something took, in Persian. Django's `timesince` is close but
    renders English unless the whole project switches language, which would
    also translate the API's error messages."""
    if start is None or end is None:
        return ""
    seconds = int((end - start).total_seconds())
    if seconds < 1:
        return "کمتر از یک ثانیه"
    if seconds < 60:
        # Under a minute is worth seeing as seconds — the vaguer
        # "کمتر از یک دقیقه" reads like "a minute ago" next to a date.
        return f"{seconds} ثانیه"
    minutes = seconds // 60
    days, rest = divmod(minutes, 24 * 60)
    hours, minutes = divmod(rest, 60)
    parts = []
    if days:
        parts.append(f"{days} روز")
    if hours:
        parts.append(f"{hours} ساعت")
    # Minutes are noise next to days; they only sharpen a same-day duration.
    if minutes and not days:
        parts.append(f"{minutes} دقیقه")
    return " و ".join(parts)


def security_alert_label(alert_type: str) -> str:
    return _SECURITY_ALERT.get(alert_type, alert_type)
