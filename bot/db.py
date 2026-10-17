from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

import aiosqlite

# Arizaning hayot sikli:
# draft -> submitted (anketa tayyor, to'lov kutilmoqda) -> review (chek tekshirilmoqda)
#       -> paid (navbatda) -> done (topshirildi, confirmation bor) | rejected
ACTIVE_STATUSES = ("draft", "submitted", "review", "paid")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    lang        TEXT NOT NULL DEFAULT 'uz',
    username    TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS applications (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    season          TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'draft',
    answers         TEXT NOT NULL DEFAULT '{}',
    passport_no     TEXT,
    confirmation    TEXT,
    note            TEXT,
    payment_info    TEXT,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_app_user ON applications(user_id);
CREATE INDEX IF NOT EXISTS idx_app_passport ON applications(season, passport_no);
"""


@dataclass
class Application:
    id: int
    user_id: int
    season: str
    status: str
    answers: dict
    passport_no: str | None
    confirmation: str | None
    note: str | None
    payment_info: str | None
    created_at: str
    updated_at: str


class Database:
    def __init__(self, path: Path, photos_dir: Path):
        self.path = path
        self.photos_dir = photos_dir
        self.conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self.conn = await aiosqlite.connect(self.path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.executescript(SCHEMA)
        await self.conn.commit()

    async def close(self) -> None:
        if self.conn:
            await self.conn.close()

    # --- users ---
    async def get_lang(self, user_id: int) -> str | None:
        async with self.conn.execute("SELECT lang FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        return row["lang"] if row else None

    async def set_lang(self, user_id: int, lang: str, username: str | None) -> None:
        await self.conn.execute(
            "INSERT INTO users(user_id, lang, username) VALUES(?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET lang=excluded.lang, username=excluded.username",
            (user_id, lang, username),
        )
        await self.conn.commit()

    # --- applications ---
    @staticmethod
    def _row(row) -> Application | None:
        if not row:
            return None
        data = dict(row)
        data["answers"] = json.loads(data["answers"])
        return Application(**data)

    async def get_app(self, app_id: int) -> Application | None:
        async with self.conn.execute("SELECT * FROM applications WHERE id=?", (app_id,)) as cur:
            return self._row(await cur.fetchone())

    async def get_active_app(self, user_id: int) -> Application | None:
        q = f"SELECT * FROM applications WHERE user_id=? AND status IN ({','.join('?' * len(ACTIVE_STATUSES))}) ORDER BY id DESC LIMIT 1"
        async with self.conn.execute(q, (user_id, *ACTIVE_STATUSES)) as cur:
            return self._row(await cur.fetchone())

    async def get_last_app(self, user_id: int) -> Application | None:
        async with self.conn.execute(
            "SELECT * FROM applications WHERE user_id=? ORDER BY id DESC LIMIT 1", (user_id,)
        ) as cur:
            return self._row(await cur.fetchone())

    async def create_app(self, user_id: int, season: str, answers: dict | None = None) -> Application:
        cur = await self.conn.execute(
            "INSERT INTO applications(user_id, season, answers) VALUES(?,?,?)",
            (user_id, season, json.dumps(answers or {}, ensure_ascii=False)),
        )
        await self.conn.commit()
        return await self.get_app(cur.lastrowid)

    async def save_answers(self, app_id: int, answers: dict) -> None:
        await self.conn.execute(
            "UPDATE applications SET answers=?, passport_no=?, updated_at=datetime('now') WHERE id=?",
            (json.dumps(answers, ensure_ascii=False), answers.get("main.passport_number"), app_id),
        )
        await self.conn.commit()

    async def set_status(self, app_id: int, status: str, **extra) -> None:
        allowed = {"confirmation", "note", "payment_info"}
        cols = ["status=?", "updated_at=datetime('now')"]
        vals: list = [status]
        for k, v in extra.items():
            if k not in allowed:
                raise ValueError(k)
            cols.append(f"{k}=?")
            vals.append(v)
        await self.conn.execute(f"UPDATE applications SET {', '.join(cols)} WHERE id=?", (*vals, app_id))
        await self.conn.commit()

    async def find_duplicate(self, season: str, passport_no: str, exclude_id: int) -> Application | None:
        async with self.conn.execute(
            "SELECT * FROM applications WHERE season=? AND passport_no=? AND id<>? "
            "AND status IN ('submitted','review','paid','done') LIMIT 1",
            (season, passport_no, exclude_id),
        ) as cur:
            return self._row(await cur.fetchone())

    async def list_by_status(self, status: str, limit: int = 50) -> list[Application]:
        async with self.conn.execute(
            "SELECT * FROM applications WHERE status=? ORDER BY updated_at LIMIT ?", (status, limit)
        ) as cur:
            return [self._row(r) for r in await cur.fetchall()]

    async def stats(self) -> dict[str, int]:
        async with self.conn.execute("SELECT status, COUNT(*) c FROM applications GROUP BY status") as cur:
            return {r["status"]: r["c"] for r in await cur.fetchall()}

    async def delete_user_data(self, user_id: int) -> None:
        """Topshirilgan arizalarning faqat confirmation raqami saqlanadi, qolgani o'chiriladi."""
        async with self.conn.execute("SELECT id, status FROM applications WHERE user_id=?", (user_id,)) as cur:
            rows = await cur.fetchall()
        for r in rows:
            shutil.rmtree(self.app_photo_dir(r["id"]), ignore_errors=True)
        await self.conn.execute("DELETE FROM applications WHERE user_id=? AND status<>'done'", (user_id,))
        await self.conn.execute(
            "UPDATE applications SET answers='{}', passport_no=NULL, payment_info=NULL WHERE user_id=?", (user_id,)
        )
        await self.conn.commit()

    # --- photos ---
    def app_photo_dir(self, app_id: int) -> Path:
        return self.photos_dir / str(app_id)

    def photo_path(self, app_id: int, field_path: str) -> Path:
        return self.app_photo_dir(app_id) / f"{field_path}.jpg"
