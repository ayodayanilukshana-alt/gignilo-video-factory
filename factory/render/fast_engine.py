"""
GIGNILO V25 Zero-Template Ad-Agency Lightning Render Engine (`factory/render/fast_engine.py`).
Pure Python (Pillow + RAQM HarfBuzz + AI-Coded 2D Motion Sandbox) + Parallel Multi-Core FFmpeg Pipes.
Renders 1080x1920 @ 30fps H.264 in ~20-35 seconds with:
  - ZERO tofu boxes (`▯▯▯`) via true multi-script run rendering (`text_engine.py`)
  - ZERO repeated templates: per-video AI `visual_identity` (`bg_style`, `frame_style`, `caption_style`, `outro_style`)
  - TRUE on-the-fly AI-coded 2D animations (`ai_animation` via `ai_motion.py`)
  - ZERO duplicate images on split/polaroid shots
  - ZERO hardcoded hardcoded orbit or hardcoded radar leaks!
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import logging
import math
import os
from pathlib import Path
import subprocess
import time
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from factory.render.ai_motion import compile_ai_motion
from factory.render.text_engine import (
    draw_centered_mixed_block,
    draw_mixed,
    ensure_fonts,
    get_font,
    measure_mixed,
)

log = logging.getLogger("vf.render.fast")
W, H = 1080, 1920

PALETTE_SEEDS = [
    {"lightBg": "#F5EFE6", "darkBg": "#0A101D", "accent": "#D4FF00", "accent2": "#38BDF8", "danger": "#F43F5E"},
    {"lightBg": "#F4F1EA", "darkBg": "#120B1E", "accent": "#F59E0B", "accent2": "#A78BFA", "danger": "#FB7185"},
    {"lightBg": "#EEF4F2", "darkBg": "#06161B", "accent": "#2DD4BF", "accent2": "#FACC15", "danger": "#EF4444"},
    {"lightBg": "#F7F2EC", "darkBg": "#160D0A", "accent": "#FB923C", "accent2": "#38BDF8", "danger": "#E11D48"},
    {"lightBg": "#F1F4F9", "darkBg": "#0B1120", "accent": "#38BDF8", "accent2": "#A3E635", "danger": "#F43F5E"},
    {"lightBg": "#FBF5EE", "darkBg": "#140F1C", "accent": "#E879F9", "accent2": "#FDE047", "danger": "#EF4444"},
    {"lightBg": "#EFECE6", "darkBg": "#0F1412", "accent": "#4ADE80", "accent2": "#F97316", "danger": "#EF4444"},
    {"lightBg": "#F8F4F0", "darkBg": "#180C12", "accent": "#FF4D6D", "accent2": "#00E5FF", "danger": "#FACC15"},
]

BG_STYLES = ["cinema_noir", "paper_editorial", "bold_colorblock", "gradient_aurora", "newspaper_archive", "minimal_studio"]
FRAME_STYLES = ["full_bleed", "editorial_shadow", "sharp_swiss", "film_strip"]
CAPTION_STYLES = ["clean_stroke", "highlight_bar", "tiktok_pop", "cinema_sub"]
OUTRO_STYLES = ["kinetic_poster", "minimal_banner", "split_card", "cinema_end"]


def _hex_to_rgb(hx: str, default: tuple[int, int, int] = (212, 255, 0)) -> tuple[int, int, int]:
    s = (hx or "").strip().lstrip("#")
    if len(s) == 6:
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        except Exception:
            pass
    return default


def _rgb_luma(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def _ink_on(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    return (10, 14, 22) if _rgb_luma(rgb) > 142 else (248, 250, 252)


def _ensure_vivid(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    mx, mn = max(rgb), min(rgb)
    if mx < 120 or (mx - mn) < 35:
        return (212, 255, 0)
    return rgb


def _resolve_theme_and_identity(style_id: str, custom_palette: dict | None, visual_identity: dict | None) -> tuple[dict, dict]:
    seed_i = int(hashlib.sha1(str(style_id or "s1").encode()).hexdigest()[:6], 16)
    base = dict(PALETTE_SEEDS[seed_i % len(PALETTE_SEEDS)])
    if isinstance(custom_palette, dict):
        for k in ("lightBg", "darkBg", "accent", "accent2", "danger"):
            v = str(custom_palette.get(k) or "").strip()
            if len(v) == 7 and v.startswith("#"):
                base[k] = v
    acc = _ensure_vivid(_hex_to_rgb(base["accent"], (212, 255, 0)))
    acc2 = _ensure_vivid(_hex_to_rgb(base["accent2"], (56, 189, 248)))
    danger = _hex_to_rgb(base["danger"], (244, 63, 94))
    dark_bg = _hex_to_rgb(base["darkBg"], (10, 16, 29))
    light_bg = _hex_to_rgb(base["lightBg"], (245, 239, 230))
    if _rgb_luma(dark_bg) > 58:
        dark_bg = (10, 16, 29)
    if _rgb_luma(light_bg) < 198:
        light_bg = (245, 239, 230)

    theme = {
        "darkBg": dark_bg,
        "lightBg": light_bg,
        "accent": acc,
        "accent2": acc2,
        "danger": danger,
        "inkDark": (248, 250, 252),
        "inkLight": (15, 23, 42),
    }

    vi = visual_identity if isinstance(visual_identity, dict) else {}
    bg_s = str(vi.get("bg_style") or "").strip().lower()
    fr_s = str(vi.get("frame_style") or "").strip().lower()
    cp_s = str(vi.get("caption_style") or "").strip().lower()
    ot_s = str(vi.get("outro_style") or "").strip().lower()

    identity = {
        "bg_style": bg_s if bg_s in BG_STYLES else BG_STYLES[seed_i % len(BG_STYLES)],
        "frame_style": fr_s if fr_s in FRAME_STYLES else FRAME_STYLES[(seed_i // 3) % len(FRAME_STYLES)],
        "caption_style": cp_s if cp_s in CAPTION_STYLES else CAPTION_STYLES[(seed_i // 7) % len(CAPTION_STYLES)],
        "outro_style": ot_s if ot_s in OUTRO_STYLES else OUTRO_STYLES[(seed_i // 11) % len(OUTRO_STYLES)],
    }
    return theme, identity


def _fit_cover(img: Image.Image | None, tw: int, th: int) -> Image.Image:
    if img is None:
        return Image.new("RGB", (tw, th), (12, 18, 30))
    iw, ih = img.size
    scale = max(tw / max(1, iw), th / max(1, ih))
    nw, nh = max(tw, int(round(iw * scale))), max(th, int(round(ih * scale)))
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return resized.crop((left, top, left + tw, top + th))


def _ken_burns_frame(src_rgb: Image.Image | None, tw: int, th: int, prog: float, zoom_in: bool = True, pan_dir: int = 0) -> Image.Image:
    if src_rgb is None:
        return Image.new("RGB", (tw, th), (12, 18, 30))
    p = max(0.0, min(1.0, prog))
    sc = (1.0 + 0.12 * p) if zoom_in else (1.12 - 0.12 * p)
    iw, ih = src_rgb.size
    target_ar = tw / float(th)
    src_ar = iw / float(max(1, ih))
    if src_ar > target_ar:
        base_h = ih
        base_w = int(ih * target_ar)
    else:
        base_w = iw
        base_h = int(iw / target_ar)
    cw = max(16, int(base_w / sc))
    ch = max(16, int(base_h / sc))
    max_dx = max(0, (iw - cw) // 2)
    dx = int(pan_dir * max_dx * 0.40 * (p - 0.5)) if max_dx > 0 else 0
    cx = max(0, min(iw - cw, (iw - cw) // 2 + dx))
    cy = max(0, min(ih - ch, (ih - ch) // 2))
    return src_rgb.crop((cx, cy, cx + cw, cy + ch)).resize((tw, th), Image.Resampling.BILINEAR)


def _rounded_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def _make_vignette_overlay(w: int, h: int, top_alpha: int = 135, bottom_alpha: int = 225) -> Image.Image:
    strip = Image.new("RGBA", (1, h), (0, 0, 0, 0))
    sp = strip.load()
    for y in range(h):
        a = 0
        if y < int(h * 0.25):
            t = 1.0 - (y / (h * 0.25))
            a = int(top_alpha * t * t)
        elif y > int(h * 0.50):
            t = (y - h * 0.50) / (h * 0.50)
            a = int(bottom_alpha * (t ** 1.35))
        sp[0, y] = (6, 9, 16, min(245, a))
    return strip.resize((w, h), Image.Resampling.NEAREST)


def _make_dynamic_bg(theme: dict, identity: dict, is_dark: bool, seed: int = 0) -> Image.Image:
    """6 genuinely different studio background worlds (NO single repeated dark-grid template!)."""
    bg_style = identity["bg_style"]
    acc = theme["accent"]
    acc2 = theme["accent2"]
    dark_bg = theme["darkBg"]
    light_bg = theme["lightBg"]

    if bg_style == "paper_editorial" and not is_dark:
        img = Image.new("RGB", (W, H), light_bg)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        # Editorial top/bottom accent rule bars
        dr.rectangle([0, 0, W, 14], fill=(acc[0], acc[1], acc[2], 255))
        for y in range(180, H, 160):
            dr.line([(60, y), (W - 60, y)], fill=(15, 23, 42, 14), width=1)
        img.paste(ov, (0, 0), ov)
        return img

    if bg_style == "gradient_aurora":
        # Rich smooth vertical multi-tone cinematic gradient
        strip = Image.new("RGB", (1, H), dark_bg)
        sp = strip.load()
        c1 = dark_bg if is_dark else light_bg
        c2 = (min(255, int(c1[0] * 0.65 + acc[0] * 0.22)), min(255, int(c1[1] * 0.65 + acc[1] * 0.22)), min(255, int(c1[2] * 0.65 + acc[2] * 0.22)))
        c3 = (min(255, int(c1[0] * 0.72 + acc2[0] * 0.18)), min(255, int(c1[1] * 0.72 + acc2[1] * 0.18)), min(255, int(c1[2] * 0.72 + acc2[2] * 0.18)))
        for y in range(H):
            t = y / float(H - 1)
            if t < 0.5:
                k = t * 2.0
                r = int(c1[0] * (1 - k) + c2[0] * k)
                g = int(c1[1] * (1 - k) + c2[1] * k)
                b = int(c1[2] * (1 - k) + c2[2] * k)
            else:
                k = (t - 0.5) * 2.0
                r = int(c2[0] * (1 - k) + c3[0] * k)
                g = int(c2[1] * (1 - k) + c3[1] * k)
                b = int(c2[2] * (1 - k) + c3[2] * k)
            sp[0, y] = (r, g, b)
        return strip.resize((W, H), Image.Resampling.NEAREST)

    if bg_style == "bold_colorblock":
        base = dark_bg if is_dark else light_bg
        img = Image.new("RGB", (W, H), base)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        if seed % 2 == 0:
            dr.polygon([(0, 0), (W, 0), (W, 420), (0, 290)], fill=(acc[0], acc[1], acc[2], 32))
            dr.polygon([(0, H - 380), (W, H - 520), (W, H), (0, H)], fill=(acc2[0], acc2[1], acc2[2], 26))
        else:
            dr.rectangle([0, 0, 26, H], fill=(acc[0], acc[1], acc[2], 210))
            dr.ellipse([W - 460, -180, W + 220, 500], fill=(acc2[0], acc2[1], acc2[2], 28))
        img.paste(ov, (0, 0), ov)
        return img

    if bg_style == "newspaper_archive":
        base = (240, 232, 214) if not is_dark else (18, 16, 14)
        img = Image.new("RGB", (W, H), base)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        ink = (22, 18, 14, 34) if not is_dark else (245, 236, 215, 22)
        dr.rectangle([38, 38, W - 38, H - 38], outline=ink, width=3)
        dr.rectangle([48, 48, W - 48, H - 48], outline=ink, width=1)
        img.paste(ov, (0, 0), ov)
        return img

    # cinema_noir / minimal_studio (clean spotlight, NO repetitive grid lines!)
    base = dark_bg if is_dark else light_bg
    img = Image.new("RGB", (W, H), base)
    glow = Image.new("RGBA", (108, 192), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gx = 22 if seed % 2 == 0 else 86
    gy = 38 if seed % 3 == 0 else 138
    gd.ellipse([gx - 54, gy - 54, gx + 54, gy + 54], fill=(acc[0], acc[1], acc[2], 34 if is_dark else 24))
    glow = glow.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.Resampling.BILINEAR)
    img.paste(glow, (0, 0), glow)
    return img


def _load_media_image(cache_dir: Path, fname: str | None) -> Image.Image | None:
    if not fname:
        return None
    p = cache_dir / fname
    if not p.exists():
        return None
    try:
        return Image.open(p).convert("RGB")
    except Exception:
        return None


def _decode_video_frames(video_path: Path, tw: int, th: int, n_frames: int, fps: int) -> list[Image.Image]:
    if not video_path.exists():
        return []
    cmd = [
        "ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", str(video_path),
        "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},fps={fps}",
        "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, check=True, timeout=45)
        raw = proc.stdout
        fb = tw * th * 3
        count = min(n_frames, len(raw) // fb)
        frames = [Image.frombytes("RGB", (tw, th), raw[i * fb : (i + 1) * fb]) for i in range(count)]
        while frames and len(frames) < n_frames:
            frames.append(frames[-1])
        return frames
    except Exception as e:
        log.debug("Video decode fallback for %s: %s", video_path.name, str(e)[:80])
        return []


def _group_caption_phrases(words: list[dict], max_words: int = 4) -> list[dict]:
    phrases: list[dict] = []
    buf: list[dict] = []
    for w in words:
        buf.append(w)
        txt = str(w.get("disp") or "")
        end_punct = txt.endswith((".", "!", "?", "।", ","))
        if len(buf) >= max_words or (end_punct and len(buf) >= 2):
            phrases.append({"start": float(buf[0]["start"]), "end": float(buf[-1]["end"]), "words": list(buf)})
            buf = []
    if buf:
        phrases.append({"start": float(buf[0]["start"]), "end": float(buf[-1]["end"]), "words": list(buf)})
    return phrases


def _render_caption_overlay(
    phrase: dict,
    active_idx: int,
    fonts: dict[str, str],
    lang: str,
    accent: tuple[int, int, int],
    caption_style: str,
) -> Image.Image:
    """
    Renders ZERO-TOFU mixed-script subtitles in 4 distinct modern creator styles!
    Every English + Sinhala/Hindi word renders cleanly on the exact same baseline!
    """
    pill_w, pill_h = 1000, 185
    canvas = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    words = phrase["words"]
    full_line = " ".join(str(w.get("disp") or "") for w in words).strip()
    if not full_line:
        return canvas

    font_sz = 46 if lang == "si" else (48 if lang == "hi" else 52)
    tw, th = measure_mixed(draw, full_line, fonts, font_sz)
    while tw > pill_w - 84 and font_sz > 30:
        font_sz -= 3
        tw, th = measure_mixed(draw, full_line, fonts, font_sz)

    space_w, _ = measure_mixed(draw, " ", fonts, font_sz)
    word_widths = [measure_mixed(draw, str(w.get("disp") or ""), fonts, font_sz)[0] for w in words]
    total_w = sum(word_widths) + space_w * max(0, len(words) - 1)
    cx = (pill_w - total_w) // 2
    ty = (pill_h - th) // 2 - 4

    if caption_style == "highlight_bar":
        bx = max(12, cx - 34)
        bw = min(pill_w - 24, total_w + 68)
        draw.rounded_rectangle([bx, ty - 18, bx + bw, ty + th + 24], radius=16, fill=(8, 12, 20, 224))
    elif caption_style == "cinema_sub":
        bx = max(12, cx - 38)
        bw = min(pill_w - 24, total_w + 76)
        draw.rectangle([bx, ty - 14, bx + bw, ty + th + 20], fill=(0, 0, 0, 195))
        draw.rectangle([bx, ty + th + 16, bx + bw, ty + th + 21], fill=(accent[0], accent[1], accent[2], 255))
    elif caption_style == "tiktok_pop":
        bx = max(12, cx - 32)
        bw = min(pill_w - 24, total_w + 64)
        draw.rounded_rectangle([bx, ty - 18, bx + bw, ty + th + 24], radius=28, fill=(10, 14, 24, 215), outline=(accent[0], accent[1], accent[2], 185), width=3)

    # `clean_stroke` draws crisp bold stroke text directly on video (zero heavy black box!)
    for wi, w in enumerate(words):
        wt = str(w.get("disp") or "")
        ww = word_widths[wi]
        is_act = (wi == active_idx)
        if is_act:
            if caption_style in ("tiktok_pop", "highlight_bar"):
                draw.rounded_rectangle([cx - 10, ty - 6, cx + ww + 10, ty + th + 10], radius=12, fill=(accent[0], accent[1], accent[2], 255))
                draw_mixed(draw, cx, ty, wt, fonts, font_sz, _ink_on(accent))
            else:
                draw_mixed(draw, cx, ty, wt, fonts, font_sz, (accent[0], accent[1], accent[2], 255), stroke_width=5, stroke_fill=(0, 0, 0))
        else:
            sw = 5 if caption_style == "clean_stroke" else 3
            draw_mixed(draw, cx, ty, wt, fonts, font_sz, (255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0))
        cx += ww + space_w
    return canvas


def _draw_outro_frame(
    theme: dict,
    identity: dict,
    shot: dict,
    fonts: dict[str, str],
    lang: str,
    f: int,
) -> Image.Image:
    """4 distinct ad-agency outro designs (NO more identical green G circle on every video!)."""
    outro_style = identity["outro_style"]
    acc = theme["accent"]
    acc2 = theme["accent2"]
    enter = min(1.0, (f / 8.0) ** 0.7)
    handle = str(shot.get("outro_handle") or "@GigniloBot • Link in Bio")
    sub_o = str(shot.get("outro_sub") or "24/7 Remote Jobs • Freelance Tasks • Bounties")
    pill = str(shot.get("outro_pill") or "NEVER PAY TO APPLY")

    is_light_outro = outro_style in ("kinetic_poster", "split_card")
    frame = _make_dynamic_bg(theme, identity, is_dark=not is_light_outro, seed=77)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    if outro_style == "kinetic_poster":
        # Full bold Swiss poster style
        dr.rectangle([0, 0, W, int(680 * enter)], fill=(acc[0], acc[1], acc[2], 255))
        draw_centered_mixed_block(dr, "GIGNILO", 250, 960, fonts, 132, _ink_on(acc), max_lines=1)
        draw_centered_mixed_block(dr, handle, 780, 920, fonts, 56, theme["inkLight"], max_lines=2)
        draw_centered_mixed_block(dr, sub_o, 925, 880, fonts, 38, (51, 65, 85), max_lines=2)
        pw, ph = measure_mixed(dr, pill, fonts, 32)
        dr.rounded_rectangle([W // 2 - pw // 2 - 36, 1110, W // 2 + pw // 2 + 36, 1110 + ph + 28], radius=24, fill=(15, 23, 42, 255))
        draw_mixed(dr, W // 2 - pw // 2, 1122, pill, fonts, 32, (acc[0], acc[1], acc[2], 255))

    elif outro_style == "split_card":
        # Clean top/bottom split ad card
        dr.rounded_rectangle([70, 390, W - 70, 1210], radius=36, fill=(11, 17, 30, 255), outline=(acc[0], acc[1], acc[2], 255), width=6)
        dr.rounded_rectangle([70, 390, W - 70, 650], radius=36, fill=(acc[0], acc[1], acc[2], 255))
        draw_centered_mixed_block(dr, "GIGNILO", 460, 880, fonts, 96, _ink_on(acc), max_lines=1)
        draw_centered_mixed_block(dr, handle, 725, 840, fonts, 50, (255, 255, 255), max_lines=2)
        draw_centered_mixed_block(dr, sub_o, 865, 820, fonts, 36, (203, 213, 225), max_lines=2)
        draw_centered_mixed_block(dr, pill, 1080, 820, fonts, 32, (253, 164, 175), max_lines=1)

    elif outro_style == "minimal_banner":
        # Sleek luxury dark editorial CTA
        bar_w = int(760 * enter)
        dr.rectangle([W // 2 - bar_w // 2, 540, W // 2 + bar_w // 2, 548], fill=(acc[0], acc[1], acc[2], 255))
        draw_centered_mixed_block(dr, "GIGNILO", 590, 920, fonts, 118, (255, 255, 255), max_lines=1)
        hw, hh = measure_mixed(dr, handle, fonts, 48)
        pw = min(940, hw + 90)
        dr.rounded_rectangle([W // 2 - pw // 2, 770, W // 2 + pw // 2, 770 + hh + 38], radius=16, fill=(acc[0], acc[1], acc[2], 255))
        draw_mixed(dr, W // 2 - hw // 2, 784, handle, fonts, 48, _ink_on(acc))
        draw_centered_mixed_block(dr, sub_o, 920, 880, fonts, 36, (203, 213, 225), max_lines=2)
        draw_centered_mixed_block(dr, pill, 1100, 840, fonts, 30, acc2, max_lines=1)

    else:
        # cinema_end
        dr.rounded_rectangle([85, 510, W - 85, 1130], radius=24, fill=(10, 15, 26, 225), outline=(acc2[0], acc2[1], acc2[2], 220), width=4)
        draw_centered_mixed_block(dr, "JOIN FREE ON TELEGRAM", 575, 840, fonts, 32, acc, max_lines=1)
        draw_centered_mixed_block(dr, handle, 660, 860, fonts, 58, (255, 255, 255), max_lines=2)
        draw_centered_mixed_block(dr, sub_o, 835, 820, fonts, 36, (203, 213, 225), max_lines=2)
        draw_centered_mixed_block(dr, pill, 1020, 820, fonts, 30, (253, 164, 175), max_lines=1)

    frame.paste(ov, (0, 0), ov)
    return frame


def _render_single_shot_clip(task: dict) -> dict:
    shot = task["shot"]
    shot_idx = task["idx"]
    start_s = float(task["start_s"])
    n_frames = int(task["n_frames"])
    fps = int(task["fps"])
    lang = task["lang"]
    theme = task["theme"]
    identity = task["identity"]
    fonts = task["fonts"]
    cache_dir = Path(task["cache_dir"])
    out_mp4 = Path(task["out_mp4"])
    phrases = task["phrases"]
    show_footer_from = float(task["show_footer_from"])
    footer_text = task["footer_text"]

    st = str(shot.get("type") or "full_broll")
    is_dark = str(shot.get("mode") or "dark") != "light"
    acc = theme["accent"]
    acc2 = theme["accent2"]
    fg = theme["inkDark"] if is_dark else theme["inkLight"]
    muted = (203, 213, 225) if is_dark else (51, 65, 85)
    frame_style = identity["frame_style"]
    caption_style = identity["caption_style"]

    # Pre-load primary, secondary & tertiary media cleanly (NO duplicate recycling on split/polaroid!)
    m_file = shot.get("media_file")
    m_type = str(shot.get("media_type") or "image")
    m_file2 = shot.get("media_file_2")
    m_type2 = str(shot.get("media_type_2") or "image")
    m_file3 = shot.get("media_file_3")

    vid_frames_1: list[Image.Image] = []
    vid_frames_2: list[Image.Image] = []
    img_1: Image.Image | None = None
    img_2: Image.Image | None = None

    if m_file:
        p1 = cache_dir / m_file
        if (m_type == "video" or str(m_file).lower().endswith(".mp4")) and p1.exists():
            tw_v, th_v = (W, H) if st == "full_broll" else ((W, H // 2) if st == "dual_video_split" else (940, 740))
            vid_frames_1 = _decode_video_frames(p1, tw_v, th_v, n_frames, fps)
            if vid_frames_1:
                img_1 = vid_frames_1[0]
        else:
            img_1 = _load_media_image(cache_dir, m_file)

    # STRICT ANTI-DUPLICATE: Only load m_file2 if it is a DIFFERENT file from m_file!
    if m_file2 and m_file2 != m_file:
        p2 = cache_dir / m_file2
        if (m_type2 == "video" or str(m_file2).lower().endswith(".mp4")) and p2.exists():
            vid_frames_2 = _decode_video_frames(p2, W, H // 2, n_frames, fps)
            if vid_frames_2:
                img_2 = vid_frames_2[0]
        else:
            img_2 = _load_media_image(cache_dir, m_file2)

    img_3 = _load_media_image(cache_dir, m_file3) if (m_file3 and m_file3 not in (m_file, m_file2)) else None

    # Auto-downgrade split/polaroid/mosaic to crisp full_broll / entity_spotlight if distinct second image is missing!
    if st in ("dual_video_split", "polaroid_stack") and not (vid_frames_2 or img_2):
        st = "full_broll" if (vid_frames_1 or img_1) else "quote_spotlight"
    if st == "media_mosaic" and not (img_2 and img_3):
        st = "media_card" if (vid_frames_1 or img_1) else "quote_spotlight"

    # Compile custom on-the-fly AI 2D motion function if `ai_animation`!
    ai_motion_fn = None
    if st == "ai_animation" and shot.get("motion_code"):
        ai_motion_fn = compile_ai_motion(str(shot.get("motion_code") or ""), theme, fonts)
        if ai_motion_fn is None:
            st = "full_broll" if (vid_frames_1 or img_1) else "quote_spotlight"

    stage_bg = _make_dynamic_bg(theme, identity, is_dark, seed=shot_idx)
    vig = _make_vignette_overlay(W, H)

    ambient_bg = stage_bg
    if img_1 and st in ("entity_spotlight", "media_card", "polaroid_stack"):
        ambient_bg = ImageEnhance.Brightness(_fit_cover(img_1, W, H).filter(ImageFilter.GaussianBlur(28))).enhance(0.32)

    # Pre-render static mixed-script text overlay (ZERO tofu boxes!)
    static_text_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(static_text_ov)

    badge = str(shot.get("badge") or "").strip()
    headline = str(shot.get("headline") or "").strip()
    subtext = str(shot.get("subtext") or "").strip()
    entity_name = str(shot.get("entity_name") or "").strip()

    if st in ("full_broll", "entity_spotlight", "media_card", "polaroid_stack", "media_mosaic"):
        if badge:
            bw, bh = measure_mixed(td, badge.upper(), fonts, 28)
            pw = min(900, bw + 50)
            rad = 6 if frame_style == "sharp_swiss" else 28
            td.rounded_rectangle([W // 2 - pw // 2, 128, W // 2 + pw // 2, 128 + bh + 22], radius=rad, fill=(acc[0], acc[1], acc[2], 245))
            draw_mixed(td, W // 2 - bw // 2, 138, badge.upper(), fonts, 28, _ink_on(acc))
        if st == "full_broll":
            if headline:
                draw_centered_mixed_block(td, headline, 1135, 930, fonts, 56 if lang == "si" else 62, (255, 255, 255, 255), stroke_fill=(0, 0, 0), stroke_width=6, max_lines=3)
        elif st == "entity_spotlight":
            lbl = entity_name or headline
            if lbl:
                draw_centered_mixed_block(td, lbl, 1175, 920, fonts, 58 if lang == "si" else 64, (255, 255, 255, 255), stroke_fill=(0, 0, 0), stroke_width=5, max_lines=2)
            if subtext or (headline and headline != lbl):
                draw_centered_mixed_block(td, subtext or headline, 1315, 880, fonts, 36, acc, stroke_fill=(0, 0, 0), stroke_width=3, max_lines=2)
        elif st in ("media_card", "polaroid_stack", "media_mosaic"):
            if headline:
                col_h = (255, 255, 255, 255) if (st != "media_mosaic" or is_dark) else fg
                draw_centered_mixed_block(td, headline, 215, 920, fonts, 52 if lang == "si" else 56, col_h, stroke_fill=(0, 0, 0) if is_dark else None, stroke_width=4 if is_dark else 0, max_lines=2)
            if subtext:
                draw_centered_mixed_block(td, subtext, 1295, 900, fonts, 34, (226, 232, 240) if is_dark else muted, max_lines=2)

    elif st == "dual_video_split":
        top_lbl = str(shot.get("top_label") or headline or "").strip()
        bot_lbl = str(shot.get("bottom_label") or subtext or "").strip()
        mid_lbl = str(shot.get("center_badge") or "VS").strip().upper()
        if top_lbl:
            lw, lh = measure_mixed(td, top_lbl, fonts, 38)
            td.rounded_rectangle([54, 150, min(W - 54, 54 + lw + 44), 150 + lh + 26], radius=14, fill=(10, 14, 24, 225), outline=(acc[0], acc[1], acc[2], 255), width=3)
            draw_mixed(td, 76, 161, top_lbl, fonts, 38, (255, 255, 255, 255))
        if bot_lbl:
            lw, lh = measure_mixed(td, bot_lbl, fonts, 38)
            td.rounded_rectangle([54, H // 2 + 54, min(W - 54, 54 + lw + 44), H // 2 + 54 + lh + 26], radius=14, fill=(10, 14, 24, 225), outline=(acc2[0], acc2[1], acc2[2], 255), width=3)
            draw_mixed(td, 76, H // 2 + 65, bot_lbl, fonts, 38, (255, 255, 255, 255))
        td.rectangle([0, H // 2 - 4, W, H // 2 + 4], fill=(acc[0], acc[1], acc[2], 255))
        mw, mh = measure_mixed(td, mid_lbl, fonts, 40)
        pw = max(130, mw + 56)
        td.rounded_rectangle([W // 2 - pw // 2, H // 2 - mh // 2 - 16, W // 2 + pw // 2, H // 2 + mh // 2 + 16], radius=32, fill=(acc[0], acc[1], acc[2], 255))
        draw_mixed(td, W // 2 - mw // 2, H // 2 - mh // 2 - 2, mid_lbl, fonts, 40, _ink_on(acc))

    cap_cache: dict[tuple[int, int], Image.Image] = {}
    card_rad = 0 if frame_style == "sharp_swiss" else 28
    card_mask_940 = _rounded_mask(940, 740, card_rad) if card_rad > 0 else None
    hero_mask_780 = _rounded_mask(780, 860, 0 if frame_style == "sharp_swiss" else 38)
    mosaic_top_mask = _rounded_mask(940, 440, 20)
    mosaic_sub_mask = _rounded_mask(455, 420, 20)

    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-video_track_timescale", "90000",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    trans = str(shot.get("transition") or "whip-left")
    zoom_in = (shot_idx % 2 == 0)
    pan_dir = 1 if (shot_idx % 3 == 0) else (-1 if shot_idx % 3 == 1 else 0)

    try:
        for f in range(n_frames):
            prog = f / float(max(1, n_frames - 1))
            t_local = f / float(fps)
            t_global = start_s + t_local
            enter = min(1.0, (f / 7.0) ** 0.65)

            if st == "ai_animation" and ai_motion_fn is not None:
                frame = stage_bg.copy()
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dr = ImageDraw.Draw(ov)

                def _dt(x, y, text, size=42, color=None, align="center", max_w=880, stroke=0):
                    col = color if color is not None else fg
                    txt = str(text or "")
                    if not txt:
                        return
                    if align == "center":
                        draw_centered_mixed_block(
                            dr, txt, int(y), int(max_w), fonts, int(size), col,
                            stroke_fill=(0, 0, 0) if stroke else None, stroke_width=int(stroke),
                            cx=int(x), max_lines=3,
                        )
                    else:
                        draw_mixed(dr, int(x), int(y), txt, fonts, int(size), col, stroke_width=int(stroke), stroke_fill=(0, 0, 0) if stroke else None)

                try:
                    ai_motion_fn(dr, W, H, prog, t_local, theme, _dt)
                except Exception:
                    pass
                frame.paste(ov, (0, 0), ov)

            elif st == "full_broll" and (vid_frames_1 or img_1):
                frame = vid_frames_1[f % len(vid_frames_1)].copy() if vid_frames_1 else _ken_burns_frame(img_1, W, H, prog, zoom_in=zoom_in, pan_dir=pan_dir)
                frame.paste(vig, (0, 0), vig)
                frame.paste(static_text_ov, (0, 0), static_text_ov)

            elif st == "entity_spotlight" and (vid_frames_1 or img_1):
                frame = ambient_bg.copy()
                src_ent = vid_frames_1[f % len(vid_frames_1)] if vid_frames_1 else img_1
                hero = _ken_burns_frame(src_ent, 780, 860, prog, zoom_in=True, pan_dir=0)
                y_off = int((1.0 - enter) * 65)
                bd = ImageDraw.Draw(frame)
                if frame_style == "sharp_swiss":
                    bd.rectangle([168, 268 + y_off, 948, 1128 + y_off], fill=acc)
                    frame.paste(hero, (150, 250 + y_off))
                elif frame_style == "editorial_shadow":
                    bd.rounded_rectangle([162, 264 + y_off, 942, 1124 + y_off], radius=38, fill=(0, 0, 0))
                    frame.paste(hero, (150, 250 + y_off), hero_mask_780)
                else:
                    bd.rounded_rectangle([144, 244 + y_off, 936, 1116 + y_off], radius=42, outline=acc, width=6)
                    frame.paste(hero, (150, 250 + y_off), hero_mask_780)
                frame.paste(static_text_ov, (0, 0), static_text_ov)

            elif st == "dual_video_split" and (vid_frames_1 or img_1) and (vid_frames_2 or img_2):
                frame = Image.new("RGB", (W, H), theme["darkBg"])
                top_f = vid_frames_1[f % len(vid_frames_1)] if vid_frames_1 else _ken_burns_frame(img_1, W, H // 2, prog, zoom_in=True, pan_dir=1)
                bot_f = vid_frames_2[f % len(vid_frames_2)] if vid_frames_2 else _ken_burns_frame(img_2, W, H // 2, prog, zoom_in=False, pan_dir=-1)
                frame.paste(top_f, (0, 0))
                frame.paste(bot_f, (0, H // 2))
                frame.paste(vig, (0, 0), vig)
                frame.paste(static_text_ov, (0, 0), static_text_ov)

            elif st == "polaroid_stack" and (vid_frames_1 or img_1) and (vid_frames_2 or img_2):
                frame = ambient_bg.copy()
                p1_src = vid_frames_1[f % len(vid_frames_1)] if vid_frames_1 else img_1
                p2_src = vid_frames_2[f % len(vid_frames_2)] if vid_frames_2 else img_2
                p1_img = _ken_burns_frame(p1_src, 680, 520, prog, zoom_in=True)
                pol1 = Image.new("RGBA", (730, 610), (250, 248, 244, 255))
                pol1.paste(p1_img, (25, 25))
                pol1 = pol1.rotate(-4, expand=True, resample=Image.Resampling.BILINEAR)
                frame.paste(pol1, (65, 360 + int((1.0 - enter) * 75)), pol1)
                p2_img = _ken_burns_frame(p2_src, 640, 480, prog, zoom_in=False)
                pol2 = Image.new("RGBA", (690, 570), (250, 248, 244, 255))
                pol2.paste(p2_img, (25, 25))
                pol2 = pol2.rotate(5, expand=True, resample=Image.Resampling.BILINEAR)
                e2 = min(1.0, max(0.0, (f - 4) / 7.0))
                frame.paste(pol2, (310, 675 + int((1.0 - e2) * 85)), pol2)
                frame.paste(static_text_ov, (0, 0), static_text_ov)

            elif st == "media_mosaic" and img_1 and img_2 and img_3:
                frame = stage_bg.copy()
                m1 = _ken_burns_frame(img_1, 940, 440, prog, zoom_in=True)
                m2 = _ken_burns_frame(img_2, 455, 420, prog, zoom_in=False)
                m3 = _ken_burns_frame(img_3, 455, 420, prog, zoom_in=True)
                frame.paste(m1, (70, 390), mosaic_top_mask)
                frame.paste(m2, (70, 855), mosaic_sub_mask)
                frame.paste(m3, (555, 855), mosaic_sub_mask)
                frame.paste(static_text_ov, (0, 0), static_text_ov)

            elif st == "media_card" and (vid_frames_1 or img_1):
                frame = ambient_bg.copy()
                card_img = vid_frames_1[f % len(vid_frames_1)] if vid_frames_1 else _ken_burns_frame(img_1, 940, 740, prog, zoom_in=zoom_in, pan_dir=pan_dir)
                y_off = int((1.0 - enter) * 60)
                bd = ImageDraw.Draw(frame)
                if frame_style == "sharp_swiss":
                    bd.rectangle([86, 456 + y_off, 1026, 1196 + y_off], fill=acc)
                    frame.paste(card_img, (70, 440 + y_off))
                elif frame_style == "film_strip":
                    bd.rectangle([48, 412 + y_off, 1032, 1208 + y_off], fill=(12, 12, 14))
                    for sx in range(74, 1010, 76):
                        bd.rectangle([sx, 420 + y_off, sx + 38, 434 + y_off], fill=(230, 230, 230))
                        bd.rectangle([sx, 1186 + y_off, sx + 38, 1200 + y_off], fill=(230, 230, 230))
                    frame.paste(card_img, (70, 440 + y_off))
                elif frame_style == "editorial_shadow":
                    bd.rounded_rectangle([84, 454 + y_off, 1024, 1194 + y_off], radius=28, fill=(0, 0, 0))
                    frame.paste(card_img, (70, 440 + y_off), card_mask_940)
                else:
                    bd.rounded_rectangle([64, 434 + y_off, 1016, 1186 + y_off], radius=32, outline=acc, width=5)
                    frame.paste(card_img, (70, 440 + y_off), card_mask_940)
                frame.paste(static_text_ov, (0, 0), static_text_ov)

            elif st == "brand_outro":
                frame = _draw_outro_frame(theme, identity, shot, fonts, lang, f)

            else:
                # High-impact mixed-script kinetic typography / stat / pull-quote slide (ZERO tofu!)
                frame = stage_bg.copy()
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dr = ImageDraw.Draw(ov)
                y_off = int((1.0 - enter) * 55)
                if st == "kinetic_marquee":
                    bgw = (str(shot.get("bg_word") or "STORY").upper() + "  •  ") * 5
                    mf = get_font(fonts["ui"], 92)
                    dx = int((f * 9) % 480)
                    dr.text((-dx, 320), bgw, font=mf, fill=(acc[0], acc[1], acc[2], 24))
                    dr.text((-480 + dx, 1120), bgw, font=mf, fill=(acc2[0], acc2[1], acc2[2], 24))
                if badge:
                    bw, bh = measure_mixed(dr, badge.upper(), fonts, 28)
                    dr.rounded_rectangle([W // 2 - bw // 2 - 28, 420 + y_off, W // 2 + bw // 2 + 28, 420 + y_off + bh + 22], radius=24, fill=(acc[0], acc[1], acc[2], 255))
                    draw_mixed(dr, W // 2 - bw // 2, 430 + y_off, badge.upper(), fonts, 28, _ink_on(acc))
                if st == "stat_slam":
                    val = str(shot.get("stat_value") or headline or "")
                    draw_centered_mixed_block(dr, val, 580 + y_off, 960, fonts, 138, acc if is_dark else theme["danger"], max_lines=1)
                    lbl = str(shot.get("stat_label") or headline or "")
                    if lbl and lbl != val:
                        draw_centered_mixed_block(dr, lbl, 785 + y_off, 900, fonts, 48, fg, max_lines=3)
                else:
                    if st == "quote_spotlight":
                        bar_h = int(340 * enter)
                        dr.rounded_rectangle([88, 560, 102, 560 + bar_h], radius=6, fill=(acc[0], acc[1], acc[2], 255))
                    main_txt = headline or str(shot.get("doc_excerpt") or "")
                    y_end = draw_centered_mixed_block(dr, main_txt, 580 + y_off, 880, fonts, 60 if lang == "si" else 66, fg, line_gap=18, max_lines=4)
                    if subtext:
                        draw_centered_mixed_block(dr, subtext, y_end + 34, 860, fonts, 36, muted, max_lines=2)
                frame.paste(ov, (0, 0), ov)

            # Fast 3-frame entry transition
            if shot_idx > 0 and f < 3:
                if trans == "flash":
                    fl = Image.new("RGBA", (W, H), (255, 255, 255, int(155 * (1.0 - f / 3.0))))
                    frame.paste(fl, (0, 0), fl)
                elif trans == "zoom-punch":
                    zsc = 1.0 + 0.13 * (1.0 - f / 3.0)
                    cw, ch = int(W / zsc), int(H / zsc)
                    frame = frame.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.Resampling.BILINEAR)
                elif trans in ("whip-left", "whip-right"):
                    shift = int(200 * (1.0 - f / 3.0)) * (1 if trans == "whip-left" else -1)
                    canvas_s = Image.new("RGB", (W, H), theme["darkBg"])
                    canvas_s.paste(frame, (shift, 0))
                    frame = canvas_s

            # Zero-tofu, zero-delay word-highlighted caption overlay
            for p_i, ph in enumerate(phrases):
                if ph["start"] - 0.04 <= t_global <= ph["end"] + 0.14:
                    act_w = 0
                    for wi, wobj in enumerate(ph["words"]):
                        if t_global >= float(wobj["start"]) - 0.03:
                            act_w = wi
                    ckey = (p_i, act_w)
                    if ckey not in cap_cache:
                        cap_cache[ckey] = _render_caption_overlay(ph, act_w, fonts, lang, acc, caption_style)
                    cap_img = cap_cache[ckey]
                    frame.paste(cap_img, (40, 1465), cap_img)
                    break

            if t_global >= show_footer_from and footer_text:
                f_ov = Image.new("RGBA", (W, 50), (0, 0, 0, 0))
                fdr = ImageDraw.Draw(f_ov)
                fw, _ = measure_mixed(fdr, footer_text, fonts, 22)
                draw_mixed(fdr, W // 2 - fw // 2, 10, footer_text, fonts, 22, (203, 213, 225, 200))
                frame.paste(f_ov, (0, 1825), f_ov)

            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg shot render failed for {shot.get('id')} (rc={rc})")

    return {"idx": shot_idx, "path": str(out_mp4), "frames": n_frames}


def render_fast_video(
    *,
    shots: list[dict],
    words: list[dict],
    style_id: str,
    custom_palette: dict | None,
    visual_identity: dict | None = None,
    lang: str,
    fps: int,
    total_dur: float,
    cache_dir: Path,
    work_dir: Path,
    out_silent_mp4: Path,
    footer: str = "Pay & eligibility vary • Never pay to apply",
) -> Path:
    t0 = time.perf_counter()
    work_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir = work_dir / "_fast_chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    fonts = ensure_fonts(work_dir.parent / "_fonts")
    theme, identity = _resolve_theme_and_identity(style_id, custom_palette, visual_identity)
    phrases = _group_caption_phrases(words, max_words=4)
    show_footer_from = max(0.0, total_dur - 10.0)

    tasks: list[dict] = []
    frame_cursor = 0
    total_frames = max(fps * 10, int(round(total_dur * fps)))

    for idx, sh in enumerate(shots):
        is_last = (idx == len(shots) - 1)
        if is_last:
            end_frame = max(frame_cursor + fps * 2, total_frames)
        else:
            nxt_start_s = float(shots[idx + 1].get("start_s", sh.get("end_s", (frame_cursor / fps) + 2.5)))
            end_frame = max(frame_cursor + int(fps * 1.1), int(round(nxt_start_s * fps)))
        n_frames = max(30, end_frame - frame_cursor)
        sh_start_s = frame_cursor / float(fps)
        sh_end_s = (frame_cursor + n_frames) / float(fps)
        local_phrases = [ph for ph in phrases if ph["end"] >= sh_start_s - 0.25 and ph["start"] <= sh_end_s + 0.25]
        tasks.append({
            "idx": idx,
            "shot": sh,
            "start_s": sh_start_s,
            "n_frames": n_frames,
            "fps": fps,
            "lang": lang,
            "theme": theme,
            "identity": identity,
            "fonts": fonts,
            "cache_dir": str(cache_dir),
            "out_mp4": str(chunks_dir / f"chunk_{idx:03d}.mp4"),
            "phrases": local_phrases,
            "show_footer_from": show_footer_from,
            "footer_text": footer,
        })
        frame_cursor += n_frames

    max_workers = max(1, min(4, os.cpu_count() or 2))
    results: list[dict] = []
    if max_workers == 1 or len(tasks) <= 2:
        for t in tasks:
            results.append(_render_single_shot_clip(t))
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futs = [ex.submit(_render_single_shot_clip, t) for t in tasks]
            for fut in as_completed(futs):
                results.append(fut.result())

    results.sort(key=lambda r: r["idx"])
    concat_list = chunks_dir / "concat.txt"
    concat_list.write_text("\n".join(f"file '{Path(r['path']).as_posix()}'" for r in results) + "\n", encoding="utf-8")

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", "-movflags", "+faststart", str(out_silent_mp4)],
        check=True,
    )
    elapsed = time.perf_counter() - t0
    log.info("⚡ V25 ZERO-TEMPLATE RENDER COMPLETE: %d shots (%s/%s/%s) in %.1fs on %d cores!", len(results), identity["bg_style"], identity["frame_style"], identity["caption_style"], elapsed, max_workers)
    return out_silent_mp4
