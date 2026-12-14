"""
V18 Hybrid Gemini-Audio-Listener + FFmpeg-Silence-Snap Precision Aligner.
Eliminates Sinhala, Hindi, and English caption & shot drift permanently:
  1) Encodes the final continuous voice WAV to a compact 16kHz mono MP3 (~200KB) and asks
     Gemini Multimodal (`gemini-2.5-flash` / `gemini-3.8-flash` — standard quota, NOT TTS quota!)
     to listen to the actual narration and timestamp every sentence/beat `[start_s, end_s]`.
  2) Snaps those real heard timestamps onto the nearest FFmpeg `silencedetect` silence valleys
     within +/-0.35s so every shot cut & caption phrase locks cleanly onto the narrator's voice!
  3) Uses balanced Sinhala/Hindi/English syllable weights on `spoken` text inside each short
     2.5-4.5s sentence (and as a resilient fallback if audio API is offline).
"""
import base64
import json
import logging
import os
from pathlib import Path
import re
import subprocess
import httpx

log = logging.getLogger("vf.audio.align")


def get_audio_duration(audio_path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        text=True,
    ).strip()
    return float(out)


def detect_pauses_and_spans(wav_path: Path | None, total_dur: float) -> tuple[list[float], list[tuple[float, float]]]:
    """Returns (pause_midpoints, active_speech_spans) across a WAV file using FFmpeg silencedetect."""
    if not wav_path or not wav_path.exists():
        return [], [(0.02, max(0.3, total_dur - 0.45))]
    try:
        proc = subprocess.run(
            ["ffmpeg", "-i", str(wav_path), "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", proc.stderr)]
        ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", proc.stderr)]
        silences = []
        for idx, st in enumerate(starts):
            en = ends[idx] if idx < len(ends) else total_dur
            if en > st + 0.06:
                silences.append((st, min(total_dur, en)))
        if not silences:
            return [], [(0.02, max(0.3, total_dur - 0.45))]

        pauses: list[float] = []
        spans: list[tuple[float, float]] = []
        cur = 0.0
        for s_st, s_en in silences:
            if s_st - cur >= 0.12:
                spans.append((cur, s_st))
            if 0.35 < s_st and s_en < total_dur - 0.30:
                pauses.append(round(0.5 * (s_st + s_en), 3))
            cur = s_en
        if total_dur - cur >= 0.12:
            spans.append((cur, total_dur))
        return pauses, (spans if spans else [(0.02, max(0.3, total_dur - 0.45))])
    except Exception:
        return [], [(0.02, max(0.3, total_dur - 0.45))]


def spoken_syllable_weight(token: str) -> float:
    """Balanced cross-language syllable duration weight (Sinhala, Devanagari, English, numbers, handles)."""
    raw = (token or "").strip()
    if not raw:
        return 1.0
    low = raw.lower()
    punct_pause = 1.9 if raw.endswith((".", "!", "?", "।")) else (0.9 if raw.endswith((",", "—", ":")) else 0.0)
    clean = re.sub(r'[.,!?;:—।"\'()]', "", raw)

    if "gignilobot" in low:
        return 5.4 + punct_pause
    if "gignilo" in low:
        return 3.6 + punct_pause

    digits = re.sub(r"[^0-9]", "", clean)
    if digits:
        base = 5.6 if (len(digits) == 4 and digits.startswith(("19", "20"))) else (4.8 if len(digits) >= 4 else (4.0 if len(digits) == 3 else (3.5 if len(digits) == 2 else 2.2)))
        if "%" in clean:
            base += 2.4
        if "$" in clean:
            base += 2.0
        si_extra = sum(1 for c in clean if 0x0D85 <= ord(c) <= 0x0DC6)
        return base + si_extra * 0.75 + punct_pause

    si_bases = [c for c in clean if 0x0D85 <= ord(c) <= 0x0DC6]
    if si_bases:
        viramas = clean.count("\u0DCA")
        return max(1.2, len(si_bases) - viramas * 0.50) * 1.0 + punct_pause

    dev_bases = [c for c in clean if 0x0905 <= ord(c) <= 0x0939]
    if dev_bases:
        return max(1.2, len(dev_bases)) * 1.0 + punct_pause

    v_groups = re.findall(r"[aeiouy]+", low)
    syl = max(1.2, len(v_groups)) + (0.7 if len(clean) >= 7 else 0.0)
    return syl * 1.15 + punct_pause


