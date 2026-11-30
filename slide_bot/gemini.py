"""Bepul variant: Google Gemini API (bepul kvota) orqali taqdimot mazmunini olish."""
import asyncio
import json
import logging

import aiohttp
from pydantic import ValidationError

from .ai import SYSTEM, Deck, GenerationError, user_prompt
from .config import config

log = logging.getLogger(__name__)
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

# JSON tuzilmasini promptda aniq ko'rsatamiz — Pydantic bilan keyin tekshiramiz
FORMAT = """
Javobni FAQAT quyidagi tuzilmadagi JSON ko'rinishida qaytaring (boshqa matnsiz):
{"title": str, "subtitle": str, "slides": [
  {"layout": "bullets"|"two_columns"|"big_number"|"quote"|"section",
   "title": str, "subtitle": str, "bullets": [str],
   "left_heading": str, "left_points": [str], "right_heading": str, "right_points": [str],
   "highlight": str, "notes": str}
]}"""

_SLIDE_DEFAULTS = {"subtitle": "", "bullets": [], "left_heading": "", "left_points": [],
                   "right_heading": "", "right_points": [], "highlight": "", "notes": ""}
_LAYOUTS = {"bullets", "two_columns", "big_number", "quote", "section"}


def parse_deck(text: str) -> Deck:
    """Model javobidan Deck yasash; yetishmagan maydonlarni to'ldiradi."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    data = json.loads(text)
    slides = []
    for raw in data.get("slides") or []:
        sl = {**_SLIDE_DEFAULTS, **{k: v for k, v in raw.items() if v is not None}}
        sl.setdefault("title", "")
        if sl.get("layout") not in _LAYOUTS:
            sl["layout"] = "bullets"
        slides.append(sl)
    return Deck.model_validate({"title": data.get("title", ""),
                                "subtitle": data.get("subtitle", ""), "slides": slides})


async def generate_deck_gemini(topic: str, n_slides: int) -> Deck:
    if not config.gemini_key:
        raise GenerationError("GEMINI_API_KEY o'rnatilmagan (admin sozlashi kerak).")
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM + FORMAT}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt(topic, n_slides)}]}],
        "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 16000},
    }
    headers = {"x-goog-api-key": config.gemini_key, "Content-Type": "application/json"}
    timeout = aiohttp.ClientTimeout(total=180)

    last_err = "noma'lum xato"
    for attempt in range(3):
        try:
            async with aiohttp.ClientSession(timeout=timeout) as s:
                async with s.post(URL.format(model=config.gemini_model), json=body,
                                  headers=headers) as r:
                    payload = await r.json(content_type=None)
                    status = r.status
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            last_err = "Gemini bilan aloqa yo'q"
            log.warning("gemini connection error: %s", e)
        else:
            if status == 429:
                raise GenerationError("Bepul limit vaqtincha tugadi, 1 daqiqadan keyin urinib ko'ring.")
            if status in (400, 401, 403):
                log.error("gemini %s: %s", status, payload)
                raise GenerationError(f"Gemini API xatosi ({status}) — kalit yoki model nomini tekshiring.")
            if status >= 500:
                last_err = f"Gemini server xatosi ({status})"
            else:
                try:
                    cand = payload["candidates"][0]
                    text = "".join(p.get("text", "") for p in cand["content"]["parts"])
                    deck = parse_deck(text)
                    if deck.slides:
                        return deck
                    last_err = "bo'sh javob"
                except (KeyError, IndexError, json.JSONDecodeError, ValidationError) as e:
                    log.warning("gemini bad response: %s", e)
                    last_err = "javob formati noto'g'ri"
        await asyncio.sleep(2 * (attempt + 1))
    raise GenerationError(f"Taqdimot tayyorlab bo'lmadi: {last_err}. Qayta urinib ko'ring.")
