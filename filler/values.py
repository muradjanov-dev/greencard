"""application.json dan formaga kiritiladigan qiymatlar ro'yxatini tayyorlaydi.

Natija: [(kalit, qiymat, shaxs_indeksi), ...]
  kalit — selectors.json dagi kalit ("main.last_name", "person.birth_month" ...)
  shaxs_indeksi — Part Two sahifasidagi tartib raqami (turmush o'rtog'i birinchi,
  keyin farzandlar); selectorlardagi "{n}" o'rniga qo'yiladi.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path


def _date_parts(prefix: str, iso: str) -> list[tuple[str, str]]:
    d = date.fromisoformat(iso)
    return [(f"{prefix}_month", f"{d.month:02d}"), (f"{prefix}_day", f"{d.day:02d}"), (f"{prefix}_year", str(d.year))]


PERSON_ORDER = ["last_name", "first_name", "middle_name", "gender", "birth_date", "birth_city", "birth_country", "photo"]
MAIN_ORDER = [
    "last_name", "first_name", "middle_name", "gender", "birth_date", "birth_city", "birth_country",
    "eligibility_same", "eligibility_country", "photo",
    "in_care_of", "address1", "address2", "city", "region", "postal_code", "address_country",
    "residence_country", "phone", "email", "email_confirm", "education", "marital", "children_count",
    "passport_number", "passport_country", "passport_expiry",
]


def _expand(scope: str, data: dict, order: list[str], photos: Path, photo_name: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for key in order:
        if key == "email_confirm":
            out.append((f"{scope}.email_confirm", data.get("email", "")))
            continue
        if key not in data:
            continue
        value = data[key]
        if key == "birth_date":
            out += [(f"{scope}.{k}", v) for k, v in _date_parts("birth", value)]
        elif key == "passport_expiry":
            out += [(f"{scope}.{k}", v) for k, v in _date_parts("passport_exp", value)]
        elif key == "photo":
            out.append((f"{scope}.photo", str(photos / f"{photo_name}.jpg")))
        else:
            out.append((f"{scope}.{key}", value))
    return out


def form_values(app: dict, photos: Path) -> list[tuple[str, str, int]]:
    values = [(k, v, 0) for k, v in _expand("main", app["main"], MAIN_ORDER, photos, "main.photo")]
    people: list[tuple[dict, str]] = []
    if app.get("spouse"):
        people.append((app["spouse"], "spouse.photo"))
    people += [(child, f"child.{i}.photo") for i, child in enumerate(app.get("children") or [])]
    for n, (person, photo_name) in enumerate(people):
        values += [(k, v, n) for k, v in _expand("person", person, PERSON_ORDER, photos, photo_name)]
    return values


def person_titles(app: dict) -> list[str]:
    titles = ["SPOUSE"] if app.get("spouse") else []
    return titles + [f"CHILD {i + 1}" for i in range(len(app.get("children") or []))]
