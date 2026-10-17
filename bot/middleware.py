from __future__ import annotations

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class LangMiddleware(BaseMiddleware):
    """Har bir handlerga foydalanuvchi tilini `lang` argumenti sifatida uzatadi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        lang = None
        if user:
            lang = await data["db"].get_lang(user.id)
        data["lang"] = lang or "uz"
        return await handler(event, data)
