# Slayd bot — AI bilan taqdimot yasovchi Telegram bot

Foydalanuvchi mavzuni yozadi → slaydlar sonini (5–15) va dizaynni tanlaydi →
bot 30–90 soniyada tayyor **PowerPoint (.pptx)** faylni yuboradi.

- AI (bepul Gemini yoki Claude) mazmunni strukturalangan JSON ko'rinishida yozadi (sarlavha, punktlar,
  taqqoslash ustunlari, katta raqam, iqtibos, bo'lim sahifasi, ma'ruzachi izohlari).
- `python-pptx` ulardan 16:9 formatdagi slaydlar chizadi; 5 ta dizayn mavzusi:
  Okean, Yorug', O'rmon, Shafaq, Minimal.
- Taqdimot tili = mavzu yozilgan til (o'zbek / rus / ingliz).
- Har bir foydalanuvchiga kunlik bepul limit (`DAILY_LIMIT`), bir vaqtda bitta so'rov.

## Ishga tushirish

```bash
pip install -r slide_bot/requirements.txt
cp slide_bot/.env.example .env      # tokenlarni to'ldiring
python -m slide_bot
```

1. **Bot token:** Telegram'da @BotFather → `/newbot` → tokenni `SLIDE_BOT_TOKEN` ga yozing.
2. **Bepul AI kaliti:** https://aistudio.google.com/apikey → Google akkaunt bilan kiring →
   "Create API key" → `GEMINI_API_KEY` ga yozing. Karta talab qilinmaydi.

## Bepul variant (standart)

`LLM_PROVIDER=gemini` — Google Gemini API'ning bepul kvotasi ishlatiladi, hech narsa to'lamaysiz.
Bepul kvotada daqiqa/kunlik so'rovlar soni cheklangan; limit tugasa bot foydalanuvchiga
"1 daqiqadan keyin urinib ko'ring" deydi. Agar `GEMINI_MODEL` dagi model bepul tarifdan
chiqarilgan bo'lsa, AI Studio'dagi joriy bepul Flash model nomini yozing.

> Eslatma: bepul tarifda Google kiritilgan ma'lumotlardan o'z mahsulotlarini yaxshilash
> uchun foydalanishi mumkin — maxfiy mavzular uchun pullik variantni tanlang.

## Pullik variant (Claude, sifatliroq)

`LLM_PROVIDER=claude` va `ANTHROPIC_API_KEY` (console.anthropic.com). Claude API'da bepul tarif yo'q:

| `CLAUDE_MODEL` | 10 slaydli taqdimot (taxminan) |
|---|---|
| `claude-opus-5-5` (standart, eng sifatli) | ~$0.05–0.15 |
| `claude-sonnet-5-5` | ~$0.03–0.08 |
| `claude-haiku-5-5` (eng arzon) | ~$0.002–0.005 |

Xarajatni nazorat qilish uchun `DAILY_LIMIT` dan foydalaning va console'da oylik limit qo'ying.

## Sayt versiyasi

Xuddi shu imkoniyatlar brauzerda: mavzu → slaydlar soni → dizayn → oldindan ko'rish va `.pptx` yuklab olish.

```bash
python -m slide_bot.web          # http://localhost:8080  (port: PORT o'zgaruvchisi)
```

- AI kaliti serverda qoladi, brauzerga chiqmaydi.
- Har bir IP uchun kunlik limit (`DAILY_LIMIT`) va bir vaqtda ko'pi bilan
  `WEB_CONCURRENCY_LIMIT` (standart 3) ta so'rov.

**Internetga bepul joylash (masalan, Render.com):** GitHub repo'ni ulang → New Web Service →
Build: `pip install -r slide_bot/requirements.txt`, Start: `python -m slide_bot.web` →
Environment'ga `LLM_PROVIDER=gemini` va `GEMINI_API_KEY` ni qo'shing.
Bepul tarifda server faol bo'lmasa uxlab qoladi, birinchi ochilish 30–60 soniya kechikishi mumkin.
