"""Arizani avto-to'ldiruvchi uchun ZIP paketga eksport qilish.

Paket tarkibi:
    application.json   — ichma-ich ma'lumotlar (fields.to_structured)
    photos/main.photo.jpg, photos/spouse.photo.jpg, photos/child.0.photo.jpg ...
"""
from __future__ import annotations

import io
import json
import zipfile

from .db import Application, Database
from .fields import photo_paths, to_structured


def build_package(db: Database, app: Application) -> bytes:
    data = {
        "id": app.id,
        "season": app.season,
        "created_at": app.created_at,
        **to_structured(app.answers),
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("application.json", json.dumps(data, ensure_ascii=False, indent=2))
        for path in photo_paths(app.answers):
            file = db.photo_path(app.id, path)
            if file.exists():
                zf.write(file, f"photos/{path}.jpg")
    return buf.getvalue()
