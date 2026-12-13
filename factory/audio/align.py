"""
V12 Continuous-WAV Acoustic-Pause Aligner.
Works with BOTH:
  - Single continuous Gemini TTS WAV (detects all real silence pauses via FFmpeg `silencedetect`
    and snaps every beat boundary & intra-beat cut to exact speech pauses using spoken syllable weights!)
  - Legacy multi-WAV act_durations mode (100% backwards-compatible!).
"""
from pathlib import Path
import re
import subprocess


def get_audio_duration(audio_path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        text=True,
    ).strip()
    return float(out)


def detect_pauses_and_spans(wav_path: Path | None, total_dur: float) -> tuple[list[float], list[tuple[float, float]]]:
    """Returns (pause_midpoints, active_speech_spans) across a WAV file."""
    if not wav_path or not wav_path.exists():
        return [], [(0.02, max(0.3, total_dur - 0.45))]
    try:
        proc = subprocess.run(
            ["ffmpeg", "-i", str(wav_path), "-af", "silencedetect=noise=-34dB:d=0.14", "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", proc.stderr)]
        ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", proc.stderr)]
        silences = []
        for idx, st in enumerate(starts):
            en = ends[idx] if idx < len(ends) else total_dur
            if en > st + 0.08:
                silences.append((st, min(total_dur, en)))
        if not silences:
            return [], [(0.02, max(0.3, total_dur - 0.45))]

        pauses: list[float] = []
        spans: list[tuple[float, float]] = []
        cur = 0.0
        for s_st, s_en in silences:
            if s_st - cur >= 0.14:
                spans.append((cur, s_st))
            if 0.4 < s_st and s_en < total_dur - 0.35:
                pauses.append(round(0.5 * (s_st + s_en), 3))
            cur = s_en
        if total_dur - cur >= 0.14:
            spans.append((cur, total_dur))
        return pauses, (spans if spans else [(0.02, max(0.3, total_dur - 0.45))])
    except Exception:
        return [], [(0.02, max(0.3, total_dur - 0.45))]


def spoken_syllable_weight(token: str) -> float:
    raw = (token or "").strip()
    if not raw:
        return 1.0
    low = raw.lower()
    punct_pause = 2.6 if raw.endswith((".", "!", "?")) else (1.4 if raw.endswith((",", "—", ":")) else 0.0)
    clean = re.sub(r'[.,!?;:—"\x27()]', '', raw)

    if "gignilobot" in low:
        return 5.8 + punct_pause
    if "gignilo" in low:
        return 3.8 + punct_pause

    digits = re.sub(r"[^0-9]", "", clean)
    if digits:
        base = 6.5 if (len(digits) == 4 and digits.startswith(("19", "20"))) else (5.5 if len(digits) >= 4 else (4.5 if len(digits) == 3 else (4.2 if len(digits) == 2 else 2.6)))
        if "%" in clean:
            base += 3.0
        if "$" in clean:
            base += 2.2
        si_extra = sum(1 for c in clean if 0x0D85 <= ord(c) <= 0x0DC6)
        return base + si_extra * 0.9 + punct_pause

    si_bases = [c for c in clean if 0x0D85 <= ord(c) <= 0x0DC6]
    if si_bases:
        viramas = clean.count("\u0DCA")
        return max(1.3, len(si_bases) - viramas * 0.45) * 1.15 + punct_pause

    dev_bases = [c for c in clean if 0x0905 <= ord(c) <= 0x0939]
    if dev_bases:
        return max(1.3, len(dev_bases)) * 1.1 + punct_pause

    v_groups = re.findall(r"[aeiouy]+", low)
    syl = max(1.2, len(v_groups)) + (0.6 if len(clean) >= 8 else 0.0)
    return syl * 1.1 + punct_pause


def _compute_continuous_beat_boundaries(
    acts: list[dict],
    total_dur: float,
    wav_path: Path | None,
) -> tuple[list[float], list[float]]:
    """
    Finds exact monotonic beat boundary timestamps [0.0, b1, b2, ..., speech_end]
    by snapping syllable-weighted expectations to real acoustic pauses!
    """
    pauses, spans = detect_pauses_and_spans(wav_path, total_dur)
    speech_start = spans[0][0] if spans else 0.02
    speech_end = spans[-1][1] if spans else max(1.0, total_dur - 0.45)
    usable = max(1.0, speech_end - speech_start)

    beat_wts = []
    for a in acts:
        ws = [w for w in str(a.get("display") or "").split() if w]
        beat_wts.append(max(4.0, sum(spoken_syllable_weight(w) for w in ws) + 2.5))
    tot_wt = sum(beat_wts)

    boundaries = [0.0]
    cum = 0.0
    prev_t = speech_start
    for i in range(len(acts) - 1):
        cum += beat_wts[i]
        expected = speech_start + usable * (cum / tot_wt)
        # Search for real acoustic pause within +/- 1.4s of expected beat end!
        cands = [p for p in pauses if prev_t + 1.4 <= p <= speech_end - 1.4 and abs(p - expected) <= 1.45]
        snapped = min(cands, key=lambda p: abs(p - expected)) if cands else expected
        snapped = round(max(prev_t + 1.2, min(speech_end - 1.2, snapped)), 3)
        boundaries.append(snapped)
        prev_t = snapped
    boundaries.append(round(speech_end, 3))
    return boundaries, pauses


