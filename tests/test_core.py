import asyncio
import io
import json
import zipfile
from datetime import date

import pytest
from PIL import Image

from bot.db import Database
from bot.export import build_package
from bot.fields import MARITAL, build_steps, clean_answers, is_complete, next_step, to_structured
from bot.i18n import TEXTS, t
from bot.photo import MAX_BYTES, PhotoError, process_photo
from bot.render import render_review
from bot.validators import validate
from filler.values import form_values

TODAY = date(2026, 10, 17)


def fill_all(answers: dict) -> dict:
    """Testlar uchun: anketani namunaviy qiymatlar bilan oxirigacha to'ldiradi."""
    samples = {"latin": "TEST", "date_past": "2000-01-01", "date_future": "2030-01-01",
               "photo": "x.jpg", "int": "0", "email": "a@b.uz", "phone": "+998901234567", "passport": "FA1234567"}
    while (step := next_step(answers)) is not None:
        f = step.field
        answers[step.path] = f.options[0] if f.kind == "choice" else samples[f.kind]
        if step.section == "child" and f.kind == "date_past":
            answers[step.path] = "2015-05-05"
    return answers


# --- validators ---

@pytest.mark.parametrize("kind_key,text,expected,err", [
    (("latin", "last_name"), "  ivanov  ", "IVANOV", None),
    (("latin", "last_name"), "Иванов", None, "err_latin"),
    (("latin", "address1"), "Amir Temur ko`chasi 5", "Amir Temur ko'chasi 5", None),
    (("date_past", "birth_date"), "25.03.1995", "1995-03-25", None),
    (("date_past", "birth_date"), "1995/03/25", None, "err_date"),
    (("date_past", "birth_date"), "01.01.2030", None, "err_date_past"),
    (("date_future", "passport_expiry"), "01.01.2020", None, "err_passport_expired"),
    (("int", "children_count"), "3", "3", None),
    (("int", "children_count"), "99", None, "err_int"),
    (("email", "email"), "Ali@Mail.UZ", "ali@mail.uz", None),
    (("email", "email"), "ali@", None, "err_email"),
    (("passport", "passport_number"), "fa 1234567", "FA1234567", None),
])
def test_validate(kind_key, text, expected, err):
    from bot.fields import Field
    value, error = validate(Field(kind_key[1], kind_key[0]), text, today=TODAY)
    assert (value, error) == (expected, err)


def test_child_over_21_rejected():
    from bot.fields import Field
    f = Field("birth_date", "date_past")
    assert validate(f, "01.01.2004", today=TODAY, child=True)[1] == "err_child_age"
    assert validate(f, "01.01.2010", today=TODAY, child=True)[1] is None


# --- photo ---

def _img(w, h, fmt="PNG") -> bytes:
    buf = io.BytesIO()
    Image.effect_noise((w, h), 80).convert("RGB").save(buf, fmt)
    return buf.getvalue()


def test_photo_processed_to_spec():
    out = process_photo(_img(1200, 1500))
    img = Image.open(io.BytesIO(out))
    assert img.format == "JPEG" and img.size == (600, 600)
    assert len(out) <= MAX_BYTES


@pytest.mark.parametrize("raw,code", [(b"not an image", "err_photo_read"),
                                       (None, "err_photo_small"), ("wide", "err_photo_ratio")])
def test_photo_errors(raw, code):
    raw = {None: _img(300, 300), "wide": _img(2000, 700)}.get(raw, raw)
    with pytest.raises(PhotoError) as e:
        process_photo(raw)
    assert e.value.code == code


# --- form flow ---

def test_unmarried_no_children_has_no_derivatives():
    answers = fill_all({})
    assert answers["main.marital"] == MARITAL[0]
    assert not any(p.startswith(("spouse.", "child.")) for p in answers)
    assert "main.eligibility_country" not in answers  # eligibility_same == "Yes"


def test_spouse_and_children_steps():
    answers = fill_all({"main.marital": MARITAL[1], "main.children_count": "2", "main.eligibility_same": "No"})
    assert is_complete(answers)
    assert "spouse.photo" in answers and "child.1.photo" in answers and "main.eligibility_country" in answers
    s = to_structured(answers)
    assert s["spouse"]["last_name"] == "TEST" and len(s["children"]) == 2


def test_reducing_children_cleans_answers():
    answers = fill_all({"main.marital": MARITAL[0], "main.children_count": "2"})
    answers["main.children_count"] = "1"
    cleaned = clean_answers(answers)
    assert "child.1.photo" not in cleaned and "child.0.photo" in cleaned


def test_review_renders_all_languages():
    answers = fill_all({"main.marital": MARITAL[1], "main.children_count": "1"})
    for lang in TEXTS:
        body = "".join(render_review(lang, answers))
        assert f"{len(build_steps(answers))}." in body


def test_translations_have_same_keys():
    keys = set(TEXTS["uz"])
    for lang, texts in TEXTS.items():
        assert set(texts) == keys, f"{lang}: {keys ^ set(texts)}"
    assert "#5" in t("ru", "submitted", id=5, price="1")


# --- db + export + filler values ---

def test_db_duplicate_and_export(tmp_path):
    async def scenario():
        db = Database(tmp_path / "t.db", tmp_path / "photos")
        await db.connect()
        answers = fill_all({"main.marital": MARITAL[1], "main.children_count": "1"})
        a1 = await db.create_app(1, "DV-2028")
        await db.save_answers(a1.id, answers)
        await db.set_status(a1.id, "submitted")
        for p in ("main.photo", "spouse.photo", "child.0.photo"):
            path = db.photo_path(a1.id, p)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(process_photo(_img(800, 800)))

        a2 = await db.create_app(2, "DV-2028")
        assert (await db.find_duplicate("DV-2028", "FA1234567", a2.id)).id == a1.id
        assert await db.find_duplicate("DV-2029", "FA1234567", a2.id) is None

        pkg = build_package(db, await db.get_app(a1.id))
        await db.delete_user_data(1)
        assert await db.get_app(a1.id) is None
        await db.close()
        return pkg

    pkg = asyncio.run(scenario())
    zf = zipfile.ZipFile(io.BytesIO(pkg))
    assert {"application.json", "photos/main.photo.jpg", "photos/spouse.photo.jpg", "photos/child.0.photo.jpg"} <= set(zf.namelist())
    app = json.loads(zf.read("application.json"))
    values = form_values(app, tmp_path)
    keys = [(k, n) for k, _, n in values]
    assert ("main.birth_month", 0) in keys and ("main.email_confirm", 0) in keys
    assert ("person.last_name", 0) in keys and ("person.last_name", 1) in keys  # spouse, child