def _split_display_clauses(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?।])\s+", (text or "").strip()) if p.strip()]
    return parts if parts else ([text.strip()] if (text or "").strip() else [])


def _collect_gemini_keys() -> list[str]:
    raw_pool = os.getenv("GEMINI_API_KEYS", "") + "," + os.getenv("GEMINI_API_KEY", "")
    keys: list[str] = []
    for k in re.split(r"[,;\s]+", raw_pool):
        k = k.strip()
        if k and k not in keys:
            keys.append(k)
    return keys


def _listen_sentence_timestamps_gemini(
    wav_path: Path,
    sentences: list[dict],
    total_dur: float,
) -> list[tuple[float, float]] | None:
    """
    Uses Gemini Multimodal Audio Understanding to measure TRUE spoken [start_s, end_s]
    for EVERY sentence in the audio (works natively for Sinhala, Hindi, and English!).
    """
    keys = _collect_gemini_keys()
    if not keys or not wav_path.exists() or not sentences:
        return None

    mp3_tmp = wav_path.with_suffix(".align_16k.mp3")
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(wav_path), "-ar", "16000", "-ac", "1", "-b:a", "32k", str(mp3_tmp)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        b64_audio = base64.b64encode(mp3_tmp.read_bytes()).decode("ascii")
    except Exception as e:
        log.warning("Could not encode 16k MP3 for audio alignment: %s", e)
        return None
    finally:
        mp3_tmp.unlink(missing_ok=True)

    sent_lines = "\n".join(f'{i}: "{s["spoken_hint"]}"' for i, s in enumerate(sentences))
    prompt = (
        f"You are a precision audio-subtitle forced aligner. Total audio duration is {total_dur:.2f} seconds.\n"
        "Listen carefully to the attached audio narration and determine the EXACT timestamp in seconds "
        "(to 2 decimal places) when the narrator starts and finishes speaking EACH numbered sentence below.\n\n"
        f"SENTENCES (0 to {len(sentences)-1}):\n{sent_lines}\n\n"
        "RULES:\n"
        "- Return EXACTLY one entry per sentence index 0..N-1 in strictly ascending order.\n"
        "- `start_s` must be the exact second the first syllable of that sentence begins.\n"
        "- `end_s` must be the exact second the last syllable of that sentence ends.\n"
        f"- All values must be between 0.00 and {total_dur:.2f}.\n"
        'Return ONLY valid JSON: {"timings": [{"idx": 0, "start_s": 0.05, "end_s": 3.40}, ...]}'
    )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inlineData": {"mimeType": "audio/mpeg", "data": b64_audio}},
                ],
            }
        ],
        "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
    }

    for api_key in keys[:3]:
        for model in ("gemini-3.8-flash", "gemini-3.5-flash"):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            try:
                with httpx.Client(timeout=75) as client:
                    r = client.post(url, json=payload)
                if r.status_code != 200:
                    continue
                parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                txt = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
                data = json.loads(txt)
                timings = data.get("timings") or []
                if len(timings) != len(sentences):
                    log.debug("Gemini align (%s) length mismatch %d != %d", model, len(timings), len(sentences))
                    continue
                parsed: list[tuple[float, float]] = []
                prev_end = -0.1
                valid = True
                for item in timings:
                    st = float(item.get("start_s", -1))
                    en = float(item.get("end_s", -1))
                    if st < 0 or en <= st + 0.15 or en > total_dur + 0.6 or st < prev_end - 0.35:
                        valid = False
                        break
                    st = max(prev_end, st) if prev_end >= 0 else st
                    parsed.append((round(st, 3), round(min(total_dur, en), 3)))
                    prev_end = parsed[-1][1]
                if valid and parsed and parsed[-1][1] >= total_dur * 0.65:
                    log.info("TRUE AUDIO ALIGNMENT SUCCESS (%s): %d sentences locked across 0.00s..%.2fs!", model, len(parsed), parsed[-1][1])
                    return parsed
            except Exception as e:
                log.debug("Gemini audio align (%s) skipped: %s", model, str(e)[:100])
                continue
    return None


