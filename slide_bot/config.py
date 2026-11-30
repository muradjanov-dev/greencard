import os
from dataclasses import dataclass, field


def _load_dotenv(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip())


_load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str = os.environ.get("SLIDE_BOT_TOKEN", "")
    # gemini (bepul kvota) | claude (pullik)
    provider: str = os.environ.get("LLM_PROVIDER", "gemini").strip().lower()
    gemini_key: str = os.environ.get("GEMINI_API_KEY", "")
    gemini_model: str = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    model: str = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
    effort: str = os.environ.get("CLAUDE_EFFORT", "medium")
    # Har bir foydalanuvchi uchun kunlik limit (0 = cheklovsiz)
    daily_limit: int = int(os.environ.get("DAILY_LIMIT", "5"))
    admin_ids: frozenset[int] = field(
        default_factory=lambda: frozenset(
            int(x) for x in os.environ.get("ADMIN_IDS", "").replace(" ", "").split(",") if x
        )
    )


config = Config()
