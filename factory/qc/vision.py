import base64
import json
import logging
from pathlib import Path
import subprocess
from factory.llm import RelayRouter

log = logging.getLogger("vf.qc.vision")

QC_SYSTEM = (
    "You are a strict broadcast motion-graphics QC inspector for 1080x1920 vertical videos. "
    "Inspect the provided frames and return ONLY valid JSON with exact keys: "
    '{"overall": 0-100, "checks": {"text_clipped": bool, "text_overlap": bool, '
    '"sinhala_glyph_broken": bool, "low_contrast": bool, "missing_logo": bool, '
    '"empty_frame": bool, "safe_zone_violation": bool}, "defects": [{"frame": int, '
    '"type": str, "severity": "minor|critical", "note": str}]}. '
    "Be strict: flag clipped text, overlapping boxes, unreadable contrast, or broken glyphs/boxes."
)


def extract_qc_frames(mp4_path: Path, out_dir: Path, count: int = 8) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp4_path)],
        text=True,
    ).strip()
    dur = max(1.0, float(dur_str))
    paths: list[Path] = []
    for i in range(count):
        ts = min(dur - 0.15, max(0.15, (i + 0.5) * (dur / count)))
        fp = out_dir / f"qc_{i+1:02d}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(mp4_path), "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "4", str(fp)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if fp.exists():
            paths.append(fp)
    return paths


def run_vision_qc(router: RelayRouter, mp4_path: Path, lang: str, work_dir: Path) -> dict:
    frames = extract_qc_frames(mp4_path, work_dir / "qc_frames", count=8)
    content: list[dict] = [
        {
            "type": "text",
            "text": (
                f"Inspect these {len(frames)} frames sampled evenly across a 9:16 {lang.upper()} video. "
                "Check for clipped/overlapping text, broken Sinhala vowel signs or boxes, low contrast, "
                "empty frames, or safe-zone issues. Return ONLY JSON."
            ),
        }
    ]
    for fp in frames:
        b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
        content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}})

    res = router.complete_messages(
        "visual_qc",
        [{"role": "system", "content": QC_SYSTEM}, {"role": "user", "content": content}],
        expect_json=True,
        temperature=0.0,
        use_cache=False,
    )
    report = res.get("json") or {"overall": 0, "defects": [{"frame": 0, "type": "invalid_qc_json", "severity": "critical", "note": res["text"][:120]}]}
    return {"model": res["model"], "score": int(report.get("overall") or 0), "report": report}
