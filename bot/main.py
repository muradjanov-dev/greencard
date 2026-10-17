from __future__ import annotations

import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from .config import load_config
from .db import Database
from .handlers import admin, form, payment, user
from .middleware import LangMiddleware


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    config = load_config()
    db = Database(config.db_path, config.photos_dir)
    await db.connect()

    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage(), db=db, config=config)
    dp.message.outer_middleware(LangMiddleware())
    dp.callback_query.outer_middleware(LangMiddleware())

    # Tartib muhim: buyruqlar holatdagi matn handlerlaridan oldin tekshiriladi.
    dp.include_routers(admin.setup(config), user.router, payment.router, form.router)

    await bot.set_my_commands([
        BotCommand(command="new", description="Anketa / Анкета / Form"),
        BotCommand(command="status", description="Holat / Статус / Status"),
        BotCommand(command="lang", description="Til / Язык / Language"),
        BotCommand(command="help", description="Yordam / Помощь / Help"),
    ])
    try:
        await dp.start_polling(bot)
    finally:
        await db.close()
