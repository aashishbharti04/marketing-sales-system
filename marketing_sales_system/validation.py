"""Input validation helpers.

The original system trusted all user input and concatenated it straight into SQL.
Every value that enters the system now passes through these validators, which
both protect against bad data and raise a single, predictable error type.
"""

from __future__ import annotations

import re
from datetime import date, datetime

PHONE_RE = re.compile(r"^\+?[0-9][0-9\-\s]{6,19}$")


class ValidationError(ValueError):
    """Raised when user-supplied input fails validation."""


def required_text(value: str | None, field: str, *, max_length: int = 255) -> str:
    if value is None or not str(value).strip():
        raise ValidationError(f"{field} is required.")
    cleaned = str(value).strip()
    if len(cleaned) > max_length:
        raise ValidationError(f"{field} must be at most {max_length} characters.")
    return cleaned


def positive_int(value, field: str, *, minimum: int = 0, maximum: int | None = None) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field} must be a whole number.") from None
    if number < minimum:
        raise ValidationError(f"{field} must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise ValidationError(f"{field} must be at most {maximum}.")
    return number


def phone_number(value: str | None, field: str = "Mobile number") -> str:
    cleaned = required_text(value, field, max_length=20)
    if not PHONE_RE.match(cleaned):
        raise ValidationError(f"{field} is not a valid phone number.")
    return cleaned


def parse_date(value, field: str = "Date") -> date:
    if isinstance(value, date):
        return value
    cleaned = required_text(value, field, max_length=10)
    try:
        return datetime.strptime(cleaned, "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{field} must be in YYYY-MM-DD format.") from None


def parse_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"yes", "y", "true", "1", "on"}
