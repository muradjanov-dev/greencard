"""Admin buyruqlari:
/queue            — to'langan, topshirilishi kerak bo'lgan arizalar
/review           — cheki tekshirilmagan arizalar
/app ID           — ariza tafsilotlari
/export ID        — avto-to'ldiruvchi uchun ZIP paket
/done ID RAQAM    — topshirildi (skrinshotni rasm sifatida, izohiga shu buyruqni yozib yuborish mumkin)
/reject ID SABAB  — rad etish (masalan, rasm talabga javob bermaydi)
/stats            — statistika
"""
from __future__ import annotations

import html
import re

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, Message

from ..config import Config
from ..db import Database
from ..export import build_package
from ..fields import photo_paths
from ..i18n import t
from ..render import render_review

router = Router(name="admin")

CONF_RE = re.compile(r"^[A-Z0-9]{10,20}$")


def setup(config: Config) -> Router:
    router.message.filter(F.from_user.id.in_(config.admin_ids))
    return router


def _parse_id(command: CommandObject) -> tuple[int | None, str]:
    args = (command.args or "").strip().split(maxsplit=1)
    if not args or not args[0].lstrip("#").isdigit():
        return None, ""
    return int(args[0].lstrip("#")), args[1] if len(args) > 1 else ""


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    await message.answer(html.escape(__doc__))


@router.message(Command("stats"))
async def cmd_stats(message: Message, db: Database):
    stats = await db.stats()
    lines = [f"{t('uz', f'st_{k}')}: <b>{v}</b>" for k, v in sorted(stats.items())]
    await message.answer("📊 Statistika\n" + ("\n".join(lines) or "bo'sh"))


@router.message(Command("queue", "review"))
async def cmd_queue(message: Message, command: CommandObject, db: Database):
    status = "paid" if command.command == "queue" else "review"
    apps = await db.list_by_status(status)
    if not apps:
        return await message.answer("Bo'sh ✨")
    lines = []
    for a in apps:
        name = f"{a.answers.get('main.last_name', '?')} {a.answers.get('main.first_name', '')}"
        lines.append(f"#{a.id} — {html.escape(name)} ({a.updated_at[:16]}) → /app {a.id}")
    await message.answer("\n".join(lines))


@router.message(Command("app"))
async def cmd_app(message: Message, command: CommandObject, db: Database):
    app_id, _ = _parse_id(command)
    app = await db.get_app(app_id) if app_id else None
    if not app:
        return await message.answer("Topilmadi. Foydalanish: /app ID")
    head = (f"Ariza #{app.id} | {app.season} | holat: <b>{app.status}</b>\n"
            f"user_id: <code>{app.user_id}</code>\nTo'lov: {html.escape(app.payment_info or '—')}")
    if app.confirmation:
        head += f"\nConfirmation: <code>{app.confirmation}</code>"
    await message.answer(head)
    for chunk in render_review("uz", app.answers):
        await message.answer(chunk)
    await message.answer(f"Eksport: /export {app.id}")


@router.message(Command("export"))
async def cmd_export(message: Message, command: CommandObject, db: Database):
    app_id, _ = _parse_id(command)
    app = await db.get_app(app_id) if app_id else None
    if not app:
        return await message.answer("Topilmadi. Foydalanish: /export ID")
    missing = [p for p in photo_paths(app.answers) if not db.photo_path(app.id, p).exists()]
    pkg = build_package(db, app)
    note = f"\n⚠️ Rasm topilmadi: {', '.join(missing)}" if missing else ""
    await message.answer_document(
        BufferedInputFile(pkg, filename=f"dv_{app.id}.zip"),
        caption=f"#{app.id}: python -m filler dv_{app.id}.zip{note}",
    )


@router.message(Command("done"))
@router.message(F.photo & F.caption.startswith("/done"))
async def cmd_done(message: Message, bot: Bot, db: Database):
    text = message.text or message.caption or ""
    parts = text.split()
    if len(parts) < 3 or not parts[1].lstrip("#").isdigit():
        return await message.answer("Foydalanish: /done ID CONFIRMATION_NUMBER")
    app_id, conf = int(parts[1].lstrip("#")), parts[2].upper()
    if not CONF_RE.match(conf):
        return await message.answer("❌ Confirmation Number formati g'alati. Tekshirib qayta yuboring.")
    app = await db.get_app(app_id)
    if not app:
        return await message.answer("Topilmadi.")
    await db.set_status(app.id, "done", confirmation=conf)
    lang = await db.get_lang(app.user_id) or "uz"
    await bot.send_message(app.user_id, t(lang, "done", conf=conf))
    if message.photo:
        await bot.send_photo(app.user_id, message.photo[-1].file_id)
    await message.answer(f"✅ #{app.id} topshirildi, foydalanuvchiga yuborildi.")


@router.message(Command("reject"))
async def cmd_reject(message: Message, command: CommandObject, bot: Bot, db: Database):
    app_id, reason = _parse_id(command)
    app = await db.get_app(app_id) if app_id else None
    if not app or not reason:
        return await message.answer("Foydalanish: /reject ID SABAB")
    # Foydalanuvchi tuzatib qayta topshira olishi uchun draft holatiga qaytaramiz.
    await db.set_status(app.id, "draft", note=reason)
    lang = await db.get_lang(app.user_id) or "uz"
    await bot.send_message(app.user_id, t(lang, "rejected", reason=html.escape(reason)))
    await message.answer(f"#{app.id} foydalanuvchiga tuzatish uchun qaytarildi.")
