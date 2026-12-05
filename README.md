# DV Lottery (Green Card) anketa xizmati — Telegram bot + avto-to'ldiruvchi

Mijozlar Telegram bot orqali (🇺🇿 / 🇷🇺 / 🇬🇧) ma'lumot va rasmlarini yuboradi, to'lov qiladi.
Operator esa kompyuterida avto-to'ldiruvchini ishga tushirib, arizani rasmiy saytga
(`dvprogram.state.gov`) topshiradi va Confirmation Number'ni bot orqali mijozga qaytaradi.

```
Mijoz ──▶ Telegram bot ──▶ SQLite + rasmlar ──/export──▶ dv_ID.zip ──▶ python -m filler ──▶ rasmiy sayt
  ▲                                                                                            │
  └──────────────── /done ID RAQAM (+ skrinshot) ◀── Confirmation Number ◀──────────────────────┘
```

## Imkoniyatlar

**Bot (mijoz uchun)**
- 3 tilli interfeys, boshida ogohlantirish va shaxsiy ma'lumotlarni qayta ishlashga rozilik.
- Rasmiy formadagi barcha savollar: arizachi, pasport, manzil, ma'lumoti, oilaviy holati,
  turmush o'rtog'i va har bir farzand (savollar javoblarga qarab dinamik chiqadi).
- Har bir javob tekshiriladi: lotin harflari (kirill rad etiladi), sana formati,
  pasport muddati, 21 yoshdan katta farzandlar, email va telefon.
- Rasm avtomatik 600×600 JPEG ga keltiriladi va ≤240 KB ga siqiladi.
- Yakunda raqamlangan ko'rib chiqish, istalgan maydonni raqami orqali tahrirlash.
- **Dublikatdan himoya:** bir mavsumda bitta pasport raqami bilan faqat bitta ariza.
- To'lov: Telegram Payments (Click/Payme) **yoki** kartaga o'tkazma + chek skrinshoti.
- `/status`, `/deletedata` (ma'lumotlarni o'chirish), `/lang`, `/cancel`.

**Admin (bot ichida)**

| Buyruq | Vazifa |
|---|---|
| `/admin` | buyruqlar ro'yxati |
| `/review` | cheki tekshirilmagan arizalar (chek kelganda tugmalar bilan xabar ham keladi) |
| `/queue` | to'langan, topshirilishi kerak bo'lgan arizalar |
| `/app ID` | ariza tafsilotlari |
| `/export ID` | avto-to'ldiruvchi uchun `dv_ID.zip` |
| `/done ID RAQAM` | topshirildi — skrinshotni rasm qilib, izohiga shu buyruqni yozib yuboring |
| `/reject ID SABAB` | mijozga tuzatish uchun qaytarish (masalan, rasm yaroqsiz) |
| `/stats` | statistika |

**Avto-to'ldiruvchi (operator kompyuterida)**
- Brauzerni ko'rinadigan rejimda ochadi, maydonlarni to'ldiradi, rasmlarni yuklaydi.
- **CAPTCHA va Submit tugmasini operator o'zi bosadi** — bu ataylab qilingan.
- Topa olmagan maydonlarini qiymati bilan ro'yxat qilib chiqaradi, ularni qo'lda kiritasiz.
- Oxirida Confirmation Number'ni o'qiydi, skrinshot saqlaydi va `/done` buyrug'ini tayyorlab beradi.

