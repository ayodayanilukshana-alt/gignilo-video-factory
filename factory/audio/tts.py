"""
V15 Permanent Human-Voice TTS Engine (Zero Robotic AI-Slop Voice!).
Architecture:
  - 1 SINGLE continuous TTS call per video (6x lower quota usage + 100% consistent human prosody!).
  - SHA-256 Voice Cache (`out/_tts_cache/`): identical script/voice never burns an API call twice.
  - Tier 1: Gemini TTS (`gemini-3.8-flash-tts` -> `gemini-3.8-flash-lite-tts` -> `gemini-3.1-flash-tts-preview`)
            with automatic Multi-Key Pool Rotation (`GEMINI_API_KEYS` comma/newline-separated + `GEMINI_API_KEY`)!
  - Tier 2: Google Cloud TTS Chirp 3: HD (`GOOGLE_CLOUD_TTS_KEY`) using the exact same Orus/Puck/Charon voice family!
  - Tier 3: ElevenLabs Multilingual v2 (`ELEVENLABS_API_KEY`) human narration backup!
  - Anti-Slop Guard: `ALLOW_EDGE_FALLBACK` defaults to FALSE so production NEVER silently ships robotic edge-tts!
"""
import asyncio
import base64
import hashlib
import logging
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import wave
import edge_tts
import httpx
from factory.audio.align import get_audio_duration
from factory.turso import TursoDB

log = logging.getLogger("vf.tts")

EDGE_VOICES = {
    "si": ("si-LK-SameeraNeural", "+6%"),
    "hi": ("hi-IN-MadhurNeural", "+6%"),
    "en": ("en-US-AndrewMultilingualNeural", "+4%"),
}

GEMINI_VOICES = {
    "si": "Orus",      # Grounded, warm male documentary storyteller
    "hi": "Puck",      # Natural conversational Indian creator
    "en": "Charon",    # Crisp Vox / documentary narrator
}

GEMINI_LANG_CODES = {"si": "si-LK", "hi": "hi-IN", "en": "en-US"}

CHIRP3_VOICES = {
    "si": ("si-LK", "si-LK-Chirp3-HD-Orus"),
    "hi": ("hi-IN", "hi-IN-Chirp3-HD-Puck"),
    "en": ("en-US", "en-US-Chirp3-HD-Charon"),
}

UNIFIED_STYLES = {
    "si": (
        "Engaging, friendly, natural young Colombo Sri Lankan storyteller (like chatting with a close friend on YouTube/TikTok) — pronounce everyday English loanwords (remote jobs, video editing, graphic design, web development, freelance tasks, bounties, Telegram, channels, bio link, apply, @GigniloBot, 24/7) smoothly in natural Sri Lankan conversational style, lively clear pacing, NEVER stiff newsreader Sinhala. "
        "Maintain ONE steady, warm, grounded human voice and smooth natural rhythm from start to finish. "
        "Crisp everyday Sri Lankan pronunciation, brief natural pauses between paragraphs, ZERO stiff newsreader tone, ZERO shouting."
    ),
    "hi": (
        "Consistent, clear, engaging young Indian documentary storyteller like Vox. "
        "Maintain ONE steady natural human voice and uniform crisp cadence from start to finish, brief pauses between paragraphs, zero shouting."
    ),
    "en": (
        "Consistent, crisp, authoritative documentary narrator like Vox or Lemmino. "
        "Maintain ONE steady, grounded human voice and smooth uniform rhythm from start to finish, brief pauses between paragraphs."
    ),
}

TEMPO_BOOST = {"si": 1.06, "hi": 1.06, "en": 1.04}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gig-neelo", "@GigniloBot": "Gig-neelo Bot"},
    "si": {
        "GIGNILO": "ගිග් නීලෝ",
        "@GigniloBot": "ගිග් නීලෝ බොට්",
        "ගිග්නිලෝ බොට්": "ගිග් නීලෝ බොට්",
        "ගිග්නිලෝ": "ගිග් නීලෝ",
        "Telegram": "ටෙලිග්‍රෑම්",
        "WhatsApp": "වට්ස්ඇප්",
        "SWIFT": "ස්විෆ්ට්",
        "remote": "රිමෝට්",
        "freelance": "ෆ්‍රීලාන්ස්",
        "scam": "ස්කෑම්",
        "Scam Check": "ස්කෑම් චෙක්",
        "hackers": "හැකර්ස්ලා",
        "apply": "ඇප්ලයි",
        "online": "ඔන්ලයින්",
        "bio link": "බයෝ ලින්ක්",
    },
    "hi": {"GIGNILO": "गिगनीलो", "@GigniloBot": "गिगनीलो बॉट"},
}