def align_acts_zero_drift(
    acts: list[dict],
    act_durations: list[float],
    scenes: list[dict],
    act_wavs: list[str] | None = None,
    single_wav: str | None = None,
    total_audio_dur: float | None = None,
) -> tuple[list[dict], list[dict], float]:
    """
    Aligns display words & rapid scenes strictly inside each beat's real acoustic window!
    Supports single continuous WAV (V12) AND legacy per-beat WAVs.
    """
    aligned_words: list[dict] = []
    timed_scenes: list[dict] = []

    if single_wav or not act_durations:
        wav_p = Path(single_wav) if single_wav else None
        tot_d = float(total_audio_dur or (get_audio_duration(wav_p) if (wav_p and wav_p.exists()) else 58.0))
        beat_bounds, all_pauses = _compute_continuous_beat_boundaries(acts, tot_d, wav_p)
    else:
        beat_bounds = [0.0]
        for d in act_durations:
            beat_bounds.append(round(beat_bounds[-1] + float(d), 3))
        all_pauses = []

    for act_idx, act in enumerate(acts):
        b_st = beat_bounds[act_idx]
        b_en = beat_bounds[act_idx + 1] if act_idx + 1 < len(beat_bounds) else b_st + 6.5
        b_dur = max(0.8, b_en - b_st)

        # 1) Align display words inside [b_st, b_en] using spoken syllable weights
        disp_words = [w for w in str(act.get("display") or "").split() if w]
        if disp_words:
            pad_in = 0.04 if act_idx == 0 else 0.06
            pad_out = 0.06
            usable = max(0.4, b_dur - pad_in - pad_out)
            wts = [spoken_syllable_weight(w) for w in disp_words]
            tot_w = max(0.1, sum(wts))
            wc = b_st + pad_in
            for w, wt in zip(disp_words, wts):
                seg = usable * (wt / tot_w)
                aligned_words.append({"disp": w, "act": act_idx, "start": round(wc, 3), "end": round(wc + seg, 3)})
                wc += seg

        # 2) Distribute this beat's rapid scenes strictly across [b_st, b_en], snapping to local pauses where helpful!
        act_scenes = [dict(s) for s in scenes if int(s.get("act", 0)) == act_idx]
        if act_scenes:
            w_sum = sum(float(s.get("weight") or 1.0) for s in act_scenes)
            split_pts = [b_st]
            local_pauses = [p for p in all_pauses if b_st + 0.9 <= p <= b_en - 0.9]
            acc_w = 0.0
            for sc in act_scenes[:-1]:
                acc_w += float(sc.get("weight") or 1.0)
                exp_t = b_st + b_dur * (acc_w / max(0.1, w_sum))
                cands = [p for p in local_pauses if p > split_pts[-1] + 0.85 and abs(p - exp_t) <= 0.55]
                pt = min(cands, key=lambda p: abs(p - exp_t)) if cands else exp_t
                split_pts.append(round(pt, 3))
            split_pts.append(round(b_en, 3))

            for i_s, sc in enumerate(act_scenes):
                s_st = split_pts[i_s]
                s_en = split_pts[i_s + 1]
                sc["start_s"] = s_st
                sc["end_s"] = s_en
                sc["duration_s"] = round(max(0.75, s_en - s_st), 3)
                timed_scenes.append(sc)

    if timed_scenes:
        final_end = max(timed_scenes[-1]["end_s"] + 0.65, float(total_audio_dur or 0.0) + 0.25)
        timed_scenes[-1]["end_s"] = round(final_end, 3)
        timed_scenes[-1]["duration_s"] = round(timed_scenes[-1]["end_s"] - timed_scenes[-1]["start_s"], 3)

    total_dur = round(timed_scenes[-1]["end_s"], 3) if timed_scenes else round(beat_bounds[-1] + 0.65, 3)
    return aligned_words, timed_scenes, total_dur


def compute_beat_bounds(
    acts: list[dict],
    total_dur: float | None = None,
    wav_path: Path | str | None = None,
    *,
    act_durations: list[float] | None = None,
    single_wav: Path | str | None = None,
    total_audio_dur: float | None = None,
) -> list[float]:
    """
    Backwards-compatible public helper returning exact monotonic beat boundaries [0.0, b1, ..., end].
    Supports BOTH single continuous WAV and legacy per-beat `act_durations`.
    """
    if act_durations:
        bounds = [0.0]
        for d in act_durations:
            bounds.append(round(bounds[-1] + float(d), 3))
        if total_audio_dur or total_dur:
            bounds[-1] = round(max(bounds[-1], float(total_audio_dur or total_dur)), 3)
        return bounds

    wp = Path(single_wav or wav_path) if (single_wav or wav_path) else None
    tot = float(total_audio_dur or total_dur or (get_audio_duration(wp) if (wp and wp.exists()) else 54.0))
    bounds, _ = _compute_continuous_beat_boundaries(acts, tot, wp)
    return bounds


def verify_sync_integrity(
    act_durations: list[float],
    master_dur: float,
    words: list[dict],
    scenes: list[dict],
) -> dict:
    """Automatic sync integrity check (backwards-compatible export)."""
    issues: list[str] = []
    if act_durations:
        diff_ms = abs(sum(act_durations) - master_dur) * 1000.0
        if diff_ms > 60.0:
            issues.append(f"beat_sum_drift:{diff_ms:.1f}ms")
    zero_words = sum(1 for w in words if float(w["end"]) <= float(w["start"]))
    if zero_words:
        issues.append(f"zero_dur_words:{zero_words}")
    for i in range(1, len(scenes)):
        if float(scenes[i].get("start_s", 0)) < float(scenes[i - 1].get("start_s", 0)):
            issues.append(f"non_monotonic_scene:{i}")
    return {"ok": len(issues) == 0, "issues": issues, "word_count": len(words), "scene_count": len(scenes)}
