from datetime import date, timedelta

from dateutil import parser as _dtparser

_WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}


def parse_due(text: str, *, today: date | None = None) -> str:
    """Parse friendly due-date input into an ISO YYYY-MM-DD string.

    Accepts 'today', 'tomorrow', weekday names (next occurrence), and
    anything dateutil can parse. Raises ValueError on failure.
    """
    if today is None:
        today = date.today()
    key = text.strip().lower()

    if key == "today":
        return today.isoformat()
    if key == "tomorrow":
        return (today + timedelta(days=1)).isoformat()
    if key in _WEEKDAYS:
        delta = (_WEEKDAYS[key] - today.weekday()) % 7
        delta = delta or 7  # a named weekday always means the *next* one
        return (today + timedelta(days=delta)).isoformat()

    try:
        return _dtparser.parse(text).date().isoformat()
    except (ValueError, OverflowError) as exc:
        raise ValueError(
            f"Could not understand date {text!r}. Try 'today', 'tomorrow', "
            "a weekday (e.g. 'friday'), or an ISO date (2026-12-25)."
        ) from exc
