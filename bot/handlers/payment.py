"""To'lov: Telegram Payments (Click/Payme provider tokeni bilan) yoki
qo'lda — kartaga o'tkazma + chek skrinshoti, admin tasdiqlaydi."""
from __future__ import annotations

import html

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice, Message, PreCheckoutQuery,
)

from ..config import Config
from ..db import Application, Database
from ..i18n import t
from ..states import Form

router = Router(name="payment")


async def start_payment(message: Message, app: Application, lang: str, state: FSMContext, config: Config):
    await message.answer(t(lang, "submitted", id=app.id, price=config.price_text(lang)))
    if config.payment_provider_token:
        await state.clear()
        await message.answer_invoice(
            title=t(lang, "pay_title"),
            description=t(lang, "pay_desc", id=app.id),
            payload=f"app:{app.id}",
            provider_token=config.payment_provider_token,
            currency="UZS",
            prices=[LabeledPrice(label=t(lang, "pay_title"), amount=config.price_uzs * 100)],
        )
    else:
        await state.set_state(Form.receipt)
        await state.update_data(app_id=app.id)
        await message.answer(t(lang, "pay_manual", price=config.price_text(lang), card=config.payment_card))


async def notify_admins(bot: Bot, config: Config, text: str, **kwargs):
    for admin_id in config.admin_ids:
        try:
            await bot.send_message(admin_id, text, **kwargs)
        except Exception:  # noqa: BLE001 - admin botni bloklagan bo'lishi mumkin
            pass


# --- Telegram Payments ---

@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery, db: Database):
    app_id = int(query.invoice_payload.split(":")[1])
    app = await db.get_app(app_id)
    ok = bool(app and app.user_id == query.from_user.id and app.status == "submitted")
    await query.answer(ok=ok, error_message=None if ok else "Application is not awaiting payment")


@router.message(F.successful_payment)
async def on_paid(message: Message, bot: Bot, db: Database, config: Config, lang: str):
    sp = message.successful_payment
    app_id = int(sp.invoice_payload.split(":")[1])
    info = f"telegram:{sp.provider_payment_charge_id}:{sp.total_amount / 100:.0f} {sp.currency}"
    await db.set_status(app_id, "paid", payment_info=info)
    await message.answer(t(lang, "paid"))
    await notify_admins(bot, config, f"💰 #{app_id} to'landi ({html.escape(info)}). Navbat: /queue")


# --- Qo'lda to'lov (chek) ---

@router.message(Form.receipt, F.photo | F.document)
async def on_receipt(message: Message, bot: Bot, state: FSMContext, db: Database, config: Config, lang: str):
    data = await state.get_data()
    app = await db.get_app(data["app_id"])
    if not app or app.status != "submitted":
        return await state.clear()
    await db.set_status(app.id, "review")
    await state.clear()
    await message.answer(t(lang, "receipt_received"))

    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"pay|ok|{app.id}"),
        InlineKeyboardButton(text="❌ Rad etish", callback_data=f"pay|no|{app.id}"),
    ]])
    user = message.from_user
    caption = (f"🧾 Chek: ariza #{app.id}\n{html.escape(user.full_name)} "
               f"(@{user.username or '—'}, id {user.id})\nSumma: {config.price_text()}")
    for admin_id in config.admin_ids:
        try:
            await message.copy_to(admin_id)
            await bot.send_message(admin_id, caption, reply_markup=kb)
        except Exception:  # noqa: BLE001
            pass


@router.message(Form.receipt, F.text & ~F.text.startswith("/"))
async def on_receipt_text(message: Message, config: Config, lang: str):
    await message.answer(t(lang, "pay_manual", price=config.price_text(lang), card=config.payment_card))


@router.callback_query(F.data.startswith("pay|"))
async def on_pay_decision(call: CallbackQuery, bot: Bot, db: Database, config: Config):
    if call.from_user.id not in config.admin_ids:
        return await call.answer()
    _, decision, app_id = call.data.split("|")
    app = await db.get_app(int(app_id))
    if not app or app.status != "review":
        await call.message.edit_reply_markup(reply_markup=None)
        return await call.answer("Allaqachon ko'rib chiqilgan", show_alert=True)

    user_lang = await db.get_lang(app.user_id) or "uz"
    if decision == "ok":
        await db.set_status(app.id, "paid", payment_info=f"manual:admin {call.from_user.id}")
        await bot.send_message(app.user_id, t(user_lang, "paid"))
        result = "✅ tasdiqlandi"
    else:
        # Qayta chek yuborishi uchun "submitted" holatiga qaytaramiz.
        await db.set_status(app.id, "submitted")
        await bot.send_message(app.user_id, t(user_lang, "pay_rejected") + "\n/new")
        result = "❌ rad etildi"
    await call.message.edit_text(f"{call.message.html_text}\n\n{result} — {html.escape(call.from_user.full_name)}")
    await call.answer()
