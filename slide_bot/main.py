"""Telegram bot: mavzu → slaydlar soni → dizayn → tayyor .pptx."""
import asyncio
import html
import datetime as dt
import logging
import re
from collections import defaultdict

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from .ai import GenerationError, generate_deck
from .config import config
from .pptx_builder import THEMES, build_pptx

log = logging.getLogger("slide_bot")
dp = Dispatcher()

SLIDE_COUNTS = (5, 8, 10, 12, 15)
# {user_id: (sana, soni)} — kunlik limit (xotirada; qayta ishga tushganda nolga tushadi)
_usage: dict[int, tuple[dt.date, int]] = defaultdict(lambda: (dt.date.today(), 0))
_busy: set[int] = set()


class Form(StatesGroup):
    count = State()
    theme = State()


def _left(uid: int) -> int:
    if not config.daily_limit or uid in config.admin_ids:
        return 10**6
    day, n = _usage[uid]
    if day != dt.date.today():
        return config.daily_limit
    return config.daily_limit - n


def _spend(uid: int) -> None:
    day, n = _usage[uid]
    today = dt.date.today()
    _usage[uid] = (today, (n if day == today else 0) + 1)


def _kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows
    ])


@dp.message(CommandStart())
@dp.message(Command("help"))
async def start(m: Message, state: FSMContext):
    await state.clear()
    limit = f"Kuniga {config.daily_limit} ta taqdimot bepul." if config.daily_limit else ""
    await m.answer(
        "👋 Salom! Men <b>taqdimot (slayd) yasovchi bot</b>man.\n\n"
        "Menga mavzuni yozing — men Claude AI yordamida tayyor <b>PowerPoint (.pptx)</b> "
        "fayl yasab beraman.\n\n"
        "Misollar:\n"
        "• <i>Sun'iy intellektning ta'limdagi o'rni</i>\n"
        "• <i>Amir Temur davlati, 10-sinf uchun</i>\n"
        "• <i>Презентация о вреде курения</i>\n\n"
        f"{limit}\n/cancel — bekor qilish"
    )


@dp.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Bekor qilindi. Yangi mavzu yozishingiz mumkin.")


@dp.message(F.text & ~F.text.startswith("/"))
async def got_topic(m: Message, state: FSMContext):
    topic = m.text.strip()
    if len(topic) < 3:
        return await m.answer("Mavzuni biroz batafsilroq yozing 🙂")
    if len(topic) > 1500:
        return await m.answer("Mavzu juda uzun — 1500 belgigacha qisqartiring.")
    if _left(m.from_user.id) <= 0:
        return await m.answer("⏳ Bugungi bepul limit tugadi. Ertaga yana keling!")

    await state.update_data(topic=topic)
    await state.set_state(Form.count)
    # Mavzu ichida slaydlar soni aytilgan bo'lsa, shuni taklif qilamiz
    rows = [[(str(n), f"cnt:{n}") for n in SLIDE_COUNTS]]
    hint = re.search(r"\b(\d{1,2})\s*(ta\s*)?(slayd|slide|слайд)", topic, re.I)
    if hint and 3 <= int(hint.group(1)) <= 20:
        rows.insert(0, [(f"✅ {hint.group(1)} ta", f"cnt:{hint.group(1)}")])
    await m.answer("📊 Nechta slayd bo'lsin? (muqovadan tashqari)", reply_markup=_kb(rows))


@dp.callback_query(Form.count, F.data.startswith("cnt:"))
async def got_count(c: CallbackQuery, state: FSMContext):
    await state.update_data(count=int(c.data[4:]))
    await state.set_state(Form.theme)
    keys = list(THEMES)
    rows = [[(THEMES[k].name, f"th:{k}") for k in keys[i:i + 2]] for i in range(0, len(keys), 2)]
    await c.message.edit_text("🎨 Dizaynni tanlang:", reply_markup=_kb(rows))
    await c.answer()


@dp.callback_query(Form.theme, F.data.startswith("th:"))
async def got_theme(c: CallbackQuery, state: FSMContext, bot: Bot):
    uid = c.from_user.id
    data = await state.get_data()
    await state.clear()
    await c.answer()
    if uid in _busy:
        return await c.message.answer("⏳ Oldingi taqdimotingiz hali tayyorlanmoqda.")
    if _left(uid) <= 0:
        return await c.message.edit_text("⏳ Bugungi bepul limit tugadi. Ertaga yana keling!")

    theme = c.data[3:]
    await c.message.edit_text(
        f"⚙️ Tayyorlanmoqda: <b>{data['count']}</b> slayd, {THEMES[theme].name}\n"
        "Odatda 30–90 soniya vaqt oladi…"
    )
    _busy.add(uid)
    try:
        async def typing():
            while True:
                await bot.send_chat_action(c.message.chat.id, "upload_document")
                await asyncio.sleep(4)

        ticker = asyncio.create_task(typing())
        try:
            deck = await generate_deck(data["topic"], data["count"])
            pptx = await asyncio.to_thread(build_pptx, deck, theme)
        finally:
            ticker.cancel()
    except GenerationError as e:
        return await c.message.answer(f"❌ {e}")
    except Exception:
        log.exception("generation failed")
        return await c.message.answer("❌ Kutilmagan xato yuz berdi. Qayta urinib ko'ring.")
    finally:
        _busy.discard(uid)

    _spend(uid)
    safe = re.sub(r"[^\w\- ]+", "", deck.title, flags=re.U).strip()[:50] or "taqdimot"
    left = _left(uid)
    tail = f"\nBugun yana {left} ta taqdimot yasashingiz mumkin." if left < 10**5 else ""
    await c.message.answer_document(
        BufferedInputFile(pptx, filename=f"{safe}.pptx"),
        caption=f"✅ <b>{html.escape(deck.title)}</b>\n{len(deck.slides) + 1} slayd. "
                f"Ma'ruzachi izohlari ham qo'shilgan.{tail}\n\nYangi mavzu yozing 👇",
    )


async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if not config.bot_token:
        raise SystemExit("SLIDE_BOT_TOKEN o'rnatilmagan (.env faylini to'ldiring)")
    from aiogram.client.default import DefaultBotProperties
    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode="HTML"))
    log.info("Provider: %s, model: %s", config.provider, config.gemini_model if config.provider == "gemini" else config.model)
    await dp.start_polling(bot)
