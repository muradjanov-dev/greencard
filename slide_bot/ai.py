"""Claude orqali taqdimot mazmunini (strukturalangan JSON) yaratish."""
from typing import List, Literal

from pydantic import BaseModel, Field

from .config import config

Layout = Literal["bullets", "two_columns", "big_number", "quote", "section"]


class Slide(BaseModel):
    layout: Layout = Field(description=(
        "bullets: sarlavha + 3-5 punkt; two_columns: ikki ustunli taqqoslash; "
        "big_number: bitta katta raqam/fakt (highlight) va izoh (subtitle); "
        "quote: iqtibos (highlight) va muallifi (subtitle); section: yangi bo'lim sarlavhasi"
    ))
    title: str
    subtitle: str = Field(description="Qo'shimcha matn; kerak bo'lmasa bo'sh satr")
    bullets: List[str] = Field(description="bullets uchun punktlar; boshqalarda bo'sh ro'yxat")
    left_heading: str
    left_points: List[str]
    right_heading: str
    right_points: List[str]
    highlight: str = Field(description="big_number yoki quote uchun asosiy matn")
    notes: str = Field(description="Ma'ruzachi uchun 2-4 gaplik izoh")


class Deck(BaseModel):
    title: str
    subtitle: str
    slides: List[Slide]


SYSTEM = """Siz professional taqdimot dizayneri va mazmun muallifisiz.
Foydalanuvchi bergan mavzu bo'yicha aniq, faktlarga boy, mantiqiy ketma-ketlikdagi taqdimot tuzing.

Qoidalar:
- Taqdimot tili = foydalanuvchi mavzuni yozgan til (o'zbekcha lotin, ruscha yoki inglizcha).
  Agar foydalanuvchi tilni aniq aytsa — o'sha tilda yozing.
- Muqova (title slide) slides ro'yxatiga KIRMAYDI: u Deck.title va Deck.subtitle orqali beriladi.
- slides ro'yxatida aynan so'ralgan miqdorda slayd bo'lsin; oxirgisi xulosa bo'lsin.
- Layoutlarni aralashtiring: asosan bullets, lekin mos joyda two_columns, big_number, quote, section.
- Punktlar qisqa (har biri 15 so'zdan oshmasin), 3-5 ta. Sarlavhalar 8 so'zdan oshmasin.
- Ishonchingiz komil bo'lmagan aniq raqamlarni o'ylab topmang.
- Ishlatilmagan maydonlarni bo'sh satr yoki bo'sh ro'yxat bilan to'ldiring."""

_client = None

# Server tomonidagi fallback faqat shu modellarda mavjud
_FALLBACK_MODELS = ("claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5", "claude-fable-5-1", "claude-fable-5-2")


class GenerationError(Exception):
    pass


def user_prompt(topic: str, n_slides: int) -> str:
    return f"Mavzu: {topic}\n\nSlaydlar soni (muqovadan tashqari): {n_slides}"


async def generate_deck(topic: str, n_slides: int) -> Deck:
    if config.provider == "gemini":
        from .gemini import generate_deck_gemini
        return await generate_deck_gemini(topic, n_slides)
    return await _generate_deck_claude(topic, n_slides)


async def _generate_deck_claude(topic: str, n_slides: int) -> Deck:
    import anthropic

    global _client
    if _client is None:
        _client = anthropic.AsyncAnthropic()
    kwargs = {}
    if config.model in _FALLBACK_MODELS:
        kwargs = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}
    try:
        response = await _client.beta.messages.parse(
            model=config.model,
            max_tokens=16000,
            system=SYSTEM,
            output_config={"effort": config.effort},
            messages=[{
                "role": "user",
                "content": user_prompt(topic, n_slides),
            }],
            output_format=Deck,
            **kwargs,
        )
    except anthropic.RateLimitError as e:
        raise GenerationError("Hozir so'rovlar ko'p, birozdan keyin urinib ko'ring.") from e
    except anthropic.AuthenticationError as e:
        raise GenerationError("Claude API kaliti noto'g'ri (admin sozlashi kerak).") from e
    except anthropic.APIStatusError as e:
        raise GenerationError(f"Claude API xatosi ({e.status_code}).") from e
    except anthropic.APIConnectionError as e:
        raise GenerationError("Claude bilan aloqa yo'q, keyinroq urinib ko'ring.") from e

    if response.stop_reason == "refusal":
        raise GenerationError("Bu mavzu bo'yicha taqdimot tayyorlab bo'lmadi.")
    if response.stop_reason == "max_tokens" or response.parsed_output is None:
        raise GenerationError("Javob to'liq kelmadi, slaydlar sonini kamaytirib ko'ring.")
    return response.parsed_output
