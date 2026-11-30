import io
import os

os.environ.setdefault("ANTHROPIC_API_KEY", "test")

from pptx import Presentation

from slide_bot.ai import Deck, Slide
from slide_bot.pptx_builder import THEMES, build_pptx


def _slide(layout, **kw):
    base = dict(layout=layout, title="Sarlavha", subtitle="", bullets=[], left_heading="",
                left_points=[], right_heading="", right_points=[], highlight="", notes="Izoh")
    base.update(kw)
    return Slide(**base)


SAMPLE = Deck(
    title="Sun'iy intellektning ta'limdagi o'rni",
    subtitle="Imkoniyatlar, xavflar va kelajak",
    slides=[
        _slide("section", title="Kirish", subtitle="Nima uchun bu muhim?"),
        _slide("bullets", title="Asosiy imkoniyatlar", subtitle="O'quvchi va o'qituvchi uchun",
               bullets=["Shaxsiylashtirilgan ta'lim har bir o'quvchi sur'atiga mos",
                        "Uy vazifalarini avtomatik tekshirish", "24/7 virtual yordamchi",
                        "Til to'siqlarini kamaytirish"]),
        _slide("two_columns", title="Afzallik va kamchiliklar", left_heading="Afzalliklar",
               left_points=["Tezkorlik", "Moslashuvchanlik", "Arzonlik"],
               right_heading="Xavflar", right_points=["Ko'chirmachilik", "Noto'g'ri ma'lumot", "Bog'liqlik"]),
        _slide("big_number", title="O'qituvchilar fikri", highlight="60%",
               subtitle="o'qituvchilar AI vositalarini darsga tayyorlanishda sinab ko'rgan"),
        _slide("quote", title="Iqtibos", highlight="Ta'lim — bu dunyoni o'zgartirish uchun eng kuchli quroldir.",
               subtitle="Nelson Mandela"),
        _slide("bullets", title="Xulosa", bullets=["AI — o'qituvchining o'rnini emas, yordamchisi",
                                                   "Raqamli savodxonlikni oshirish zarur"]),
    ],
)


def test_build_all_themes():
    for key in THEMES:
        data = build_pptx(SAMPLE, key)
        prs = Presentation(io.BytesIO(data))
        assert len(prs.slides) == len(SAMPLE.slides) + 1
        assert prs.slides[1].notes_slide.notes_text_frame.text == "Izoh"


def test_schema_is_strict_compatible():
    schema = Deck.model_json_schema()
    slide = schema["$defs"]["Slide"]
    assert set(slide["required"]) == set(slide["properties"])


def test_gemini_parse_fills_missing_fields():
    from slide_bot.gemini import parse_deck
    text = '```json\n{"title": "T", "subtitle": "S", "slides": [' \
           '{"layout": "bullets", "title": "A", "bullets": ["x", "y"]},' \
           '{"layout": "weird", "title": "B", "notes": null}]}\n```'
    deck = parse_deck(text)
    assert [s.layout for s in deck.slides] == ["bullets", "bullets"]
    assert deck.slides[1].notes == "" and deck.slides[0].left_points == []
    build_pptx(deck, "light")


def test_web_generate(monkeypatch):
    import asyncio
    import base64

    from aiohttp.test_utils import TestClient, TestServer

    import slide_bot.web as W

    async def fake(topic, n):
        return SAMPLE

    monkeypatch.setattr(W, "generate_deck", fake)

    async def run():
        async with TestClient(TestServer(W.make_app())) as c:
            bad = await c.post("/api/generate", json={"topic": "x", "count": 8, "theme": "ocean"})
            assert bad.status == 400
            r = await c.post("/api/generate", json={"topic": "AI ta'limda", "count": 8, "theme": "light"})
            assert r.status == 200
            data = await r.json()
            assert data["deck"]["title"] == SAMPLE.title
            assert base64.b64decode(data["pptx"])[:2] == b"PK"
            assert (await c.get("/")).status == 200

    asyncio.run(run())
