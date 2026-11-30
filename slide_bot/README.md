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