def load_pron_dict(db: TursoDB | None, lang: str) -> dict[str, str]:
    mapping = dict(DEFAULT_PRON_DICT.get(lang, {}))
    if db and db.enabled:
        try:
            rows = db.execute("SELECT written, tts_text FROM vf_pron_dict WHERE lang = ?", [lang])
            for r in rows:
                w, t = str(r["written"]), str(r["tts_text"])
                if lang == "si" and w == "GIGNILO" and t == "ගිග්නිලෝ":
                    t = "ගිග් නීලෝ"
                elif lang == "si" and w == "@GigniloBot" and t == "ගිග්නිලෝ බොට්":
                    t = "ගිග් නීලෝ බොට්"
                elif lang == "en" and w == "GIGNILO" and t in ("Gig-nee-lo", "Gigneelo"):
                    t = "Gig-neelo"
                elif lang == "en" and w == "@GigniloBot" and t in ("Gig-nee-lo Bot", "Gigneelo Bot"):
                    t = "Gig-neelo Bot"
                elif lang == "hi" and w == "GIGNILO" and t in ("गिग्नीलो", "गिग-नीलो"):
                    t = "गिगनीलो"
                elif lang == "hi" and w == "@GigniloBot" and t in ("गिग्नीलो बॉट", "गिग-नीलो बॉट"):
                    t = "गिगनीलो बॉट"
                mapping[w] = t
        except Exception:
            pass
    return mapping


def apply_pron_dict(text: str, mapping: dict[str, str]) -> str:
    out = text
    for written in sorted(mapping.keys(), key=len, reverse=True):
        tts_txt = mapping[written]
        if written.startswith("@"):
            out = re.sub(re.escape(written), tts_txt, out, flags=re.IGNORECASE)
        else:
            out = re.sub(rf"\b{re.escape(written)}\b", tts_txt, out, flags=re.IGNORECASE)
    out = re.sub(r"!+", ".", out)
    out = re.sub(r"\?{2,}", "?", out)
    return out.strip()


def _collect_gemini_keys() -> list[str]:
    """Collects ALL unique Gemini API keys from GEMINI_API_KEYS (comma/newline separated) + GEMINI_API_KEY."""
    raw_pool = os.getenv("GEMINI_API_KEYS", "") + "," + os.getenv("GEMINI_API_KEY", "")
    keys: list[str] = []
    for k in re.split(r"[,;\s]+", raw_pool):
        k = k.strip()
        if k and k not in keys:
            keys.append(k)
    return keys


