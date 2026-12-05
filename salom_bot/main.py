"""Salomlashuvchi Telegram bot.

Ishga tushirish:  SALOM_BOT_TOKEN=... python -m salom_bot
(token .env faylidan ham o'qiladi)
"""
from __future__ import annotations

import html
import logging
import os
import ssl
from pathlib import Path

from aiohttp import ClientSession
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import BotCommand, CallbackQuery, MenuButtonWebApp, Message, WebAppInfo

from . import texts

router = Router()
DEFAULT_NAME = "do'stim"
# Web app manzili (https://...). Bo'sh bo'lsa, musiqa tugmasi chiqmaydi.
WEBAPP_URL = os.environ.get("WEBAPP_URL", "").strip() or None


def _name(message: Message | CallbackQuery) -> str | None:
    user = message.from_user
    return html.escape(user.first_name) if user and user.first_name else None


@router.message(CommandStart())
@router.message(F.text == texts.BTN_HELLO)
async def on_start(message: Message) -> None:
    await message.answer(
        texts.greeting(_name(message), texts.now_tashkent().hour),
        reply_markup=texts.main_keyboard(WEBAPP_URL),
    )


@router.message(Command("help"))
@router.message(F.text == texts.BTN_ABOUT)
async def on_about(message: Message) -> None:
    await message.answer(texts.ABOUT_TEXT, reply_markup=texts.main_keyboard(WEBAPP_URL))


@router.message(F.text == texts.BTN_MOOD)
async def on_mood(message: Message) -> None:
    await message.answer("Bugun kayfiyatingiz qanday? 🤔", reply_markup=texts.mood_keyboard())


@router.callback_query(F.data.startswith("mood:"))
async def on_mood_pick(call: CallbackQuery) -> None:
    key = call.data.split(":", 1)[1]
    label, reply = texts.MOODS.get(key, ("", "Tushunmadim 🙃"))
    await call.message.edit_text(f"Siz tanladingiz: {label}\n\n{reply}")
    await call.answer()


@router.message(F.text == texts.BTN_TIME)
async def on_time(message: Message) -> None:
    await message.answer(texts.time_text(texts.now_tashkent()))


@router.message(F.text == texts.BTN_WISH)
async def on_wish(message: Message) -> None:
    await message.answer(texts.random_wish(), reply_markup=texts.wish_keyboard())


@router.callback_query(F.data == "wish:again")
async def on_wish_again(call: CallbackQuery) -> None:
    current = call.message.text
    wish = texts.random_wish()
    while wish == current and len(texts.WISHES) > 1:
        wish = texts.random_wish()
    await call.message.edit_text(wish, reply_markup=texts.wish_keyboard())
    await call.answer()


@router.message()
async def on_other(message: Message) -> None:
    await message.answer(
        f"Salom, {_name(message) or DEFAULT_NAME}! 👋 Pastdagi tugmalardan foydalaning.",
        reply_markup=texts.main_keyboard(WEBAPP_URL),
    )


def _token() -> str:
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "SALOM_BOT_TOKEN" and value.strip():
                os.environ.setdefault("SALOM_BOT_TOKEN", value.strip().strip("\"'"))
    token = os.environ.get("SALOM_BOT_TOKEN", "")
    if not token:
        raise SystemExit("SALOM_BOT_TOKEN topilmadi: .env ga yozing yoki muhit o'zgaruvchisi qilib bering.")
    return token


class EnvProxySession(AiohttpSession):
    """HTTPS_PROXY va SSL_CERT_FILE muhit o'zgaruvchilarini hisobga oladigan sessiya."""

    def __init__(self) -> None:
        super().__init__()
        cafile = os.environ.get("SSL_CERT_FILE")
        if cafile:
            self._connector_init["ssl"] = ssl.create_default_context(cafile=cafile)

    async def create_session(self) -> ClientSession:
        if self._should_reset_connector:
            await self.close()
        if self._session is None or self._session.closed:
            self._session = ClientSession(
                connector=self._connector_type(**self._connector_init), trust_env=True
            )
            self._should_reset_connector = False
        return self._session


def _session() -> AiohttpSession:
    if os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"):
        return EnvProxySession()
    return AiohttpSession()


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    bot = Bot(_token(), session=_session(), default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)
    await bot.set_my_commands([
        BotCommand(command="start", description="Boshlash / salomlashish"),
        BotCommand(command="help", description="Yordam"),
    ])
    if WEBAPP_URL:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="🎵 Musiqa", web_app=WebAppInfo(url=WEBAPP_URL))
        )
    await dp.start_polling(bot)
