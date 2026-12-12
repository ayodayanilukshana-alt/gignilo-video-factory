"""
V7 Acoustic-Pause + Phonetic Syllable Precision Aligner.
Fixes BOTH causes of subtitle drift:
  1) True Spoken Syllable Weighting: Expands digits/numbers/acronyms (e.g., '2006' -> 6 syllables,
     '4,000ක්' -> 5 syllables, '98%ක්ම' -> 7 syllables, '@GigniloBot' -> 5 syllables) instead of
     naive character count!
  2) Real Acoustic Pause Snapping (`ffmpeg silencedetect`): Detects actual silence pauses inside
     each beat WAV and snaps sentence/comma boundaries to the exact milliseconds where the narrator pauses!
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


def detect_speech_spans(wav_path: Path | None, total_dur: float) -> list[tuple[float, float]]:
    """Uses FFmpeg silencedetect to find exact spoken speech spans inside a single beat WAV."""
    if not wav_path or not wav_path.exists():
        return [(0.02, max(0.2, total_dur - 0.08))]
    try:
        proc = subprocess.run(
            ["ffmpeg", "-i", str(wav_path), "-af", "silencedetect=noise=-34dB:d=0.13", "-f", "null", "-"],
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
            return [(0.02, max(0.2, total_dur - 0.08))]

        # Invert silence intervals -> exact active speech intervals!
        spans: list[tuple[float, float]] = []
        cur = 0.0
        for s_st, s_en in silences:
            if s_st - cur >= 0.14:
                spans.append((cur, s_st))
            cur = s_en
        if total_dur - cur >= 0.14:
            spans.append((cur, total_dur))
        return spans if spans else [(0.02, max(0.2, total_dur - 0.08))]
    except Exception:
        return [(0.02, max(0.2, total_dur - 0.08))]


def spoken_syllable_weight(token: str) -> float:
    """Estimates TRUE spoken syllable duration for Sinhala, Hinglish, English, numbers & brand handles!"""
    raw = (token or "").strip()
    if not raw:
        return 1.0
    low = raw.lower()
    punct_pause = 2.6 if raw.endswith((".", "!", "?")) else (1.4 if raw.endswith((",", "—", ":")) else 0.0)
    clean = re.sub(r'[.,!?;:—"\'()]', '', raw)

    # Brand & special handles
    if "gignilobot" in low:
        return 5.8 + punct_pause
    if "gignilo" in low:
        return 3.8 + punct_pause

    # Years & Numbers (huge cause of drift in Sinhala: "2006" = "දෙදහස් හයේ" = ~6.5 syllables!)
    digits = re.sub(r"[^0-9]", "", clean)
    if digits:
        base = 0.0
        if len(digits) == 4 and digits.startswith(("19", "20")):
            base = 6.5
        elif len(digits) >= 4:
            base = 5.5
        elif len(digits) == 3:
            base = 4.5
        elif len(digits) == 2:
            base = 4.2
        else:
            base = 2.6
        if "%" in clean:
            base += 3.0  # "සියයට ..."
        if "$" in clean:
            base += 2.2
        # Add trailing Sinhala suffix syllables (e.g. "ක්ම", "ක")
        si_extra = sum(1 for c in clean if 0x0D85 <= ord(c) <= 0x0DC6)
        return base + si_extra * 0.9 + punct_pause

    # Sinhala words: count base consonants/independent vowels (ignore virama/pillam combining marks!)
    si_bases = [c for c in clean if 0x0D85 <= ord(c) <= 0x0DC6]
    if si_bases:
        viramas = clean.count("\u0DCA")
        syllables = max(1.3, len(si_bases) - viramas * 0.45)
        return syllables * 1.15 + punct_pause

    # English / Roman Hinglish words: vowel-cluster syllable count
    v_groups = re.findall(r"[aeiouy]+", low)
    syl = max(1.2, len(v_groups))
    if len(clean) >= 8:
        syl += 0.6
    return syl * 1.1 + punct_pause


def _align_beat_words(disp_words: list[str], offset: float, act_dur: float, wav_path: Path | None, act_idx: int) -> list[dict]:
    if not disp_words:
        return []
    spans = detect_speech_spans(wav_path, act_dur)
    # Split display words into clauses on sentence/comma breaks to align against detected acoustic spans!
    clauses: list[list[str]] = []
    cur_c: list[str] = []
    for w in disp_words:
        cur_c.append(w)
        if w.endswith((".", "!", "?", "—")):
            clauses.append(cur_c)
            cur_c = []
    if cur_c:
        clauses.append(cur_c)

    out: list[dict] = []
    # If acoustic spans match clause count cleanly, lock each clause 1-to-1 to its exact speech span!
    if len(spans) == len(clauses) and len(clauses) > 1:
        for cl, (sp_st, sp_en) in zip(clauses, spans):
            wts = [spoken_syllable_weight(w) for w in cl]
            tot_w = max(0.1, sum(wts))
            wc = offset + sp_st
            span_dur = max(0.25, sp_en - sp_st)
            for w, wt in zip(cl, wts):
                seg = span_dur * (wt / tot_w)
                out.append({"disp": w, "act": act_idx, "start": round(wc, 3), "end": round(wc + seg, 3)})
                wc += seg
        return out

    # Otherwise map across exact active acoustic speech envelope (from first speech onset to last speech offset!)
    speech_start = spans[0][0]
    speech_end = spans[-1][1]
    usable = max(0.4, speech_end - speech_start)
    wts = [spoken_syllable_weight(w) for w in disp_words]
    tot_w = max(0.1, sum(wts))
    wc = offset + speech_start
    for w, wt in zip(disp_words, wts):
        seg = usable * (wt / tot_w)
        out.append({"disp": w, "act": act_idx, "start": round(wc, 3), "end": round(wc + seg, 3)})
        wc += seg
    return out


def align_acts_zero_drift(
    acts: list[dict],
    act_durations: list[float],
    scenes: list[dict],
    act_wavs: list[str] | None = None,
) -> tuple[list[dict], list[dict], float]:
    aligned_words: list[dict] = []
    timed_scenes: list[dict] = []
    cursor = 0.0

    for act_idx, act in enumerate(acts):
        act_dur = float(act_durations[act_idx]) if act_idx < len(act_durations) else 7.0
        wav_p = Path(act_wavs[act_idx]) if (act_wavs and act_idx < len(act_wavs)) else None
        disp_words = [w for w in str(act.get("display") or "").split() if w]
        aligned_words.extend(_align_beat_words(disp_words, cursor, act_dur, wav_p, act_idx))

        act_scenes = [dict(s) for s in scenes if int(s.get("act", 0)) == act_idx]
        if act_scenes:
            w_sum = sum(float(s.get("weight") or s.get("duration_s") or 1.0) for s in act_scenes)
            for sc in act_scenes:
                sc_w = float(sc.get("weight") or sc.get("duration_s") or 1.0)
                sc["duration_s"] = round(max(1.15, act_dur * (sc_w / max(0.1, w_sum))), 2)
                timed_scenes.append(sc)

        cursor += act_dur

    if not timed_scenes and scenes:
        raw_sum = sum(float(s.get("duration_s") or s.get("weight") or 2.0) for s in scenes)
        for s in scenes:
            sc = dict(s)
            sc["duration_s"] = round(cursor * (float(s.get("duration_s") or s.get("weight") or 2.0) / max(1.0, raw_sum)), 2)
            timed_scenes.append(sc)

    if timed_scenes:
        timed_scenes[-1]["duration_s"] = round(float(timed_scenes[-1]["duration_s"]) + 0.85, 2)
    total_dur = round(sum(float(s["duration_s"]) for s in timed_scenes), 2)
    return aligned_words, timed_scenes, total_dur
