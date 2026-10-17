"""DV anketasining sxemasi.

Anketa yassi lug'at sifatida saqlanadi: kalitlar "main.last_name",
"spouse.photo", "child.0.birth_date" ko'rinishida. build_steps() joriy
javoblarga qarab qaysi savollar berilishi kerakligini qaytaradi
(masalan, turmush o'rtog'i bo'lmasa — spouse.* savollari yo'q).
"""
from __future__ import annotations

from dataclasses import dataclass, field

# Rasmiy formadagi variantlar (qiymat = formadagi inglizcha matn).
GENDERS = ["Male", "Female"]

EDUCATION = [
    "Primary school only",
    "Some high school, no diploma",
    "High school diploma",
    "Vocational school",
    "Some university courses",
    "University degree",
    "Some graduate-level courses",
    "Master's degree",
    "Some doctorate-level courses",
    "Doctorate",
]

MARITAL = [
    "Unmarried",
    "Married and my spouse is NOT a U.S. citizen or U.S. LPR",
    "Married and my spouse IS a U.S. citizen or U.S. LPR",
    "Divorced",
    "Widowed",
    "Legally separated",
]

# Bu holatlarda turmush o'rtog'i anketaga kiritilishi shart.
MARITAL_WITH_SPOUSE = {MARITAL[1], MARITAL[5]}

YES_NO = ["Yes", "No"]

MAX_CHILDREN = 15


@dataclass(frozen=True)
class Field:
    key: str            # masalan "last_name"
    kind: str           # latin | date_past | date_future | choice | photo | int | email | phone | passport
    options: list[str] = field(default_factory=list)
    optional: bool = False


PERSON_FIELDS = [
    Field("last_name", "latin"),
    Field("first_name", "latin"),
    Field("middle_name", "latin", optional=True),
    Field("gender", "choice", GENDERS),
    Field("birth_date", "date_past"),
    Field("birth_city", "latin"),
    Field("birth_country", "latin"),
    Field("photo", "photo"),
]

MAIN_FIELDS = [
    Field("last_name", "latin"),
    Field("first_name", "latin"),
    Field("middle_name", "latin", optional=True),
    Field("gender", "choice", GENDERS),
    Field("birth_date", "date_past"),
    Field("birth_city", "latin"),
    Field("birth_country", "latin"),
    Field("eligibility_same", "choice", YES_NO),
    Field("eligibility_country", "latin"),       # faqat eligibility_same == "No"
    Field("passport_number", "passport"),
    Field("passport_country", "latin"),
    Field("passport_expiry", "date_future"),
    Field("photo", "photo"),
    Field("in_care_of", "latin", optional=True),
    Field("address1", "latin"),
    Field("address2", "latin", optional=True),
    Field("city", "latin"),
    Field("region", "latin"),
    Field("postal_code", "latin", optional=True),
    Field("address_country", "latin"),
    Field("residence_country", "latin"),
    Field("phone", "phone", optional=True),
    Field("email", "email"),
    Field("education", "choice", EDUCATION),
    Field("marital", "choice", MARITAL),
    Field("children_count", "int"),
]


@dataclass(frozen=True)
class Step:
    path: str           # "main.email", "spouse.photo", "child.1.gender"
    field: Field

    @property
    def section(self) -> str:
        return self.path.split(".")[0]

    @property
    def child_index(self) -> int | None:
        parts = self.path.split(".")
        return int(parts[1]) if parts[0] == "child" else None


def build_steps(answers: dict) -> list[Step]:
    steps: list[Step] = []
    for f in MAIN_FIELDS:
        if f.key == "eligibility_country" and answers.get("main.eligibility_same") != "No":
            continue
        steps.append(Step(f"main.{f.key}", f))

    if answers.get("main.marital") in MARITAL_WITH_SPOUSE:
        steps += [Step(f"spouse.{f.key}", f) for f in PERSON_FIELDS]

    count = int(answers.get("main.children_count") or 0)
    for i in range(count):
        steps += [Step(f"child.{i}.{f.key}", f) for f in PERSON_FIELDS]
    return steps


def next_step(answers: dict) -> Step | None:
    for step in build_steps(answers):
        if step.path not in answers:
            return step
    return None


def clean_answers(answers: dict) -> dict:
    """Endi kerak bo'lmagan javoblarni olib tashlaydi (masalan, bolalar soni kamaytirilganda)."""
    valid = {s.path for s in build_steps(answers)}
    return {k: v for k, v in answers.items() if k in valid}


def is_complete(answers: dict) -> bool:
    return next_step(answers) is None


def photo_paths(answers: dict) -> list[str]:
    return [s.path for s in build_steps(answers) if s.field.kind == "photo"]


def to_structured(answers: dict) -> dict:
    """Yassi javoblarni avto-to'ldiruvchi uchun ichma-ich JSON ga aylantiradi."""
    answers = clean_answers(answers)
    out: dict = {"main": {}, "spouse": None, "children": []}
    count = int(answers.get("main.children_count") or 0)
    out["children"] = [{} for _ in range(count)]
    for path, value in answers.items():
        parts = path.split(".")
        if parts[0] == "main":
            out["main"][parts[1]] = value
        elif parts[0] == "spouse":
            out["spouse"] = out["spouse"] or {}
            out["spouse"][parts[1]] = value
        elif parts[0] == "child":
            out["children"][int(parts[1])][parts[2]] = value
    return out
