from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: frozenset[int]
    price_uzs: int
    payment_provider_token: str
    payment_card: str
    season: str
    data_dir: Path

    @property
    def db_path(self) -> Path:
        return self.data_dir / "greencard.db"

    @property
    def photos_dir(self) -> Path:
        return self.data_dir / "photos"

    def price_text(self, lang: str = "uz") -> str:
        currency = {"uz": "so'm", "ru": "сум"}.get(lang, "UZS")
        return f"{self.price_uzs:,} {currency}".replace(",", " ")


def load_config() -> Config:
    _load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    token = os.environ.get("BOT_TOKEN", "")
    if not token:
        raise SystemExit("BOT_TOKEN topilmadi: .env faylini to'ldiring (.env.example ga qarang).")
    admins = frozenset(int(x) for x in os.environ.get("ADMIN_IDS", "").replace(" ", "").split(",") if x)
    if not admins:
        raise SystemExit("ADMIN_IDS bo'sh: kamida bitta admin Telegram ID sini kiriting.")
    data_dir = Path(os.environ.get("DATA_DIR", "data")).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    return Config(
        bot_token=token,
        admin_ids=admins,
        price_uzs=int(os.environ.get("PRICE_UZS", "50000")),
        payment_provider_token=os.environ.get("PAYMENT_PROVIDER_TOKEN", ""),
        payment_card=os.environ.get("PAYMENT_CARD", ""),
        season=os.environ.get("DV_SEASON", "DV-2028"),
        data_dir=data_dir,
    )
