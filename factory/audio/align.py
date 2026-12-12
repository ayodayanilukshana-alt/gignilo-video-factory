import json
from pathlib import Path
import subprocess


def get_audio_duration(audio_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
        ],
        text=True,
    ).strip()
    return float(out)


def align_dual_track_tokens(
    display_tokens: list[dict],
    audio_path: Path,
    tts_boundaries: list[dict] | None = None,
) -> dict:
    """
    Aligns known ground-truth display tokens (NEVER raw ASR text!) to audio.
    Rung 1: Direct edge-tts word boundaries (when token count matches closely).
    Rung 4: Deterministic syllable/character-weight proportional anchor alignment (guaranteed zero missing words).
    """
    dur = get_audio_duration(audio_path)
    n_tok = len(display_tokens)
    if n_tok == 0:
        return {"rung": 4, "duration_s": dur, "words": []}

    # Rung 1: TTS-provided word boundaries
    bounds = tts_boundaries or []
    if len(bounds) >= max(3, int(n_tok * 0.7)):
        aligned = []
        for i, tok in enumerate(display_tokens):
            b_idx = min(len(bounds) - 1, int(round(i * (len(bounds) - 1) / max(1, n_tok - 1))))
            b = bounds[b_idx]
            aligned.append({
                "disp": tok["disp"],
                "beat_id": tok.get("beat_id", ""),
                "start": b["start"],
                "end": max(b["start"] + 0.08, b["end"]),
            })
        return {"rung": 1, "duration_s": dur, "words": aligned}

    # Rung 4: Character-weight distribution with natural intro/outro padding
    pad_start = 0.18
    usable = max(1.0, dur - 0.45)
    weights = [max(2, len(t["disp"])) + (3 if t["disp"].endswith((".", "!", "?", ",")) else 0) for t in display_tokens]
    total_w = sum(weights)
    cursor = pad_start
    aligned = []
    for tok, w in zip(display_tokens, weights):
        seg = usable * (w / total_w)
        aligned.append({
            "disp": tok["disp"],
            "beat_id": tok.get("beat_id", ""),
            "start": round(cursor, 3),
            "end": round(cursor + seg, 3),
        })
        cursor += seg
    return {"rung": 4, "duration_s": dur, "words": aligned}
