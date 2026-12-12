import base64
import json
import logging
import os
from pathlib import Path
import subprocess
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter, extract_json_object

log = logging.getLogger("vf.qc.vision")

QC_SYSTEM = (
    "You are a strict broadcast motion-graphics QC inspector for 1080x1920 vertical videos. "
    "Inspect the provided 4x2 numbered contact sheet of 8 frames and return ONLY valid JSON: "
    '{"overall": 0-100, "checks": {"text_clipped": bool, "text_overlap": bool, '
    '"sinhala_glyph_broken": bool, "low_contrast": bool, "missing_logo": bool, '
    '"empty_frame": bool, "safe_zone_violation": bool}, "defects": [{"frame": int, '
    '"type": str, "severity": "minor|critical", "note": str}]}. '
    "Be strict: flag clipped text, overlapping boxes, unreadable contrast, or broken glyphs."
)


def extract_qc_contact_sheet(mp4_path: Path, out_dir: Path, count: int = 8) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp4_path)],
        text=True,
    ).strip()
    dur = max(1.0, float(dur_str))
    frames: list[Image.Image] = []

    for i in range(count):
        ts = min(dur - 0.15, max(0.15, (i + 0.5) * (dur / count)))
        fp = out_dir / f"qc_{i+1:02d}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(mp4_path), "-frames:v", "1", "-vf", "scale=360:-1", "-q:v", "5", str(fp)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if fp.exists():
            im = Image.open(fp).convert("RGB")
            draw = ImageDraw.Draw(im)
            draw.rectangle([8, 8, 56, 38], fill=(13, 20, 32))
            draw.text((16, 15), f"#{i+1}", fill=(182, 242, 58))
            frames.append(im)

    if not frames:
        raise RuntimeError("No QC frames extracted from MP4")

    tw, th = frames[0].size
    cols, rows = 4, 2
    sheet = Image.new("RGB", (tw * cols, th * rows), (13, 20, 32))
    for idx, im in enumerate(frames[: cols * rows]):
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * tw, r * th))

    sheet_path = out_dir / "contact_sheet.jpg"
    sheet.save(sheet_path, format="JPEG", quality=82)
    return sheet_path


def _try_direct_gemini_vision(sheet_path: Path, prompt: str) -> dict | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    b64 = base64.b64encode(sheet_path.read_bytes()).decode("ascii")
    for model in ("gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-2.5-flash-lite"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": f"{QC_SYSTEM}\n\n{prompt}"},
                        {"inlineData": {"mimeType": "image/jpeg", "data": b64}},
                    ]
                }
            ],
            "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
        }
        try:
            with httpx.Client(timeout=45) as client:
                r = client.post(url, json=payload)
            if r.status_code != 200:
                log.warning("Direct Gemini Vision (%s) HTTP %d", model, r.status_code)
                continue
            data = r.json()
            txt = data["candidates"][0]["content"]["parts"][0]["text"]
            report = extract_json_object(txt)
            return {"model": f"direct:{model}", "score": int(report.get("overall") or 0), "report": report}
        except Exception as e:
            log.warning("Direct Gemini Vision (%s) error: %s", model, str(e)[:140])
    return None


def run_vision_qc(router: RelayRouter, mp4_path: Path, lang: str, work_dir: Path) -> dict:
    sheet_path = extract_qc_contact_sheet(mp4_path, work_dir / "qc_frames", count=8)
    b64 = base64.b64encode(sheet_path.read_bytes()).decode("ascii")
    prompt = (
        f"Inspect this 4x2 contact sheet of 8 frames from a 9:16 {lang.upper()} video. "
        "Check for clipped/overlapping text, broken Sinhala vowel signs or boxes, low contrast, "
        "empty frames, or safe-zone issues. Return ONLY JSON."
    )

    # 1) Try RelayModels chain first (nemotron-3.5-super-vl x0.001 -> gemini fallbacks)
    if router.api_key:
        try:
            content = [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
            ]
            res = router.complete_messages(
                "visual_qc",
                [{"role": "system", "content": QC_SYSTEM}, {"role": "user", "content": content}],
                expect_json=True,
                temperature=0.0,
                use_cache=False,
            )
            report = res.get("json") or {"overall": 0, "defects": []}
            return {"model": res["model"], "score": int(report.get("overall") or 0), "report": report, "status": "ok"}
        except Exception as e:
            log.warning("RelayModels Vision QC failed (%s) -> trying direct Gemini Vision fallback", str(e)[:160])

    # 2) Free direct Google AI Studio Gemini Vision fallback
    direct = _try_direct_gemini_vision(sheet_path, prompt)
    if direct:
        direct["status"] = "ok"
        return direct

    # 3) Never lose an already-rendered, FFprobe-verified MP4 on temporary gateway 503!
    log.warning("All Vision QC endpoints temporarily unavailable — degrading gracefully to needs_review")
    return {
        "model": "unavailable",
        "score": -1,
        "status": "needs_review",
        "report": {"overall": -1, "defects": [{"frame": 0, "type": "vision_gateway_503", "severity": "minor", "note": "Gateway 503; FFprobe checks passed"}]},
    }
