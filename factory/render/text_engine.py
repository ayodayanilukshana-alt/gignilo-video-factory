"""
V25 Multi-Script Mixed Text Engine (`factory/render/text_engine.py`).
Eliminates tofu boxes (`▯▯▯▯`) permanently when mixing Sinhala + English or Hindi + English!
Splits every string into contiguous script runs (`si` -> NotoSansSinhala, `hi` -> NotoSansDevanagari,
`en`/digits/symbols -> DejaVuSans/Montserrat) and renders them on one exact shared baseline with RAQM shaping.
"""
import os
from pathlib import Path
import httpx
from PIL import ImageDraw, ImageFont, features

HAS_RAQM = bool(features.check("raqm"))

FONT_URLS = {
    "si_bold": "https://github.com/google/fonts/raw/main/ofl/notosanssinhala/NotoSansSinhala%5Bwdth%2Cwght%5D.ttf",
    "hi_bold": "https://github.com/google/fonts/raw/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf",
    "en_bold": "https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
}

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _find_font_file(candidates: list[str], fallback_key: str, font_cache: Path) -> str | None:
    for p in candidates:
        if os.path.exists(p):
            return p
    font_cache.mkdir(parents=True, exist_ok=True)
    local_p = font_cache / f"{fallback_key}.ttf"
    if local_p.exists() and local_p.stat().st_size > 20_000:
        return str(local_p)
    url = FONT_URLS.get(fallback_key)
    if url:
        try:
            with httpx.Client(timeout=25, follow_redirects=True) as client:
                r = client.get(url)
            if r.status_code == 200 and len(r.content) > 20_000:
                local_p.write_bytes(r.content)
                return str(local_p)
        except Exception:
            pass
    return None


def ensure_fonts(font_cache: Path) -> dict[str, str]:
    si_font = _find_font_file(
        [
            "/usr/share/fonts/truetype/noto/NotoSansSinhala-ExtraBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansSinhala-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansSinhalaUI-Bold.ttf",
            "C:/Windows/Fonts/iskpotab.ttf",
            "C:/Windows/Fonts/NirmalaB.ttf",
        ],
        "si_bold",
        font_cache,
    )
    hi_font = _find_font_file(
        [
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-ExtraBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Bold.ttf",
            "C:/Windows/Fonts/NirmalaB.ttf",
        ],
        "hi_bold",
        font_cache,
    )
    en_font = _find_font_file(
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ],
        "en_bold",
        font_cache,
    )
    fallback = en_font or si_font or hi_font or ""
    return {"si": si_font or fallback, "hi": hi_font or fallback, "en": en_font or fallback, "ui": en_font or fallback}


def get_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    try:
        if HAS_RAQM:
            f = ImageFont.truetype(path, size=int(size), layout_engine=ImageFont.Layout.RAQM)
        else:
            f = ImageFont.truetype(path, size=int(size))
    except Exception:
        f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def split_script_runs(text: str) -> list[tuple[str, str]]:
    """
    Splits mixed text into contiguous ('si'|'hi'|'en', segment) runs.
    Spaces & common punctuation stay attached cleanly; digits/Latin ALWAYS use 'en' font (ZERO tofu!).
    """
    if not text:
        return []
    runs: list[tuple[str, str]] = []
    cur = ""
    buf: list[str] = []

    for ch in text:
        o = ord(ch)
        if 0x0D80 <= o <= 0x0DFF:
            sc = "si"
        elif 0x0900 <= o <= 0x097F:
            sc = "hi"
        elif ch in ("\u200d", "\u200c"):
            sc = cur or "si"
        elif ch.isspace() or ch in ".,!?;:—–-()[]\"'•·/":
            sc = "neutral"
        else:
            sc = "en"

        if sc == "neutral":
            if not cur:
                cur = "en"
            buf.append(ch)
        elif not cur:
            cur = sc
            buf.append(ch)
        elif sc == cur:
            buf.append(ch)
        else:
            runs.append((cur, "".join(buf)))
            cur = sc
            buf = [ch]
    if buf:
        runs.append((cur or "en", "".join(buf)))
    return runs


def measure_mixed(draw: ImageDraw.ImageDraw, text: str, fonts: dict[str, str], size: int) -> tuple[int, int]:
    runs = split_script_runs(text)
    if not runs:
        return (0, 0)
    total_w = 0.0
    max_h = int(size * 1.1)
    for sc, seg in runs:
        f = get_font(fonts.get(sc, fonts["en"]), size)
        try:
            adv = float(draw.textlength(seg, font=f))
        except Exception:
            b = draw.textbbox((0, 0), seg, font=f)
            adv = float(b[2] - b[0])
        try:
            b = draw.textbbox((0, 0), seg, font=f)
            max_h = max(max_h, int(b[3] - b[1]))
        except Exception:
            pass
        total_w += adv
    return max(1, int(round(total_w))), max_h


def draw_mixed(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    fonts: dict[str, str],
    size: int,
    fill,
    *,
    stroke_width: int = 0,
    stroke_fill=None,
) -> int:
    """Draws a single line of mixed Sinhala/Hindi/English text on one exact shared baseline (ZERO tofu!)."""
    runs = split_script_runs(text)
    if not runs:
        return 0
    en_f = get_font(fonts["en"], size)
    try:
        ref_ascent, _ = en_f.getmetrics()
    except Exception:
        ref_ascent = size
    cx = float(x)
    for sc, seg in runs:
        f = get_font(fonts.get(sc, fonts["en"]), size)
        try:
            asc, _ = f.getmetrics()
            dy = ref_ascent - asc
        except Exception:
            dy = 0
        draw.text(
            (int(round(cx)), int(round(y + dy))),
            seg,
            font=f,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=stroke_fill,
        )
        try:
            cx += float(draw.textlength(seg, font=f))
        except Exception:
            b = draw.textbbox((0, 0), seg, font=f)
            cx += float(b[2] - b[0])
    return int(round(cx - x))


def wrap_mixed(draw: ImageDraw.ImageDraw, text: str, fonts: dict[str, str], size: int, max_w: int, max_lines: int = 3) -> list[str]:
    words = [w for w in (text or "").strip().split() if w]
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for w in words[1:]:
        test = f"{cur} {w}"
        tw, _ = measure_mixed(draw, test, fonts, size)
        if tw <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
            if len(lines) >= max_lines - 1:
                break
    used = sum(len(l.split()) for l in lines)
    if used < len(words):
        tail = " ".join(words[used:])
        tw, _ = measure_mixed(draw, tail, fonts, size)
        while tw > max_w and len(tail) > 8:
            tail = tail[:-2].rstrip()
            tw, _ = measure_mixed(draw, tail + "…", fonts, size)
            if tw <= max_w:
                tail += "…"
                break
        lines.append(tail)
    return lines[:max_lines]


def draw_centered_mixed_block(
    draw: ImageDraw.ImageDraw,
    text: str,
    y_top: int,
    max_w: int,
    fonts: dict[str, str],
    size: int,
    fill,
    *,
    stroke_fill=None,
    stroke_width: int = 0,
    line_gap: int = 14,
    max_lines: int = 3,
    cx: int = 540,
) -> int:
    lines = wrap_mixed(draw, text, fonts, size, max_w, max_lines=max_lines)
    y = y_top
    for ln in lines:
        tw, th = measure_mixed(draw, ln, fonts, size)
        draw_mixed(draw, cx - tw // 2, y, ln, fonts, size, fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
        y += th + line_gap
    return y
