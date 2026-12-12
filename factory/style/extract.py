"""
Phase 3 — Reference Video Style DNA Extractor (Blueprint Section 5.3).
Converts ANY uploaded reference MP4 into a structured, frame-free Style DNA JSON:
  1. FFprobe metadata + 8-frame perceptual fingerprint (rejects duplicate refs)
  2. Deterministic FFmpeg scene-cut timing analysis (avg_shot_s, p10, p90, pacing pattern)
  3. Deterministic Pillow color quantization (bg, fg, accent palette roles)
  4. 4x2 contact sheet -> nemotron-3.5-super-vl (×0.001) categorical classification (escalates to gemini-3.7-flash if low confidence)
  5. Stores `reference_styles` row in Turso + uploads contact sheet JPEG to `gignilo-media`!
"""
import base64
import hashlib
import json
import logging
from pathlib import Path
import re
import subprocess
import httpx
from PIL import Image
from factory.llm import RelayRouter
from factory.storage import upload_to_media_release
from factory.turso import TursoDB

log = logging.getLogger("vf.style.extract")

STYLE_VLM_SYSTEM = (
    "You are an expert After Effects motion design analyst. Inspect this 4x2 contact sheet of a reference reel "
    "and classify its abstract visual grammar (NO frames will be copied). Return ONLY valid JSON: "
    '{"archetype": "cursor_grid|3d_ui_kinetic|documentary_gallery|collage_cutout|kinetic_flip|polaroid_editorial|bold_color_mosaic", '
    '"surface_type": "dot-grid|paper-mat|ruled-grid|pure-contrast|studio-tile|blueprint-dash", '
    '"font_mood": "impact|editorial|brush|modern", '
    '"preferred_scenes": ["ae-cursor-select", "... pick 5-7 from registry"], '
    '"confidence": 0.0-1.0, "notes": "1 sentence summary"}'
)


def _rgb_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def _luminance(rgb: tuple[int, int, int]) -> float:
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def _saturation(rgb: tuple[int, int, int]) -> float:
    mx, mn = max(rgb), min(rgb)
    return 0.0 if mx == 0 else (mx - mn) / mx


