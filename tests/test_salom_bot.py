from datetime import datetime

from salom_bot import texts


def test_time_greeting():
    assert texts.time_greeting(7).startswith("Xayrli tong")
    assert texts.time_greeting(14).startswith("Xayrli kun")
    assert texts.time_greeting(20).startswith("Xayrli kech")
    assert texts.time_greeting(2).startswith("Xayrli tun")


def test_greeting_uses_name():
    assert "<b>Ali</b>" in texts.greeting("Ali", 9)
    assert "do'stim" in texts.greeting(None, 9)


def test_keyboards():
    kb = texts.main_keyboard()
    labels = [b.text for row in kb.keyboard for b in row]
    assert texts.BTN_HELLO in labels and texts.BTN_MOOD in labels
    moods = [b.callback_data for row in texts.mood_keyboard().inline_keyboard for b in row]
    assert moods == [f"mood:{k}" for k in texts.MOODS]


def test_time_text():
    assert "09:05" in texts.time_text(datetime(2026, 12, 5, 9, 5, tzinfo=texts.TASHKENT))


def test_music_button_only_with_url():
    plain = [b.text for row in texts.main_keyboard().keyboard for b in row]
    assert texts.BTN_MUSIC not in plain
    kb = texts.main_keyboard("https://example.com/app/")
    btn = [b for row in kb.keyboard for b in row if b.text == texts.BTN_MUSIC][0]
    assert btn.web_app.url == "https://example.com/app/"
