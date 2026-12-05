"""Salomlashuvchi bot matnlari va tugmalari (sof funksiyalar — test qilish oson)."""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

TASHKENT = timezone(timedelta(hours=5))

BTN_HELLO = "👋 Salom"
BTN_MOOD = "😊 Kayfiyat"
BTN_TIME = "🕒 Vaqt"
BTN_WISH = "🌟 Tilak"
BTN_ABOUT = "ℹ️ Bot haqida"
BTN_MUSIC = "🎵 Sokin musiqa"

WISHES = [
    "Bugungi kuningiz omadli o'tsin! 🍀",
    "Barcha rejalaringiz amalga oshsin! 🚀",
    "Kulgingiz hech qachon so'nmasin! 😄",
    "Sog'-salomat bo'ling, ishlaringiz yurishsin! 💪",
    "Bugun ajoyib narsa sodir bo'ladi — ishonavering! ✨",
]

MOODS = {
    "great": ("🤩 Zo'r", "Ajoyib! Shu kayfiyat kun bo'yi saqlansin! 🎉"),
    "ok": ("🙂 Yaxshi", "Yaxshi — bu ham zo'r! Kun davomida yanada yaxshilanadi. 😊"),
    "tired": ("😴 Charchadim", "Biroz dam oling, bir piyola choy iching. ☕ Siz bunga loyiqsiz!"),
    "sad": ("😔 Yomon", "Xafa bo'lmang, hammasi o'tib ketadi. 🤗 Men siz bilanman!"),
}


def now_tashkent() -> datetime:
    return datetime.now(TASHKENT)


def time_greeting(hour: int) -> str:
    if 5 <= hour < 12:
        return "Xayrli tong ☀️"
    if 12 <= hour < 18:
        return "Xayrli kun 🌤"
    if 18 <= hour < 23:
        return "Xayrli kech 🌇"
    return "Xayrli tun 🌙"


def greeting(name: str | None, hour: int) -> str:
    who = name or "do'stim"
    return (
        f"{time_greeting(hour)}, <b>{who}</b>!\n\n"
        "Assalomu alaykum! Men sizni salomlashuvchi botman. 🤖\n"
        "Pastdagi tugmalardan birini tanlang 👇"
    )


def time_text(now: datetime) -> str:
    return f"🕒 Toshkent vaqti: <b>{now:%H:%M}</b>\n📅 Sana: <b>{now:%d.%m.%Y}</b>"


def random_wish(rng: random.Random | None = None) -> str:
    return (rng or random).choice(WISHES)


ABOUT_TEXT = (
    "ℹ️ <b>Salom bot</b>\n\n"
    "Men sizni kun vaqtiga qarab salomlashaman, kayfiyatingizni so'rayman "
    "va yaxshi tilaklar aytaman.\n\n"
    "Buyruqlar:\n/start — boshlash\n/help — yordam"
)


def main_keyboard(webapp_url: str | None = None) -> ReplyKeyboardMarkup:
    last = [KeyboardButton(text=BTN_ABOUT)]
    if webapp_url:
        last.insert(0, KeyboardButton(text=BTN_MUSIC, web_app=WebAppInfo(url=webapp_url)))
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_HELLO), KeyboardButton(text=BTN_MOOD)],
            [KeyboardButton(text=BTN_TIME), KeyboardButton(text=BTN_WISH)],
            last,
        ],
        resize_keyboard=True,
        input_field_placeholder="Tugmani tanlang…",
    )


def mood_keyboard() -> InlineKeyboardMarkup:
    items = list(MOODS.items())
    rows = [
        [InlineKeyboardButton(text=label, callback_data=f"mood:{key}") for key, (label, _) in items[i:i + 2]]
        for i in range(0, len(items), 2)
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def wish_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔄 Yana bitta tilak", callback_data="wish:again")]]
    )
