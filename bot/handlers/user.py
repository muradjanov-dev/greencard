from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from ..config import Config
from ..db import Database
from ..i18n import LANGS, t
from .form import resume

router = Router(name="user")


def lang_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=f"lang|{code}")] for code, label in LANGS.items()
    ])


@router.message(CommandStart())
@router.message(Command("lang"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(t("uz", "choose_lang"), reply_markup=lang_kb())


@router.callback_query(F.data.startswith("lang|"))
async def on_lang(call: CallbackQuery, db: Database):
    lang = call.data.split("|", 1)[1]
    if lang not in LANGS:
        return await call.answer()
    await db.set_lang(call.from_user.id, lang, call.from_user.username)
    await call.message.edit_text(LANGS[lang])
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t(lang, "btn_agree"), callback_data="agree")]])
    await call.message.answer(t(lang, "welcome"), reply_markup=kb)
    await call.answer()


@router.callback_query(F.data == "agree")
async def on_agree(call: CallbackQuery, state: FSMContext, db: Database, config: Config):
    await call.message.edit_reply_markup(reply_markup=None)
    lang = await db.get_lang(call.from_user.id) or "uz"
    await resume(call.message, call.from_user.id, lang, state, db, config)
    await call.answer()


@router.message(Command("new"))
async def cmd_new(message: Message, state: FSMContext, db: Database, config: Config, lang: str):
    await resume(message, message.from_user.id, lang, state, db, config)


@router.message(Command("status"))
async def cmd_status(message: Message, db: Database, lang: str):
    app = await db.get_last_app(message.from_user.id)
    if not app:
        return await message.answer(t(lang, "status_none"))
    text = t(lang, "status", id=app.id, status=t(lang, f"st_{app.status}"))
    if app.confirmation:
        text += f"\nConfirmation Number: <code>{app.confirmation}</code>"
    await message.answer(text)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, lang: str):
    await state.clear()
    await message.answer(t(lang, "cancelled"))


@router.message(Command("deletedata"))
async def cmd_delete(message: Message, state: FSMContext, db: Database, lang: str):
    await state.clear()
    await db.delete_user_data(message.from_user.id)
    await message.answer(t(lang, "deleted"))


@router.message(Command("help"))
async def cmd_help(message: Message, lang: str):
    await message.answer(t(lang, "help"))
