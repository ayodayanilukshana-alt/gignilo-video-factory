import base64
import logging
import os
from pathlib import Path
import subprocess
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter, extract_json_object

log = logging.getLogger("vf.qc.vision")

QC_SYSTEM = (
    "You are a strict broadcast motion-graphics & semantic QC inspector for 1080x1920 vertical videos. "
    "Inspect the 4x2 contact sheet of 8 frames AND compare what the frames visually communicate against the narration. "
    "Flag: (1) text clipped/overlapping/tiny (<48px), (2) broken Sinhala glyphs/boxes, (3) semantic contradiction "
    "(e.g., green checkmark or celebration over a crime/loss/country), (4) cheesy AI-slop clichés. "
    "Return ONLY valid JSON: "
    '{"overall": 0-100, "checks": {"text_clipped": bool, "text_overlap": bool, "sinhala_glyph_broken": bool, '
    '"semantic_contradiction": bool, "safe_zone_violation": bool}, '
    '"frame_meanings": ["frame 1 meaning", "..."], '
    '"defects": [{"frame": int, "type": str, "severity": "minor|critical", "note": str}]}'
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
            draw.rectangle([8, 8, 56, 38], fill=(10, 12, 16))
            draw.text((16, 15), f"#{i+1}", fill=(255, 214, 10))
            frames.append(im)

    if not frames:
        raise RuntimeError("No QC frames extracted")
    tw, th = frames[0].size
    sheet = Image.new("RGB", (tw * 4, th * 2), (10, 12, 16))
    for idx, im in enumerate(frames[:8]):
        r, c = divmod(idx, 4)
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
            "contents": [{"parts": [{"text": f"{QC_SYSTEM}\n\n{prompt}"}, {"inlineData": {"mimeType": "image/jpeg", "data": b64}}]}],
            "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
        }
        try:
            with httpx.Client(timeout=45) as client:
                r = client.post(url, json=payload)
            if r.status_code != 200:
                continue
            txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            report = extract_json_object(txt)
            return {"model": f"direct:{model}", "score": int(report.get("overall") or 0), "report": report}
        except Exception:
            continue
    return None


def run_vision_qc(router: RelayRouter, mp4_path: Path, lang: str, work_dir: Path, narration: str = "") -> dict:
    sheet_path = extract_qc_contact_sheet(mp4_path, work_dir / "qc_frames", count=8)
    b64 = base64.b64encode(sheet_path.read_bytes()).decode("ascii")
    prompt = (
        f"Inspect this 4x2 contact sheet of a 9:16 {lang.upper()} video.\n"
        f"NARRATION SUMMARY: {(narration or 'Documentary short')[:700]}\n"
        "Check for clipped/overlapping/tiny text, broken Sinhala glyphs, safe-zone issues, AND whether any graphic communicates the OPPOSITE of the narration. Return ONLY JSON."
    )

    if router.api_key:
        try:
            res = router.complete_messages(
                "visual_qc",
                [{"role": "system", "content": QC_SYSTEM}, {"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}]}],
                expect_json=True,
                temperature=0.0,
                use_cache=False,
            )
            report = res.get("json") or {"overall": 0, "defects": []}
            return {"model": res["model"], "score": int(report.get("overall") or 0), "report": report, "status": "ok"}
        except Exception as e:
            log.warning("RelayModels Vision QC failed (%s) -> trying direct Gemini Vision", str(e)[:140])

    direct = _try_direct_gemini_vision(sheet_path, prompt)
    if direct:
        direct["status"] = "ok"
        return direct

    return {"model": "unavailable", "score": -1, "status": "needs_review", "report": {"overall": -1, "defects": []}}
