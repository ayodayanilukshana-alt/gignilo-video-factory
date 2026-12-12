import json
from pathlib import Path
import subprocess


def check_font_coverage(texts: list[str], font_paths: list[Path]) -> list[str]:
    """Deterministic fontTools glyph gate: rejects broken glyphs, U+25CC dotted circle, U+FFFD."""
    from fontTools.ttLib import TTFont

    cmaps: set[int] = set()
    for fp in font_paths:
        if fp.exists():
            tt = TTFont(str(fp))
            for table in tt["cmap"].tables:
                if table.isUnicode():
                    cmaps.update(table.cmap.keys())
            tt.close()

    issues: list[str] = []
    for txt in texts:
        if "\u25cc" in txt or "\ufffd" in txt:
            issues.append(f"Forbidden broken placeholder char in: {txt[:60]}")
        if cmaps:
            for ch in txt:
                cp = ord(ch)
                # Ignore whitespace, zero-width joiners (needed for Sinhala conjuncts!), and ASCII control
                if cp <= 0x20 or cp in (0x200C, 0x200D, 0xFE0F):
                    continue
                if cp not in cmaps:
                    issues.append(f"Missing glyph U+{cp:04X} ('{ch}') in '{txt[:40]}'")
                    break
    return issues


def check_rendered_mp4(mp4_path: Path, min_dur: float = 5.0, max_dur: float = 85.0) -> dict:
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4_path)],
        text=True,
    )
    info = json.loads(raw)
    v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float((info.get("format") or {}).get("duration") or 0)

    defects = []
    if not v_stream:
        defects.append("missing_video_stream")
    else:
        if int(v_stream.get("width", 0)) != 1080 or int(v_stream.get("height", 0)) != 1920:
            defects.append(f"wrong_resolution_{v_stream.get('width')}x{v_stream.get('height')}")
        if v_stream.get("codec_name") != "h264":
            defects.append(f"wrong_codec_{v_stream.get('codec_name')}")
    if not a_stream:
        defects.append("missing_audio_stream")
    if dur < min_dur or dur > max_dur:
        defects.append(f"duration_out_of_range_{dur:.1f}s")

    return {
        "ok": len(defects) == 0,
        "duration_s": round(dur, 2),
        "width": int(v_stream["width"]) if v_stream else 0,
        "height": int(v_stream["height"]) if v_stream else 0,
        "size_bytes": mp4_path.stat().st_size,
        "defects": defects,
    }
