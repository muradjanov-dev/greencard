"""Sayt versiyasi: python -m slide_bot.web  →  http://localhost:8080"""
import asyncio
import base64
import datetime as dt
import logging
import os
import re
from pathlib import Path

from aiohttp import web

from .ai import GenerationError, generate_deck
from .config import config
from .pptx_builder import THEMES, build_pptx

log = logging.getLogger("slide_web")
STATIC = Path(__file__).parent / "static"
COUNTS = {5, 8, 10, 12, 15}
_sem = asyncio.Semaphore(int(os.environ.get("WEB_CONCURRENCY_LIMIT", "3")))
_usage: dict[str, tuple[dt.date, int]] = {}


def _ip(req: web.Request) -> str:
    fwd = req.headers.get("X-Forwarded-For", "")
    return fwd.split(",")[0].strip() if fwd else (req.remote or "?")


def _left(ip: str) -> int:
    if not config.daily_limit:
        return 10**6
    day, n = _usage.get(ip, (dt.date.today(), 0))
    return config.daily_limit - (n if day == dt.date.today() else 0)


async def index(_):
    return web.FileResponse(STATIC / "index.html")


async def themes(_):
    return web.json_response([
        {"key": k, "name": t.name, "bg": t.bg, "surface": t.surface, "text": t.text,
         "muted": t.muted, "accent": t.accent, "accent2": t.accent2}
        for k, t in THEMES.items()
    ])


async def generate(req: web.Request):
    try:
        data = await req.json()
    except Exception:
        return web.json_response({"error": "Noto'g'ri so'rov"}, status=400)
    topic = str(data.get("topic", "")).strip()
    count = data.get("count")
    theme = data.get("theme")
    if not 3 <= len(topic) <= 1500:
        return web.json_response({"error": "Mavzu 3–1500 belgi bo'lsin"}, status=400)
    if count not in COUNTS or theme not in THEMES:
        return web.json_response({"error": "Slaydlar soni yoki dizayn noto'g'ri"}, status=400)
    ip = _ip(req)
    if _left(ip) <= 0:
        return web.json_response({"error": "Bugungi bepul limit tugadi. Ertaga yana keling!"}, status=429)

    if _sem.locked():
        log.info("queue busy, waiting")
    async with _sem:
        try:
            deck = await generate_deck(topic, count)
            pptx = await asyncio.to_thread(build_pptx, deck, theme)
        except GenerationError as e:
            return web.json_response({"error": str(e)}, status=502)
        except Exception:
            log.exception("generation failed")
            return web.json_response({"error": "Kutilmagan xato. Qayta urinib ko'ring."}, status=500)

    day, n = _usage.get(ip, (dt.date.today(), 0))
    _usage[ip] = (dt.date.today(), (n if day == dt.date.today() else 0) + 1)
    safe = re.sub(r"[^\w\- ]+", "", deck.title, flags=re.U).strip()[:50] or "taqdimot"
    return web.json_response({
        "deck": deck.model_dump(),
        "filename": f"{safe}.pptx",
        "pptx": base64.b64encode(pptx).decode(),
        "left": _left(ip) if config.daily_limit else None,
    })


def make_app() -> web.Application:
    app = web.Application(client_max_size=64 * 1024)
    app.router.add_get("/", index)
    app.router.add_get("/api/themes", themes)
    app.router.add_post("/api/generate", generate)
    return app


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    port = int(os.environ.get("PORT", "8080"))
    log.info("Provider: %s — http://localhost:%d", config.provider, port)
    web.run_app(make_app(), port=port, print=None)


if __name__ == "__main__":
    main()
