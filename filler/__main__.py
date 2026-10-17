"""DV formasini brauzerda avtomatik to'ldiruvchi (operator kompyuterida ishlaydi).

Foydalanish:
    python -m filler dv_12.zip               # to'ldirish
    python -m filler dv_12.zip --sheet-only  # faqat ma'lumot varag'ini chiqarish
    python -m filler --inspect               # forma maydonlarini aniqlash (selectors.json sozlash uchun)

Ish tartibi:
  1. Brauzer ochiladi -> operator "Begin Entry" bosadi, CAPTCHA ni o'zi yechadi.
  2. Part One sahifasida terminalda "1", Part Two (turmush o'rtog'i/farzandlar)
     sahifasida "2" bosiladi -> dastur topgan maydonlarni to'ldiradi.
  3. Topilmagan maydonlar ro'yxati chiqadi -> operator qo'lda to'ldiradi.
  4. "Continue"/"Submit" tugmalarini operator O'ZI bosadi.
  5. Confirmation sahifasida "q" -> raqam o'qiladi, skrinshot saqlanadi.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from .values import form_values, person_titles

HERE = Path(__file__).resolve().parent
DV_URL = "https://dvprogram.state.gov/"
CONF_RE = re.compile(r"\b(20\d{2}[A-Z0-9]{8,14})\b")
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def load_package(path: Path) -> tuple[dict, Path]:
    tmp = Path(tempfile.mkdtemp(prefix="dv_"))
    with zipfile.ZipFile(path) as zf:
        zf.extractall(tmp)
    app = json.loads((tmp / "application.json").read_text(encoding="utf-8"))
    return app, tmp / "photos"


def print_sheet(app: dict, values: list[tuple[str, str, int]]) -> str:
    titles = person_titles(app)
    lines = [f"=== DV ariza #{app['id']} ({app['season']}) ==="]
    current = None
    for key, value, n in values:
        section = "ENTRANT" if key.startswith("main.") else titles[n]
        if section != current:
            lines.append(f"\n--- {section} ---")
            current = section
        lines.append(f"  {key.split('.', 1)[1]:<22} {value or '—'}")
    text = "\n".join(lines)
    print(text)
    return text


# --- Playwright yordamchilari ---

def _locators(page, specs: list[dict], value: str, n: int):
    for spec in specs:
        nth = spec.get("nth", 0)
        nth = n if nth == "{n}" else int(nth)
        if "css" in spec:
            loc = page.locator(spec["css"])
        elif spec.get("option"):
            loc = page.get_by_label(value, exact=True)
        else:
            loc = page.get_by_label(re.compile(spec["label"], re.I))
        if loc.count() > nth:
            yield loc.nth(nth)


def _select_fuzzy(el, value: str) -> bool:
    options = [o.strip() for o in el.locator("option").all_inner_texts()]
    want = value.strip().lower()
    candidates = [want]
    if want.isdigit() and 1 <= int(want) <= 12:  # oy raqami -> nomi ham bo'lishi mumkin
        candidates += [str(int(want)), MONTHS[int(want) - 1].lower(), MONTHS[int(want) - 1][:3].lower()]
    elif want.isdigit():
        candidates.append(str(int(want)))
    for cand in candidates:
        for opt in options:
            if opt.lower() == cand:
                el.select_option(label=opt)
                return True
    for opt in options:  # "Uzbekistan" -> "UZBEKISTAN (...)" kabi
        if opt.lower().startswith(want) or want in opt.lower():
            el.select_option(label=opt)
            return True
    return False


def apply_value(el, value: str) -> bool:
    tag = el.evaluate("e => e.tagName.toLowerCase()")
    typ = (el.get_attribute("type") or "").lower()
    if tag == "select":
        return _select_fuzzy(el, value)
    if typ == "file":
        el.set_input_files(value)
        return True
    if typ in ("radio", "checkbox"):
        el.check()
        return True
    el.fill(value)
    return True


def fill_visible(page, selectors: dict, values, done: set[tuple[str, int]], scope: str) -> list[tuple[str, str, int]]:
    """Joriy sahifada `scope` ("main" yoki "person") maydonlarini to'ldiradi; qolganlarini qaytaradi.

    Scope ataylab operator tomonidan tanlanadi: Part One va Part Two dagi yorliqlar bir xil
    ("Last/Family Name"), shuning uchun turmush o'rtog'i ma'lumoti arizachi maydoniga tushib qolmasin.
    """
    remaining = []
    for key, value, n in values:
        if (key, n) in done or not key.startswith(scope + "."):
            continue
        spec_key = key if value else f"{key}__empty"
        specs = selectors.get(spec_key, [])
        if not value and not specs:
            done.add((key, n))  # bo'sh ixtiyoriy maydon — hech narsa qilinmaydi
            continue
        ok = False
        for el in _locators(page, specs, value, n):
            try:
                if el.is_visible() or (el.get_attribute("type") or "") == "file":
                    ok = apply_value(el, value)
                    if ok:
                        break
            except Exception as e:  # noqa: BLE001 - keyingi lokatorni sinaymiz
                print(f"   ! {key}: {e.__class__.__name__}")
        if ok:
            done.add((key, n))
            print(f"   ✓ {key}[{n}] = {value if 'photo' not in key else Path(value).name}")
        else:
            remaining.append((key, value, n))
    return remaining


INSPECT_JS = """
() => [...document.querySelectorAll('input, select, textarea')].map(e => {
  let label = '';
  if (e.id) { const l = document.querySelector(`label[for="${e.id}"]`); if (l) label = l.innerText.trim(); }
  if (!label && e.closest('label')) label = e.closest('label').innerText.trim();
  return {tag: e.tagName.toLowerCase(), type: e.type || '', id: e.id, name: e.name, label, visible: !!e.offsetParent};
}).filter(x => x.type !== 'hidden')
"""


def run(args) -> int:
    from playwright.sync_api import sync_playwright

    selectors = json.loads(Path(args.selectors).read_text(encoding="utf-8"))
    app = values = None
    if args.package:
        app, photos = load_package(Path(args.package))
        values = form_values(app, photos)
        print_sheet(app, values)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=40)
        page = browser.new_context(locale="en-US").new_page()
        page.goto(DV_URL)
        print("\n➡  Brauzerda 'Begin Entry' ni bosing va CAPTCHA ni O'ZINGIZ yeching.")

        done: set[tuple[str, int]] = set()
        while True:
            cmd = input("\n1 — Part One (arizachi) | 2 — Part Two (oila) | i — maydonlarni ko'rish | q — tugatish: ").strip().lower()
            if cmd == "q":
                break
            if cmd == "i" or (args.inspect and cmd not in ("1", "2")):
                fields = page.evaluate(INSPECT_JS)
                dump = out_dir / f"inspect_{stamp}.json"
                dump.write_text(json.dumps(fields, indent=2, ensure_ascii=False), encoding="utf-8")
                for f in fields:
                    if f["visible"]:
                        print(f"   {f['tag']:<8}{f['type']:<10}#{f['id']:<45} {f['label'][:50]}")
                print(f"   (to'liq ro'yxat: {dump})")
                continue
            if not values:
                print("   ZIP paket berilmagan — faqat --inspect rejimi.")
                continue
            if cmd not in ("1", "2"):
                continue
            remaining = fill_visible(page, selectors, values, done, "main" if cmd == "1" else "person")
            print(f"\n   To'ldirildi: {len(done)}, bu bo'limda qolgan: {len(remaining)}")
            if remaining:
                print("   Quyidagilarni QO'LDA to'ldiring (yoki selectors.json ni sozlang):")
                for key, value, n in remaining:
                    print(f"     - {key}[{n}]: {value}")
            print("   ⚠  Hammasini ko'z bilan tekshiring, keyin Continue/Submit ni O'ZINGIZ bosing.")

        if app:
            text = page.inner_text("body")
            match = CONF_RE.search(text)
            conf = match.group(1) if match else input("Confirmation Number topilmadi, qo'lda kiriting: ").strip()
            shot = out_dir / f"dv_{app['id']}_{stamp}.png"
            page.screenshot(path=str(shot), full_page=True)
            (out_dir / f"dv_{app['id']}_{stamp}.txt").write_text(f"{app['id']} {conf}\n", encoding="utf-8")
            print(f"\n✅ Confirmation Number: {conf}\n   Skrinshot: {shot}")
            print(f"   Botga skrinshotni yuboring, izohiga: /done {app['id']} {conf}")
        browser.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m filler", description="DV formani avto-to'ldiruvchi")
    parser.add_argument("package", nargs="?", help="bot /export qilgan dv_ID.zip")
    parser.add_argument("--selectors", default=str(HERE / "selectors.json"))
    parser.add_argument("--out", default="results")
    parser.add_argument("--inspect", action="store_true", help="har Enter da forma maydonlarini chiqarish")
    parser.add_argument("--sheet-only", action="store_true", help="brauzer ochmasdan ma'lumot varag'ini chiqarish")
    args = parser.parse_args(argv)

    if not args.package and not args.inspect:
        parser.error("ZIP paket yoki --inspect kerak")
    if args.sheet_only:
        app, photos = load_package(Path(args.package))
        print_sheet(app, form_values(app, photos))
        return 0
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