## O'rnatish

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium                           # faqat operator kompyuterida kerak
cp .env.example .env                                  # va to'ldiring
```

`.env` sozlamalari:

| O'zgaruvchi | Ma'nosi |
|---|---|
| `BOT_TOKEN` | @BotFather dan olingan token |
| `ADMIN_IDS` | adminlar Telegram ID lari, vergul bilan |
| `PRICE_UZS` | xizmat narxi, so'mda |
| `PAYMENT_PROVIDER_TOKEN` | BotFather → Payments → Click/Payme tokeni. Bo'sh bo'lsa — qo'lda to'lov |
| `PAYMENT_CARD` | qo'lda to'lov uchun karta raqami |
| `DV_SEASON` | joriy mavsum, masalan `DV-2028` |
| `DATA_DIR` | baza va rasmlar papkasi |

## Ishga tushirish

```bash
python -m bot                       # bot (serverda yoki kompyuterda)
python -m filler dv_12.zip          # arizani topshirish (operator kompyuterida)
python -m filler dv_12.zip --sheet-only   # faqat ma'lumot varag'i (brauzersiz)
python -m filler --inspect          # forma maydonlarini aniqlash
```

Avto-to'ldiruvchi ishlash tartibi:
1. Brauzer ochiladi → **Begin Entry** → CAPTCHA'ni o'zingiz yechasiz.
2. Part One sahifasida terminalga `1` yozasiz → arizachi maydonlari to'ldiriladi.
3. Ro'yxatdagi topilmagan maydonlarni qo'lda to'ldirasiz, tekshirasiz, **Continue** bosasiz.
4. Part Two sahifasida (turmush o'rtog'i/farzandlar) `2` → to'ldiriladi → tekshirib **Submit**.
5. Confirmation sahifasida `q` → raqam va skrinshot `results/` papkasiga saqlanadi.
6. Skrinshotni botga yuborasiz, izohiga `/done 12 2028XXXXXXXXXXXX` yozasiz → mijozga boradi.

## ⚠️ Ro'yxatga olish ochilganda birinchi qiladigan ish: selektorlarni sozlash

Rasmiy formaning maydon yorliqlari va ID lari har yili o'zgarishi mumkin. `filler/selectors.json`
maydonlarni yorlig'i (`Last/Family Name`, `Month` ...) bo'yicha topadi va soxta formada test qilingan,
lekin **haqiqiy saytda hali sinalmagan**. Shuning uchun:

1. `python -m filler --inspect` → CAPTCHA → har sahifada `i` → barcha maydonlar (`id`, yorliq) chiqadi.
2. Topilmagan maydonlar uchun `selectors.json` ga aniq selektor qo'shing, masalan:
   `"main.last_name": [{"css": "#ctl00_ContentPlaceHolder1_formLastName"}, {"label": "Last/Family Name"}]`
3. O'zingizning (yoki test) ma'lumotingiz bilan bir marta to'liq sinab ko'ring — **Submit bosmasdan**.

## Huquqiy va axloqiy qoidalar (albatta o'qing)

- Rasmiy ariza **bepul**. Mijozga bu ochiq aytiladi (bot buni boshida aytadi). Siz faqat xizmat uchun pul olasiz.
- **"Yutuqni kafolatlaymiz"**, "imkoniyatni oshiramiz" kabi va'dalar firibgarlik hisoblanadi.
- **Confirmation Number mijozga beriladi.** Uni ushlab qolish yoki natijani "sotish" mumkin emas.
- Email **mijozning o'ziga** tegishli bo'lishi kerak (bot buni so'raydi).
- Bir kishi uchun ikki ariza = diskvalifikatsiya. Bot pasport bo'yicha tekshiradi, lekin boshqa
  agentlik orqali ham topshirgan bo'lishi mumkin — mijozdan so'rang.
- Shaxsiy ma'lumotlar (pasport, rasm): serverni himoyalang, `data/` ni hech kimga bermang,
  mavsum tugagach eski arizalarni o'chiring. O'zbekistonning "Shaxsga doir ma'lumotlar to'g'risida"gi
  qonuni talablariga rioya qiling.
- CAPTCHA'ni avtomatik yechish yoki ommaviy bot yuborish **qo'llanilmaydi** — bu sayt qoidalarini buzadi
  va arizalar bekor qilinishiga olib kelishi mumkin.
- Biznes sifatida ishlash uchun YaTT/MChJ ro'yxatdan o'tkazish va soliq masalalarini hal qilish kerak.

## Testlar

```bash
pip install -r requirements-dev.txt
pytest -q
```
Avto-to'ldiruvchi testi Chromium'da soxta HTML formada ishlaydi
(`PW_CHROMIUM=/yo'l/chromium` orqali boshqa brauzer ko'rsatish mumkin).

## Tuzilma

```
bot/
  fields.py        forma sxemasi va dinamik savollar
  validators.py    javoblarni tekshirish
  photo.py         rasmni 600x600 / ≤240KB ga keltirish
  i18n.py          uz / ru / en matnlar
  db.py            SQLite (aiosqlite)
  render.py        ko'rib chiqish matni
  export.py        ZIP paket
  handlers/        user, form, payment, admin
filler/
  __main__.py      Playwright avto-to'ldiruvchi
  values.py        ariza → forma qiymatlari
  selectors.json   maydon lokatorlari (sozlanadi)
tests/
```

## Salomlashuvchi bot (`salom_bot/`)

Alohida, oddiy bot: foydalanuvchini ismi va kun vaqtiga qarab salomlaydi, tugmalar bilan ishlaydi.

- Pastki tugmalar: **👋 Salom**, **😊 Kayfiyat**, **🕒 Vaqt**, **🌟 Tilak**, **ℹ️ Bot haqida**
- Kayfiyat — inline tugmalar (🤩 Zo'r / 🙂 Yaxshi / 😴 Charchadim / 😔 Yomon), har biriga javob
- Tilak — tasodifiy tilak + **🔄 Yana bitta tilak** tugmasi

```bash
# @BotFather dan yangi bot oching, tokenni .env ga yozing: SALOM_BOT_TOKEN=...
python -m salom_bot
```

**🎵 Sokin musiqa (web app).** `webapp/index.html` — fonda klassik musiqa chaladigan sahifa.
GitHub Pages'ga qo'ying (Settings → Pages → branch, `/ (root)`), so'ng botni manzil bilan ishga tushiring:

```bash
WEBAPP_URL=https://<login>.github.io/greencard/webapp/ SALOM_BOT_TOKEN=... python -m salom_bot
```
Shunda bot klaviaturasida **🎵 Sokin musiqa** tugmasi va chat menyusida **🎵 Musiqa** tugmasi paydo bo'ladi.