def _polish_continuous_wav(in_path: Path, out_wav: Path, lang: str) -> None:
    # V24 Zero-Clip Audio Polish: NEVER use aggressive agate or areverse+silenceremove
    # (which clipped soft Sinhala final syllables!). Trim ONLY leading dead air & pad +0.85s clean tail!
    tempo = min(1.04, TEMPO_BOOST.get(lang, 1.04))
    af = (
        f"highpass=f=75,"
        f"silenceremove=start_periods=1:start_silence=0.03:start_threshold=-46dB,"
        f"atempo={tempo:.2f},apad=pad_dur=0.85"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(in_path), "-af", af, "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _decode_raw_audio(raw_bytes: bytes, mime_type: str, out_raw: Path) -> Path:
    mime = (mime_type or "").lower()
    if "wav" in mime or raw_bytes[:4] == b"RIFF":
        tmp = out_raw.with_suffix(".in.wav")
        tmp.write_bytes(raw_bytes)
        return tmp
    if "mpeg" in mime or "mp3" in mime or raw_bytes[:3] == b"ID3" or raw_bytes[:2] == b"\xff\xfb":
        tmp = out_raw.with_suffix(".in.mp3")
        tmp.write_bytes(raw_bytes)
        return tmp
    rate = 24000
    m = re.search(r"rate=(\d+)", mime)
    if m:
        rate = int(m.group(1))
    tmp = out_raw.with_suffix(".in.wav")
    with wave.open(str(tmp), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(raw_bytes)
    return tmp


def _try_gemini_pool(full_text: str, lang: str, voice: str, style: str, out_raw: Path) -> tuple[bool, str, list[str]]:
    keys = _collect_gemini_keys()
    errors: list[str] = []
    if not keys:
        return False, "", ["no_GEMINI_API_KEY_set"]

    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    models = [m for m in [env_model, "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"] if m]
    lang_code = GEMINI_LANG_CODES.get(lang, "en-US")
    clean_input = full_text.strip()
    if clean_input and clean_input[-1] not in ".?।":
        clean_input += "."

    for k_idx, api_key in enumerate(keys, start=1):
        for model in models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            payloads = [
                {
                    "contents": [{"role": "user", "parts": [{"text": clean_input, "speechMetadata": {"style": style}}]}],
                    "generationConfig": {"temperature": 0.56, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
                },
                {
                    "contents": [{"role": "user", "parts": [{"text": clean_input}]}],
                    "generationConfig": {"temperature": 0.56, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
                },
            ]
            for p_idx, payload in enumerate(payloads):
                for retry in range(2):
                    try:
                        with httpx.Client(timeout=120) as client:
                            r = client.post(url, json=payload)
                        if r.status_code == 429:
                            msg = f"key#{k_idx}:{model}:HTTP429_QUOTA"
                            log.warning("Gemini TTS %s -> %s", msg, r.text[:140])
                            errors.append(msg)
                            if retry == 0:
                                time.sleep(6.0)
                                continue
                            break
                        if r.status_code == 503:
                            if retry == 0:
                                time.sleep(5.0)
                                continue
                            errors.append(f"key#{k_idx}:{model}:HTTP503")
                            break
                        if r.status_code == 400 and p_idx == 0:
                            # Model doesn't accept speechMetadata -> immediately try clean payload #2
                            break
                        if r.status_code != 200:
                            errors.append(f"key#{k_idx}:{model}:HTTP{r.status_code}")
                            log.warning("Gemini TTS key#%d (%s) HTTP %d: %s", k_idx, model, r.status_code, r.text[:140])
                            break
                        parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                        ap = next((p.get("inlineData") for p in parts if isinstance(p, dict) and p.get("inlineData")), None)
                        if not ap or not ap.get("data"):
                            errors.append(f"key#{k_idx}:{model}:empty_audio")
                            break
                        raw_bytes = base64.b64decode(ap["data"])
                        if len(raw_bytes) < 4000:
                            errors.append(f"key#{k_idx}:{model}:tiny_audio")
                            break
                        _decode_raw_audio(raw_bytes, ap.get("mimeType", ""), out_raw).replace(out_raw)
                        log.info("HUMAN VOICE SUCCESS: Gemini key#%d (%s:%s, %d bytes)", k_idx, model, voice, len(raw_bytes))
                        return True, f"{model}:{voice}", errors
                    except Exception as e:
                        errors.append(f"key#{k_idx}:{model}:exc:{str(e)[:60]}")
                        time.sleep(2.5)
    return False, "", errors


def _try_google_cloud_chirp3(full_text: str, lang: str, out_raw: Path) -> tuple[bool, str, str]:
    """Tier-2 Human Voice Backup: Google Cloud TTS Chirp 3: HD (same Orus/Puck/Charon family!)."""
    api_key = os.getenv("GOOGLE_CLOUD_TTS_KEY", "").strip()
    if not api_key:
        return False, "", ""
    lang_code, voice_name = CHIRP3_VOICES.get(lang, ("en-US", "en-US-Chirp3-HD-Charon"))
    url = f"https://texttospeech.googleapis.com/v1/text:synthesize?key={api_key}"
    payload = {
        "input": {"text": full_text.strip()},
        "voice": {"languageCode": lang_code, "name": voice_name},
        "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000},
    }
    try:
        with httpx.Client(timeout=90) as client:
            r = client.post(url, json=payload)
        if r.status_code != 200:
            return False, "", f"gcp_chirp3:HTTP{r.status_code}:{r.text[:120]}"
        b64 = r.json().get("audioContent") or ""
        if not b64:
            return False, "", "gcp_chirp3:empty"
        raw = base64.b64decode(b64)
        _decode_raw_audio(raw, "audio/wav", out_raw).replace(out_raw)
        log.info("HUMAN VOICE SUCCESS: Google Cloud Chirp 3 HD (%s, %d bytes)", voice_name, len(raw))
        return True, f"chirp3-hd:{voice_name}", ""
    except Exception as e:
        return False, "", f"gcp_chirp3:exc:{str(e)[:80]}"


def _try_elevenlabs(full_text: str, lang: str, out_raw: Path) -> tuple[bool, str, str]:
    """Tier-3 Human Voice Backup: ElevenLabs Multilingual v2."""
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        return False, "", ""
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "").strip() or "pNInz6obpgDQGcFmaJgB"  # Adam documentary narrator
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    payload = {
        "text": full_text.strip(),
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.58, "similarity_boost": 0.78, "style": 0.18, "use_speaker_boost": True},
    }
    try:
        with httpx.Client(timeout=90) as client:
            r = client.post(url, headers={"xi-api-key": api_key, "Accept": "audio/mpeg"}, json=payload)
        if r.status_code != 200 or len(r.content) < 4000:
            return False, "", f"elevenlabs:HTTP{r.status_code}"
        _decode_raw_audio(r.content, "audio/mpeg", out_raw).replace(out_raw)
        log.info("HUMAN VOICE SUCCESS: ElevenLabs (%s, %d bytes)", voice_id, len(r.content))
        return True, f"elevenlabs:{voice_id}", ""
    except Exception as e:
        return False, "", f"elevenlabs:exc:{str(e)[:80]}"


async def _edge_tts_synth_full(spoken_text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])


def _synth_one_segment(
    seg_text: str,
    lang: str,
    voice: str,
    style: str,
    out_wav: Path,
    cache_dir: Path,
    *,
    prefer_edge: bool,
    allow_edge_fallback: bool | None,
) -> tuple[str, str, float]:
    """Synthesizes & caches ONE short 15-25s human voice segment cleanly (zero tail clipping!)."""
    chash = hashlib.sha256(f"v29seg|{lang}|{voice}|{seg_text}".encode("utf-8")).hexdigest()[:16]
    cached_wav = cache_dir / f"seg_{lang}_{voice}_{chash}.wav"
    if cached_wav.exists() and cached_wav.stat().st_size > 12_000 and not prefer_edge:
        shutil.copyfile(cached_wav, out_wav)
        return "gemini-tts-cache", f"cached:{voice}", round(get_audio_duration(out_wav), 3)

    raw_p = out_wav.with_suffix(".raw.wav")
    used_engine, used_voice = "", ""
    diag_errors: list[str] = []

    if not prefer_edge:
        ok, tag, errs = _try_gemini_pool(seg_text, lang, voice, style, raw_p)
        diag_errors.extend(errs)
        if ok:
            used_engine, used_voice = "gemini-tts", tag
        if not ok:
            ok, tag, err2 = _try_google_cloud_chirp3(seg_text, lang, raw_p)
            if err2:
                diag_errors.append(err2)
            if ok:
                used_engine, used_voice = "google-cloud-chirp3", tag
        if not ok:
            ok, tag, err3 = _try_elevenlabs(seg_text, lang, raw_p)
            if err3:
                diag_errors.append(err3)
            if ok:
                used_engine, used_voice = "elevenlabs", tag
        if not ok:
            env_allow = os.getenv("ALLOW_EDGE_FALLBACK", "false").strip().lower() in ("1", "true", "yes")
            can_edge = allow_edge_fallback if allow_edge_fallback is not None else env_allow
            if not can_edge:
                raise RuntimeError(f"HUMAN VOICE PROTECTION: all human TTS failed: {'; '.join(diag_errors[:6])}")
            log.warning("ALLOW_EDGE_FALLBACK=true -> edge-tts segment fallback")

    if not used_engine:
        used_engine = "edge-tts"
        ev, erate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
        used_voice = f"{ev}({erate})"
        tmp_mp3 = out_wav.with_suffix(".edge.mp3")
        asyncio.run(_edge_tts_synth_full(seg_text.replace("\n\n", " "), ev, erate, tmp_mp3))
        raw_p = tmp_mp3

    # Trim ONLY leading dead air & mild trailing silence (never clip final syllables!)
    tempo = min(1.04, TEMPO_BOOST.get(lang, 1.04))
    af = (
        f"highpass=f=75,"
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-46dB,"
        f"atempo={tempo:.2f}"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_p), "-af", af, "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    raw_p.unlink(missing_ok=True)
    if used_engine != "edge-tts":
        try:
            shutil.copyfile(out_wav, cached_wav)
        except Exception:
            pass
    return used_engine, used_voice, round(get_audio_duration(out_wav), 3)


def synthesize_acts_voice(
    acts: list[dict],
    lang: str,
    out_wav: Path,
    db: TursoDB | None = None,
    prefer_edge: bool = False,
    voice_override: str | None = None,
    allow_edge_fallback: bool | None = None,
) -> dict:
    """
    V29 3-Segment Zero-Drift Human TTS:
      Splits 6 beats into 3 tight natural segments:
        - Segment 0: Beats 0-1 (Hook + Setup, ~15s)
        - Segment 1: Beats 2-3 (Escalation + Twist, ~24s)
        - Segment 2: Beats 4-5 (GIGNILO Offer + CTA, ~18s)
      Concatenates seamlessly with 0.22s breath pauses + 0.85s clean ending tail,
      AND returns exact `segment_spans` so Beat 4 GIGNILO visuals can NEVER bleed into the story
      and subtitle alignment stays locked to ±0.15s from 00:00 to the very last second!
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    voice = voice_override if (voice_override and voice_override != "auto") else GEMINI_VOICES.get(lang, "Charon")
    style = UNIFIED_STYLES.get(lang, UNIFIED_STYLES["en"])
    cache_dir = out_wav.parent.parent / "_tts_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    beat_texts = [apply_pron_dict(str(a.get("spoken") or a.get("text") or a.get("display") or ""), pdict) for a in acts]
    n_acts = len(acts)
    if n_acts >= 6:
        groups = [[0, 1], [2, 3], list(range(4, n_acts))]
    elif n_acts >= 3:
        groups = [[0], [1], list(range(2, n_acts))]
    else:
        groups = [list(range(n_acts))]

    gap_sec = 0.22
    gap_wav = out_wav.parent / "_breath_gap.wav"
    tail_wav = out_wav.parent / "_tail_pad.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{gap_sec:.2f}", str(gap_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.85", str(tail_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    seg_spans: list[dict] = []
    concat_parts: list[Path] = []
    cursor_s = 0.0
    used_engine, used_voice = "gemini-tts", voice

    for gi, idxs in enumerate(groups):
        seg_txt = "\n\n".join(beat_texts[i] for i in idxs if i < len(beat_texts) and beat_texts[i])
        if not seg_txt.strip():
            continue
        seg_wav = out_wav.parent / f"_seg_{gi}.wav"
        eng, voc, dur = _synth_one_segment(
            seg_txt, lang, voice, style, seg_wav, cache_dir,
            prefer_edge=prefer_edge, allow_edge_fallback=allow_edge_fallback,
        )
        used_engine, used_voice = eng, voc
        if gi > 0:
            concat_parts.append(gap_wav)
            cursor_s += gap_sec
        st_s = round(cursor_s, 3)
        en_s = round(cursor_s + dur, 3)
        seg_spans.append({
            "seg_idx": gi,
            "acts": idxs,
            "start_s": st_s,
            "end_s": en_s,
            "duration_s": dur,
            "wav": str(seg_wav),
        })
        concat_parts.append(seg_wav)
        cursor_s = en_s

    concat_parts.append(tail_wav)
    concat_txt = out_wav.parent / "_tts_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in concat_parts) + "\n", encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    total_dur = round(get_audio_duration(out_wav), 3)
    log.info("V29 3-Segment Human TTS OK: %s (%s) | spans=%s | total=%.2fs", used_engine, used_voice, [(s["acts"], s["start_s"], s["end_s"]) for s in seg_spans], total_dur)
    return {
        "engine": used_engine,
        "voice": used_voice,
        "single_wav": str(out_wav),
        "segment_spans": seg_spans,
        "act_durations": [],
        "act_wavs": [],
        "total_duration_s": total_dur,
    }
