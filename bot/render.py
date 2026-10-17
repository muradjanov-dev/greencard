"""Anketani foydalanuvchi/admin uchun matn ko'rinishiga keltirish."""
from __future__ import annotations

import html
import re
from datetime import date

from .fields import Step, build_steps
from .i18n import t


def short_label(lang: str, key: str) -> str:
    text = re.sub(r"<[^>]+>", "", t(lang, f"q_{key}"))
    text = re.split(r"[(:.]", text, maxsplit=1)[0].strip()
    return text[:45]


def section_title(lang: str, step: Step) -> str:
    if step.section == "spouse":
        return t(lang, "sec_spouse")
    if step.section == "child":
        return t(lang, "sec_child", n=step.child_index + 1)
    return t(lang, "sec_main")


def display_value(lang: str, step: Step, value: str | None) -> str:
    if value is None or value == "":
        return t(lang, "no_value")
    f = step.field
    if f.kind == "photo":
        return "📷 ✅"
    if f.kind == "choice":
        return t(lang, f"opt_{f.key}_{f.options.index(value)}")
    if f.kind.startswith("date"):
        return date.fromisoformat(value).strftime("%d.%m.%Y")
    return html.escape(value)


def render_review(lang: str, answers: dict) -> list[str]:
    """Raqamlangan ro'yxat. Telegram limiti (4096) uchun bo'laklarga bo'linadi."""
    lines: list[str] = []
    current = None
    for n, step in enumerate(build_steps(answers), 1):
        title = section_title(lang, step)
        if title != current:
            lines.append(f"\n{title}")
            current = title
        lines.append(f"{n}. {short_label(lang, step.field.key)}: <b>{display_value(lang, step, answers.get(step.path))}</b>")

    chunks, buf = [], ""
    for line in lines:
        if len(buf) + len(line) > 3300:
            chunks.append(buf)
            buf = ""
        buf += line + "\n"
    chunks.append(buf)
    return chunks
