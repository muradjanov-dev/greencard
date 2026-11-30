"""Deck modelidan chiroyli 16:9 .pptx fayl yasash (python-pptx)."""
import io
from dataclasses import dataclass

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

from .ai import Deck, Slide

W, H = Inches(13.333), Inches(7.5)


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    surface: str
    text: str
    muted: str
    accent: str
    accent2: str
    font: str = "Calibri"


THEMES = {
    "ocean": Theme("🌊 Okean", "0F172A", "1E293B", "F8FAFC", "94A3B8", "38BDF8", "818CF8"),
    "light": Theme("☀️ Yorug'", "FFFFFF", "F1F5F9", "0F172A", "475569", "2563EB", "0EA5E9"),
    "forest": Theme("🌿 O'rmon", "F7F5EF", "E8E4D8", "1C2A1E", "5B6B5D", "2F7D4F", "C08A2E"),
    "sunset": Theme("🌅 Shafaq", "1F1135", "2E1A4F", "FFF7ED", "C4B5FD", "F97316", "EC4899"),
    "mono": Theme("⬛ Minimal", "FAFAFA", "EDEDED", "111111", "555555", "111111", "E11D48"),
}


def _rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def _rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = _rgb(color)
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def _text(slide, x, y, w, h, text, size, color, theme, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = theme.font
    r.font.color.rgb = _rgb(color)
    return tb


def _bullets(slide, x, y, w, h, items, theme, size):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(size * 0.6)
        dot = p.add_run()
        dot.text = "●  "
        dot.font.size = Pt(size * 0.7)
        dot.font.color.rgb = _rgb(theme.accent)
        r = p.add_run()
        r.text = item
        r.font.size = Pt(size)
        r.font.name = theme.font
        r.font.color.rgb = _rgb(theme.text)


def _fit(items, base=24, box_lines=10, chars_per_line=60):
    """Matn hajmiga qarab shrift o'lchamini kichraytirish."""
    size = base
    while size > 14:
        cpl = chars_per_line * base / size
        lines = sum(max(1, -(-len(t) // int(cpl))) for t in items) + len(items) * 0.6
        if lines * size <= box_lines * base:
            break
        size -= 2
    return size


def _base(prs, theme, idx=None, total=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    _rect(slide, 0, 0, W, H, theme.bg)
    if idx is not None:
        _text(slide, W - Inches(1.6), H - Inches(0.6), Inches(1.2), Inches(0.4),
              f"{idx} / {total}", 11, theme.muted, theme, align=PP_ALIGN.RIGHT)
    return slide


def _title_bar(slide, title, theme):
    _rect(slide, Inches(0.7), Inches(0.75), Inches(0.12), Inches(0.75), theme.accent)
    _text(slide, Inches(1.0), Inches(0.6), Inches(11.5), Inches(1.0), title, 34,
          theme.text, theme, bold=True, anchor=MSO_ANCHOR.MIDDLE)


def _cover(prs, deck: Deck, theme: Theme):
    s = _base(prs, theme)
    _rect(s, 0, 0, Inches(0.35), H, theme.accent)
    _rect(s, Inches(9.6), Inches(-1.5), Inches(5.5), Inches(5.5), theme.surface, MSO_SHAPE.OVAL)
    _rect(s, Inches(11.0), Inches(4.6), Inches(3.2), Inches(3.2), theme.accent2, MSO_SHAPE.OVAL)
    _text(s, Inches(1.0), Inches(2.2), Inches(9.5), Inches(2.2), deck.title, 48,
          theme.text, theme, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    _rect(s, Inches(1.05), Inches(4.6), Inches(1.6), Inches(0.08), theme.accent)
    _text(s, Inches(1.0), Inches(4.85), Inches(9.0), Inches(1.4), deck.subtitle, 20,
          theme.muted, theme)


def _render(prs, sl: Slide, theme: Theme, idx: int, total: int):
    s = _base(prs, theme, idx, total)

    if sl.layout == "section":
        _rect(s, 0, 0, Inches(5.2), H, theme.accent)
        _text(s, Inches(0.8), Inches(2.6), Inches(3.8), Inches(2), f"{idx:02d}", 96,
              theme.bg, theme, bold=True)
        _text(s, Inches(5.9), Inches(2.4), Inches(6.8), Inches(1.6), sl.title, 40,
              theme.text, theme, bold=True, anchor=MSO_ANCHOR.BOTTOM)
        _text(s, Inches(5.9), Inches(4.1), Inches(6.8), Inches(1.5), sl.subtitle, 20,
              theme.muted, theme)

    elif sl.layout == "big_number":
        _title_bar(s, sl.title, theme)
        _text(s, Inches(0.8), Inches(2.0), Inches(11.7), Inches(2.6), sl.highlight or "—",
              96, theme.accent, theme, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        _text(s, Inches(1.5), Inches(4.7), Inches(10.3), Inches(1.8), sl.subtitle, 24,
              theme.muted, theme, align=PP_ALIGN.CENTER)

    elif sl.layout == "quote":
        _rect(s, Inches(0.9), Inches(1.2), Inches(11.5), Inches(5.0), theme.surface,
              MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
        _text(s, Inches(1.3), Inches(0.7), Inches(2), Inches(2), "“", 140, theme.accent,
              theme, bold=True)
        size = 32 if len(sl.highlight) < 140 else 24
        _text(s, Inches(1.8), Inches(2.0), Inches(9.8), Inches(2.9), sl.highlight, size,
              theme.text, theme, anchor=MSO_ANCHOR.MIDDLE)
        _text(s, Inches(1.8), Inches(5.1), Inches(9.8), Inches(0.7),
              f"— {sl.subtitle}" if sl.subtitle else sl.title, 18, theme.muted, theme)

    elif sl.layout == "two_columns":
        _title_bar(s, sl.title, theme)
        size = _fit(sl.left_points + sl.right_points, base=20, box_lines=14, chars_per_line=40)
        for i, (head, pts, col) in enumerate((
            (sl.left_heading, sl.left_points, theme.accent),
            (sl.right_heading, sl.right_points, theme.accent2),
        )):
            x = Inches(0.8 + i * 6.0)
            card = _rect(s, x, Inches(1.9), Inches(5.7), Inches(4.9), theme.surface,
                         MSO_SHAPE.ROUNDED_RECTANGLE)
            card.adjustments[0] = 0.05
            _rect(s, x, Inches(1.9), Inches(5.7), Inches(0.1), col)
            _text(s, x + Inches(0.35), Inches(2.15), Inches(5.0), Inches(0.7), head, 24,
                  col, theme, bold=True)
            _bullets(s, x + Inches(0.35), Inches(2.95), Inches(5.0), Inches(3.7), pts, theme, size)

    else:  # bullets
        _title_bar(s, sl.title, theme)
        has_sub = bool(sl.subtitle.strip())
        if has_sub:
            _text(s, Inches(1.0), Inches(1.6), Inches(11.5), Inches(0.6), sl.subtitle, 18,
                  theme.muted, theme)
        top = Inches(2.4 if has_sub else 2.0)
        size = _fit(sl.bullets, base=24, box_lines=11 if has_sub else 12)
        _rect(s, Inches(10.4), Inches(2.2), Inches(2.3), Inches(2.3), theme.surface, MSO_SHAPE.OVAL)
        _rect(s, Inches(11.4), Inches(4.0), Inches(1.3), Inches(1.3), theme.accent2, MSO_SHAPE.OVAL)
        _bullets(s, Inches(1.0), top, Inches(9.1), H - top - Inches(0.8), sl.bullets, theme, size)

    if sl.notes:
        s.notes_slide.notes_text_frame.text = sl.notes


def build_pptx(deck: Deck, theme_key: str = "ocean") -> bytes:
    theme = THEMES.get(theme_key, THEMES["ocean"])
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(W), Emu(H)
    _cover(prs, deck, theme)
    total = len(deck.slides)
    for i, sl in enumerate(deck.slides, 1):
        _render(prs, sl, theme, i, total)
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()
