from __future__ import annotations

import io

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from ..config import Config
from ..db import Database
from ..fields import Step, build_steps, clean_answers, is_complete, next_step
from ..i18n import t
from ..photo import PhotoError, process_photo
from ..render import render_review, section_title
from ..states import Form
from ..validators import validate

router = Router(name="form")

MAX_UPLOAD = 15 * 1024 * 1024


async def resume(message: Message, user_id: int, lang: str, state: FSMContext, db: Database, config: Config):
    """/new: faol arizani davom ettiradi yoki yangisini ochadi."""
    app = await db.get_active_app(user_id)
    if app is None:
        app = await db.create_app(user_id, config.season)
    if app.status == "submitted":
        from .payment import start_payment
        return await start_payment(message, app, lang, state, config)
    if app.status != "draft":
        return await message.answer(t(lang, "already_active", id=app.id, status=t(lang, f"st_{app.status}")))
    await state.set_state(Form.filling)
    await state.update_data(app_id=app.id, editing=False)
    await ask_next(message, app.answers, lang, state)


def question_kb(lang: str, step: Step) -> InlineKeyboardMarkup | None:
    rows = []
    if step.field.kind == "choice":
        rows = [
            [InlineKeyboardButton(text=t(lang, f"opt_{step.field.key}_{i}"), callback_data=f"a|{step.path}|{i}")]
            for i in range(len(step.field.options))
        ]
    if step.field.optional:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_skip"), callback_data=f"s|{step.path}")])
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


async def ask_next(message: Message, answers: dict, lang: str, state: FSMContext):
    step = next_step(answers)
    if step is None:
        return await show_review(message, answers, lang, state)
    text = f"{section_title(lang, step)}\n\n{t(lang, f'q_{step.field.key}')}"
    await message.answer(text, reply_markup=question_kb(lang, step))


async def show_review(message: Message, answers: dict, lang: str, state: FSMContext):
    await state.set_state(Form.review)
    chunks = render_review(lang, answers)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "btn_confirm"), callback_data="rv|ok")],
        [InlineKeyboardButton(text=t(lang, "btn_edit"), callback_data="rv|edit"),
         InlineKeyboardButton(text=t(lang, "btn_restart"), callback_data="rv|restart")],
    ])
    for chunk in chunks[:-1]:
        await message.answer(chunk)
    await message.answer(t(lang, "review", body=chunks[-1]), reply_markup=kb)


async def _store(message: Message, path: str, value: str | None, lang: str,
                 state: FSMContext, db: Database, config: Config):
    data = await state.get_data()
    app = await db.get_app(data["app_id"])
    answers = dict(app.answers)
    answers[path] = value or ""

    if path == "main.passport_number" and value:
        dup = await db.find_duplicate(config.season, value, app.id)
        if dup:
            return await message.answer(t(lang, "err_duplicate", id=dup.id))

    answers = clean_answers(answers)
    await db.save_answers(app.id, answers)
    if data.get("editing") and is_complete(answers):
        return await show_review(message, answers, lang, state)
    await ask_next(message, answers, lang, state)


async def _current_step(state: FSMContext, db: Database) -> Step | None:
    data = await state.get_data()
    app = await db.get_app(data.get("app_id", 0))
    return next_step(app.answers) if app else None


@router.callback_query(Form.filling, F.data.startswith(("a|", "s|")))
async def on_choice(call: CallbackQuery, state: FSMContext, db: Database, config: Config, lang: str):
    kind, path, *rest = call.data.split("|")
    step = await _current_step(state, db)
    if not step or step.path != path:  # eski tugma bosildi
        return await call.answer()
    value = step.field.options[int(rest[0])] if kind == "a" else ""
    shown = t(lang, f"opt_{step.field.key}_{rest[0]}") if kind == "a" else t(lang, "btn_skip")
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer(f"➡️ {shown}")
    await call.answer()
    await _store(call.message, path, value, lang, state, db, config)


@router.message(Form.filling, F.photo | F.document)
async def on_photo(message: Message, bot: Bot, state: FSMContext, db: Database, config: Config, lang: str):
    step = await _current_step(state, db)
    if not step:
        return
    if step.field.kind != "photo":
        return await message.answer(t(lang, f"q_{step.field.key}"), reply_markup=question_kb(lang, step))

    file = message.document or message.photo[-1]
    if file.file_size and file.file_size > MAX_UPLOAD:
        return await message.answer(t(lang, "err_photo_read"))
    buf = io.BytesIO()
    await bot.download(file, destination=buf)
    try:
        jpeg = process_photo(buf.getvalue())
    except PhotoError as e:
        return await message.answer(t(lang, e.code))

    data = await state.get_data()
    target = db.photo_path(data["app_id"], step.path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(jpeg)
    await message.answer(t(lang, "photo_ok", kb=len(jpeg) // 1024))
    await _store(message, step.path, target.name, lang, state, db, config)


@router.message(Form.filling, F.text & ~F.text.startswith("/"))
async def on_text(message: Message, state: FSMContext, db: Database, config: Config, lang: str):
    step = await _current_step(state, db)
    if not step:
        return
    kind = step.field.kind
    if kind in ("choice", "photo"):
        key = "err_choice" if kind == "choice" else "err_need_photo"
        return await message.answer(t(lang, key), reply_markup=question_kb(lang, step))
    value, err = validate(step.field, message.text, child=step.section == "child")
    if err:
        return await message.answer(t(lang, err))
    await _store(message, step.path, value, lang, state, db, config)


# --- Ko'rib chiqish ---

@router.callback_query(Form.review, F.data.startswith("rv|"))
async def on_review(call: CallbackQuery, state: FSMContext, db: Database, config: Config, lang: str):
    action = call.data.split("|")[1]
    data = await state.get_data()
    app = await db.get_app(data["app_id"])
    await call.message.edit_reply_markup(reply_markup=None)
    await call.answer()

    if action == "edit":
        await state.set_state(Form.edit_pick)
        return await call.message.answer(t(lang, "edit_hint"))
    if action == "restart":
        await db.save_answers(app.id, {})
        await state.set_state(Form.filling)
        await state.update_data(editing=False)
        return await ask_next(call.message, {}, lang, state)

    # action == "ok"
    if not is_complete(app.answers):
        await state.set_state(Form.filling)
        return await ask_next(call.message, app.answers, lang, state)
    dup = await db.find_duplicate(config.season, app.answers["main.passport_number"], app.id)
    if dup:
        return await call.message.answer(t(lang, "err_duplicate", id=dup.id))
    await db.set_status(app.id, "submitted")
    app.status = "submitted"
    from .payment import start_payment
    await start_payment(call.message, app, lang, state, config)


@router.message(Form.edit_pick, F.text & ~F.text.startswith("/"))
async def on_edit_pick(message: Message, state: FSMContext, db: Database, lang: str):
    data = await state.get_data()
    app = await db.get_app(data["app_id"])
    steps = build_steps(app.answers)
    if not message.text.strip().isdigit() or not 1 <= int(message.text) <= len(steps):
        return await message.answer(t(lang, "edit_bad"))
    step = steps[int(message.text) - 1]
    answers = dict(app.answers)
    answers.pop(step.path, None)
    await db.save_answers(app.id, answers)
    await state.set_state(Form.filling)
    await state.update_data(editing=True)
    await ask_next(message, answers, lang, state)
