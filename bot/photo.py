"""DV rasm talablari: JPEG, 600x600 piksel, kvadrat, 240 KB dan oshmasin.

Rasmni markazdan kvadrat qilib kesamiz, 600x600 ga keltiramiz va sifatni
pasaytirib 240 KB ga sig'diramiz. Yuz/fon tekshiruvi qilinmaydi — bu
admin tomonidan ko'z bilan tekshiriladi (rasmiy "Photo Tool" ham bor).
"""
from __future__ import annotations

import io

from PIL import Image, ImageOps

SIZE = 600
MAX_BYTES = 240 * 1024
MIN_SOURCE = 600


class PhotoError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def process_photo(raw: bytes) -> bytes:
    try:
        img = Image.open(io.BytesIO(raw))
        img = ImageOps.exif_transpose(img)
    except Exception as e:  # noqa: BLE001 - har qanday buzuq fayl
        raise PhotoError("err_photo_read") from e

    w, h = img.size
    if min(w, h) < MIN_SOURCE:
        raise PhotoError("err_photo_small")
    # Juda cho'zilgan rasm — ehtimol, yuz kesilib ketadi.
    if max(w, h) / min(w, h) > 1.5:
        raise PhotoError("err_photo_ratio")

    img = img.convert("RGB")
    side = min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((SIZE, SIZE), Image.LANCZOS)

    for quality in range(92, 40, -4):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality, optimize=True)
        if buf.tell() <= MAX_BYTES:
            return buf.getvalue()
    raise PhotoError("err_photo_size")