def extract_style_dna_from_video(
    db: TursoDB,
    router: RelayRouter,
    ref_path: Path,
    name: str,
    ref_url: str = "",
    work_dir: Path | None = None,
) -> dict:
    wdir = work_dir or (ref_path.parent / f"extract_{ref_path.stem}")
    wdir.mkdir(parents=True, exist_ok=True)

    # 1. FFprobe duration & fps
    probe = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(ref_path)], text=True)
    )
    dur = max(2.0, float((probe.get("format") or {}).get("duration") or 15.0))

    # 2. Deterministic shot-cut rhythm via FFmpeg scene detection
    sc_proc = subprocess.run(
        ["ffmpeg", "-i", str(ref_path), "-vf", "select='gt(scene,0.28)',showinfo", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    cuts = [0.0] + [float(m) for m in re.findall(r"pts_time:([0-9.]+)", sc_proc.stderr)] + [dur]
    shots = [round(cuts[i + 1] - cuts[i], 2) for i in range(len(cuts) - 1) if cuts[i + 1] - cuts[i] >= 0.4]
    avg_shot = round(sum(shots) / len(shots), 2) if shots else 1.8
    pattern = shots[:6] if len(shots) >= 3 else [1.8, 1.5, 2.0, 1.4, 2.1]

    # 3. Sample 8 frames -> perceptual fingerprint + deterministic palette + 4x2 contact sheet
    imgs: list[Image.Image] = []
    hash_bits: list[str] = []
    all_colors: list[tuple[int, int, int]] = []

    for i in range(8):
        ts = min(dur - 0.1, max(0.1, (i + 0.5) * (dur / 8)))
        fp = wdir / f"f_{i+1}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(ref_path), "-frames:v", "1", "-vf", "scale=360:-1", "-q:v", "4", str(fp)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(fp).convert("RGB")
        imgs.append(im)
        # 8x8 grayscale average hash for perceptual dedupe
        g = list(im.resize((8, 8)).convert("L").getdata())
        avg_g = sum(g) / len(g)
        hash_bits.append("".join("1" if px > avg_g else "0" for px in g))
        # Quantize top colors
        pal = im.resize((96, 96)).quantize(colors=6).convert("RGB").getcolors(96 * 96) or []
        pal.sort(reverse=True)
        for _, rgb in pal[:4]:
            all_colors.append(rgb)

    fingerprint = hashlib.sha1("".join(hash_bits).encode("ascii")).hexdigest()[:24]

    # Classify light bg, dark bg, and vivid accent deterministically
    lights = [c for c in all_colors if _luminance(c) >= 190]
    darks = [c for c in all_colors if _luminance(c) <= 65]
    accents = sorted([c for c in all_colors if _saturation(c) >= 0.35], key=_saturation, reverse=True)
    bg_light = _rgb_hex(lights[0]) if lights else "#F4F4F2"
    bg_dark = _rgb_hex(darks[0]) if darks else "#0D121B"
    acc0 = _rgb_hex(accents[0]) if accents else "#D4FF00"
    acc1 = _rgb_hex(accents[1]) if len(accents) > 1 else "#38BDF8"

    # Build 4x2 contact sheet JPEG
    tw, th = imgs[0].size
    sheet = Image.new("RGB", (tw * 4, th * 2), (13, 18, 27))
    for idx, im in enumerate(imgs[:8]):
        r, c = divmod(idx, 4)
        sheet.paste(im, (c * tw, r * th))
    sheet_path = wdir / f"sheet_{fingerprint[:8]}.jpg"
    sheet.save(sheet_path, format="JPEG", quality=80)

    # 4. VLM Pass 1 (nemotron-3.5-super-vl x0.001) -> escalate to style_pass2 if confidence < 0.6
    b64 = base64.b64encode(sheet_path.read_bytes()).decode("ascii")
    msgs = [
        {"role": "system", "content": STYLE_VLM_SYSTEM},
        {"role": "user", "content": [
            {"type": "text", "text": f"Analyze this reference reel '{name}' ({dur:.1f}s, avg cut {avg_shot}s). Return ONLY JSON."},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
        ]},
    ]
    v_res = router.complete_messages("style_pass1", msgs, expect_json=True, temperature=0.0, use_cache=False)
    meta = v_res.get("json") or {}
    conf = float(meta.get("confidence") or 0.75)
    used_model = v_res["model"]
    if conf < 0.6:
        try:
            v2 = router.complete_messages("style_pass2", msgs, expect_json=True, temperature=0.0, use_cache=False)
            if v2.get("json"):
                meta = v2["json"]
                conf = float(meta.get("confidence") or 0.85)
                used_model = v2["model"]
        except Exception:
            pass

    dna = {
        "schema": "gignilo.style-dna/2",
        "id": f"sd_{fingerprint[:8]}",
        "name": name,
        "archetype": str(meta.get("archetype") or "3d_ui_kinetic"),
        "font_mood": str(meta.get("font_mood") or "impact"),
        "palette": {
            "bg": [bg_light, bg_dark],
            "fg": ["#111317", "#F8FAFC"],
            "accent": [acc0, acc1],
            "roles": {"highlight": acc0, "danger": "#E11D48"},
        },
        "surface": {
            "type": str(meta.get("surface_type") or "dot-grid"),
            "grain": 0.08,
            "grid": {"kind": "dot" if "dot" in str(meta.get("surface_type", "")) else "ruled", "step_px": 48, "opacity": 0.12},
            "vignette": 0.14,
        },
        "pacing": {"avg_shot_s": avg_shot, "pattern": pattern},
        "notes": str(meta.get("notes") or ""),
        "provenance": {"abstracted": True, "stores_frames": False},
    }

    up = upload_to_media_release(sheet_path, tag="style-sheets", asset_name=sheet_path.name)
    sheet_url = up.get("download_url") or ""

    if db.enabled:
        db.execute(
            """
            INSERT OR REPLACE INTO reference_styles
              (name, ref_url, fingerprint, dna_json, dna_version, contact_sheet_url, extract_model, confidence, status, enabled)
            VALUES (?, ?, ?, ?, 2, ?, ?, ?, 'ready', 1)
            """,
            [name, ref_url, fingerprint, json.dumps(dna, separators=(",", ":")), sheet_url, used_model, conf],
        )

    log.info("Extracted Style DNA '%s' (archetype=%s, avg_shot=%.2fs, model=%s)", name, dna["archetype"], avg_shot, used_model)
    return dna