def _snap_to_silence_valleys(
    raw_spans: list[tuple[float, float]],
    pauses: list[float],
) -> list[tuple[float, float]]:
    """Refines heard sentence boundaries by snapping adjacent transitions to exact FFmpeg silence valleys (+/-0.35s)."""
    if not raw_spans or not pauses:
        return raw_spans
    out = [list(sp) for sp in raw_spans]
    for i in range(len(out) - 1):
        mid = 0.5 * (out[i][1] + out[i + 1][0])
        cands = [p for p in pauses if abs(p - mid) <= 0.35 and p > out[i][0] + 0.25 and p < out[i + 1][1] - 0.25]
        if cands:
            best = min(cands, key=lambda p: abs(p - mid))
            out[i][1] = round(best - 0.03, 3)
            out[i + 1][0] = round(best + 0.03, 3)
    return [(a, b) for a, b in out]


def _compute_continuous_beat_boundaries(
    acts: list[dict],
    total_dur: float,
    wav_path: Path | None,
) -> tuple[list[float], list[float]]:
    """Improved fallback using `spoken` text weights + silence-pause snapping."""
    pauses, spans = detect_pauses_and_spans(wav_path, total_dur)
    speech_start = spans[0][0] if spans else 0.02
    speech_end = spans[-1][1] if spans else max(1.0, total_dur - 0.45)
    usable = max(1.0, speech_end - speech_start)

    beat_wts = []
    for a in acts:
        src_txt = str(a.get("spoken") or a.get("display") or "")
        ws = [w for w in src_txt.split() if w]
        beat_wts.append(max(4.0, sum(spoken_syllable_weight(w) for w in ws) + 2.2))
    tot_wt = sum(beat_wts)

    boundaries = [0.0]
    cum = 0.0
    prev_t = speech_start
    for i in range(len(acts) - 1):
        cum += beat_wts[i]
        expected = speech_start + usable * (cum / tot_wt)
        cands = [p for p in pauses if prev_t + 1.2 <= p <= speech_end - 1.2 and abs(p - expected) <= 2.2]
        snapped = min(cands, key=lambda p: abs(p - expected)) if cands else expected
        snapped = round(max(prev_t + 1.0, min(speech_end - 1.0, snapped)), 3)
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
    Aligns display words & rapid scenes strictly onto TRUE heard sentence/beat timings!
    """
    aligned_words: list[dict] = []
    timed_scenes: list[dict] = []
    wav_p = Path(single_wav) if single_wav else None
    tot_d = float(total_audio_dur or (get_audio_duration(wav_p) if (wav_p and wav_p.exists()) else 54.0))

    sent_records: list[dict] = []
    for act_idx, act in enumerate(acts):
        disp_clauses = _split_display_clauses(str(act.get("display") or ""))
        spok_clauses = _split_display_clauses(str(act.get("spoken") or act.get("display") or ""))
        if not disp_clauses:
            continue
        for ci, d_cl in enumerate(disp_clauses):
            s_hint = spok_clauses[ci] if len(spok_clauses) == len(disp_clauses) else d_cl
            sent_records.append({"act": act_idx, "disp": d_cl, "spoken_hint": s_hint})

    pauses, _ = detect_pauses_and_spans(wav_p, tot_d) if (wav_p and wav_p.exists()) else ([], [])
    heard_spans: list[tuple[float, float]] | None = None
    if wav_p and wav_p.exists() and not act_durations and sent_records:
        heard_spans = _listen_sentence_timestamps_gemini(wav_p, sent_records, tot_d)
        if heard_spans:
            heard_spans = _snap_to_silence_valleys(heard_spans, pauses)

    if heard_spans and len(heard_spans) == len(sent_records):
        act_span_map: dict[int, list[tuple[float, float]]] = {}
        for rec, (st, en) in zip(sent_records, heard_spans):
            act_i = rec["act"]
            act_span_map.setdefault(act_i, []).append((st, en))
            disp_words = [w for w in rec["disp"].split() if w]
            if not disp_words:
                continue
            wts = [spoken_syllable_weight(w) for w in disp_words]
            tot_w = max(0.1, sum(wts))
            usable = max(0.25, en - st)
            wc = st
            for w, wt in zip(disp_words, wts):
                seg = max(0.06, usable * (wt / tot_w))
                aligned_words.append({"disp": w, "act": act_i, "start": round(wc, 3), "end": round(wc + seg, 3)})
                wc += seg

        beat_bounds: list[float] = [0.0]
        for a_i in range(len(acts)):
            sp_list = act_span_map.get(a_i)
            if a_i > 0:
                prev_end = act_span_map.get(a_i - 1, [(0.0, beat_bounds[-1])])[-1][1]
                cur_start = sp_list[0][0] if sp_list else prev_end
                beat_bounds.append(round(0.5 * (prev_end + cur_start), 3))
        last_end = heard_spans[-1][1]
        beat_bounds.append(round(max(last_end, tot_d - 0.35), 3))
        all_pauses = pauses
    else:
        if single_wav or not act_durations:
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
            disp_words = [w for w in str(act.get("display") or "").split() if w]
            if disp_words:
                pad_in = 0.04 if act_idx == 0 else 0.06
                pad_out = 0.06
                usable = max(0.4, b_dur - pad_in - pad_out)
                wts = [spoken_syllable_weight(w) for w in disp_words]
                tot_w = max(0.1, sum(wts))
                wc = b_st + pad_in
                for w, wt in zip(disp_words, wts):
                    seg = max(0.06, usable * (wt / tot_w))
                    aligned_words.append({"disp": w, "act": act_idx, "start": round(wc, 3), "end": round(wc + seg, 3)})
                    wc += seg

    def _find_anchor_time(act_words: list[dict], anchor: str, min_t: float, max_t: float) -> float | None:
        if not anchor or not act_words:
            return None
        tokens = [re.sub(r"[^\w@/+\-]", "", t.lower()) for t in anchor.split() if len(re.sub(r"[^\w@/+\-]", "", t)) >= 2]
        if not tokens:
            return None
        for idx_w, wobj in enumerate(act_words):
            wt = float(wobj.get("start", 0.0))
            if wt < min_t or wt > max_t:
                continue
            wclean = re.sub(r"[^\w@/+\-]", "", str(wobj.get("disp", "")).lower())
            if tokens[0] in wclean or wclean in tokens[0]:
                # Bonus check next word if multi-word anchor
                if len(tokens) == 1:
                    return wt
                if idx_w + 1 < len(act_words):
                    w2 = re.sub(r"[^\w@/+\-]", "", str(act_words[idx_w + 1].get("disp", "")).lower())
                    if tokens[1] in w2 or w2 in tokens[1]:
                        return wt
                return wt
        return None

    for act_idx in range(len(acts)):
        b_st = beat_bounds[act_idx]
        b_en = beat_bounds[act_idx + 1] if act_idx + 1 < len(beat_bounds) else b_st + 6.5
        b_dur = max(0.8, b_en - b_st)
        act_scenes = [dict(s) for s in scenes if int(s.get("act", 0)) == act_idx]
        act_words = [w for w in aligned_words if int(w.get("act", -1)) == act_idx]
        if act_scenes:
            w_sum = sum(float(s.get("weight") or 1.0) for s in act_scenes)
            split_pts = [b_st]
            local_pauses = [p for p in all_pauses if b_st + 1.0 <= p <= b_en - 1.0]
            acc_w = 0.0
            for idx_sc, sc in enumerate(act_scenes[:-1]):
                acc_w += float(sc.get("weight") or 1.0)
                exp_t = b_st + b_dur * (acc_w / max(0.1, w_sum))
                next_sc = act_scenes[idx_sc + 1]
                remaining = len(act_scenes) - 1 - idx_sc
                min_allowed = split_pts[-1] + 1.15
                max_allowed = b_en - (remaining * 1.15)
                # First try exact spoken_anchor lock on the NEXT shot (so it appears right when its phrase is spoken!)
                anc_t = _find_anchor_time(act_words, str(next_sc.get("spoken_anchor") or ""), min_allowed, max_allowed)
                if anc_t is not None:
                    pt = max(min_allowed, min(max_allowed, anc_t - 0.12))
                else:
                    cands = [p for p in local_pauses if p > min_allowed and p < max_allowed and abs(p - exp_t) <= 0.75]
                    pt = min(cands, key=lambda p: abs(p - exp_t)) if cands else max(min_allowed, min(max_allowed, exp_t))
                split_pts.append(round(pt, 3))
            split_pts.append(round(b_en, 3))

            for i_s, sc in enumerate(act_scenes):
                s_st, s_en = split_pts[i_s], split_pts[i_s + 1]
                sc["start_s"] = round(s_st, 3)
                sc["end_s"] = round(s_en, 3)
                sc["duration_s"] = round(max(1.1, s_en - s_st), 3)
                timed_scenes.append(sc)

    # V22 HARD FAST-CUT ENFORCER: NEVER allow ANY shot to linger > 3.9s (except final brand_outro <= 4.5s)!
    # Automatically splits any overly-long shot into fresh, high-energy 2.3-3.4s visual switches synced to the words spoken!
    MAX_HOLD_S = 3.9
    fast_scenes: list[dict] = []
    alt_types = ["kinetic_marquee", "quote_spotlight", "split_impact", "stat_slam"]
    trans_pool = ["whip-left", "whip-up", "zoom-punch", "flash", "whip-right"]

    for sc in timed_scenes:
        dur = float(sc["end_s"]) - float(sc["start_s"])
        is_outro = sc.get("type") == "brand_outro"
        limit = 4.6 if is_outro else MAX_HOLD_S
        if dur <= limit or is_outro:
            fast_scenes.append(sc)
            continue

        n_parts = max(2, int(round(dur / 2.9)))
        step = dur / n_parts
        for pi in range(n_parts):
            sub_st = round(float(sc["start_s"]) + pi * step, 3)
            sub_en = round(float(sc["end_s"]) if pi == n_parts - 1 else (float(sc["start_s"]) + (pi + 1) * step), 3)
            if pi == 0:
                part = dict(sc)
                part["start_s"] = sub_st
                part["end_s"] = sub_en
                part["duration_s"] = round(max(1.1, sub_en - sub_st), 3)
                fast_scenes.append(part)
            else:
                # Extract the EXACT words spoken during [sub_st, sub_en] for a dynamic kinetic visual switch!
                win_words = [
                    str(w.get("disp", ""))
                    for w in aligned_words
                    if float(w.get("start", 0)) >= sub_st - 0.15 and float(w.get("start", 0)) <= sub_en
                ]
                phrase = " ".join(win_words[:5]).rstrip(",.;:") if win_words else str(sc.get("headline") or "")
                new_t = alt_types[(len(fast_scenes) + pi) % len(alt_types)]
                if fast_scenes and fast_scenes[-1].get("type") == new_t:
                    new_t = alt_types[(len(fast_scenes) + pi + 1) % len(alt_types)]
                prev_mode = fast_scenes[-1].get("mode", "dark") if fast_scenes else "dark"
                part = {
                    "id": f"{sc.get('id', 's')}_{pi}",
                    "act": sc.get("act", 0),
                    "type": new_t,
                    "mode": "light" if prev_mode == "dark" else "dark",
                    "transition": trans_pool[(len(fast_scenes) + pi) % len(trans_pool)],
                    "start_s": sub_st,
                    "end_s": sub_en,
                    "duration_s": round(max(1.1, sub_en - sub_st), 3),
                    "badge": sc.get("badge") or "",
                    "bg_word": sc.get("bg_word") or "FOCUS",
                    "headline": phrase or str(sc.get("headline") or ""),
                    "stat_value": (win_words[0] if (new_t == "stat_slam" and win_words) else ""),
                    "stat_label": phrase,
                    "subtext": " ".join(win_words[5:11]).rstrip(",.;:") if len(win_words) > 5 else "",
                }
                fast_scenes.append(part)

    for idx_f, fs in enumerate(fast_scenes):
        fs["id"] = f"s{idx_f+1:02d}"
    timed_scenes = fast_scenes

    if timed_scenes:
        final_end = max(timed_scenes[-1]["end_s"] + 0.55, tot_d + 0.35)
        timed_scenes[-1]["end_s"] = round(final_end, 3)
        timed_scenes[-1]["duration_s"] = round(timed_scenes[-1]["end_s"] - timed_scenes[-1]["start_s"], 3)

    total_dur = round(timed_scenes[-1]["end_s"], 3) if timed_scenes else round(beat_bounds[-1] + 0.55, 3)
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
