from datetime import date

import pytest

from todotoday.dates import parse_due


REF = date(2026, 8, 19)  # a Wednesday


def test_today():
    assert parse_due("today", today=REF) == "2026-08-19"


def test_tomorrow():
    assert parse_due("tomorrow", today=REF) == "2026-08-20"


def test_weekday_next_occurrence():
    # Wed -> next Friday is 2026-08-21
    assert parse_due("friday", today=REF) == "2026-08-21"


def test_same_weekday_rolls_to_next_week():
    # Wed -> "wednesday" means next Wednesday, not today
    assert parse_due("wednesday", today=REF) == "2026-08-26"


def test_iso_date():
    assert parse_due("2026-12-25", today=REF) == "2026-12-25"


def test_invalid_raises_valueerror():
    with pytest.raises(ValueError):
        parse_due("not a date", today=REF)
