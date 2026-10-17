"""Javoblarni tekshirish. Har bir funksiya (qiymat, xato_kaliti) qaytaradi:
xato bo'lmasa xato_kaliti None bo'ladi."""
from __future__ import annotations

import re
from datetime import date, datetime

from .fields import MAX_CHILDREN, Field

LATIN_RE = re.compile(r"^[A-Za-z0-9 .,'\-/#()]+$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9 ()\-]{7,20}$")
PASSPORT_RE = re.compile(r"^[A-Z0-9]{5,15}$")

# Ko'p uchraydigan o'zbekcha belgilarni lotinga moslab qo'yamiz (Oʻ, gʻ, ʼ).
_REPLACE = str.maketrans({"ʻ": "'", "ʼ": "'", "‘": "'", "’": "'", "`": "'"})


def parse_date(text: str) -> date | None:
    text = text.strip()
    for fmt in ("%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def years_between(start: date, end: date) -> int:
    return end.year - start.year - ((end.month, end.day) < (start.month, start.day))


def validate(field: Field, text: str, today: date | None = None,
             child: bool = False) -> tuple[str | None, str | None]:
    today = today or date.today()
    text = text.strip().translate(_REPLACE)
    kind = field.kind

    if kind == "latin":
        if not LATIN_RE.match(text):
            return None, "err_latin"
        if len(text) > 100:
            return None, "err_too_long"
        return re.sub(r"\s+", " ", text).upper() if field.key.endswith("name") else text, None

    if kind in ("date_past", "date_future"):
        d = parse_date(text)
        if not d:
            return None, "err_date"
        if kind == "date_past":
            if d >= today or d.year < 1900:
                return None, "err_date_past"
            if child and years_between(d, today) >= 21:
                return None, "err_child_age"
        elif d <= today:
            return None, "err_passport_expired"
        return d.isoformat(), None

    if kind == "int":
        if not text.isdigit() or int(text) > MAX_CHILDREN:
            return None, "err_int"
        return str(int(text)), None

    if kind == "email":
        return (text.lower(), None) if EMAIL_RE.match(text) else (None, "err_email")

    if kind == "phone":
        return (text, None) if PHONE_RE.match(text) else (None, "err_phone")

    if kind == "passport":
        value = text.replace(" ", "").upper()
        return (value, None) if PASSPORT_RE.match(value) else (None, "err_passport")

    raise ValueError(f"validate() {kind} turini qo'llamaydi")
