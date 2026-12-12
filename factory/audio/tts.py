import asyncio
import base64
import logging
import os
from pathlib import Path
import re
import subprocess
import time
import wave
import edge_tts
import httpx
from factory.turso import TursoDB

log = logging.getLogger("vf.tts")

EDGE_VOICES = {
    "si": ("si-LK-ThiliniNeural", "+3%"),
    "hi": ("hi-IN-MadhurNeural", "+4%"),
    "en": ("en-US-AndrewMultilingualNeural", "+4%"),
}

# Locked Phase 1.5 natural voices from user audio review:
# - Sulafat (si-LK) sounded warm, natural & human
# - Charon (en-US) sounded crisp & documentary-grade
# - Puck (hi-IN) sounded lively & natural
GEMINI_VOICES = {
    "si": "Sulafat",
    "hi": "Puck",
    "en": "Charon",
}

GEMINI_LANG_CODES = {
    "si": "si-LK",
    "hi": "hi-IN",
    "en": "en-US",
}

GEMINI_STYLES = {
    "si": "warm, natural, conversational Sri Lankan narrator, smooth crisp pace, complete every final syllable clearly",
    "hi": "lively, warm, conversational young Indian creator, smooth natural flow, complete every sentence cleanly",
    "en": "crisp, engaging documentary narrator like Vox, steady breath control, natural conversational rhythm",
}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gig-neelo", "@GigniloBot": "Gig-neelo Bot"},
    "si": {
        "GIGNILO": "ගිග් නීලෝ",
        "@GigniloBot": "ගිග් නීලෝ බොට්",
        "Telegram": "ටෙලිග්‍රෑම්",
        "remote": "රිමෝට්",
        "freelance": "ෆ්‍රීලාන්ස්",
        "scam": "ස්කෑම්",
    },
    "hi": {
        # Smooth single word without artificial mid-word pause
        "GIGNILO": "गिगनीलो",
        "@GigniloBot": "गिगनीलो बॉट",
    },
}


def load_pron_dict(db: TursoDB | None, lang: str) -> dict[str, str]:
    mapping = dict(DEFAULT_PRON_DICT.get(lang, {}))
    if db and db.enabled:
        try:
            rows = db.execute("SELECT written, tts_text FROM vf_pron_dict WHERE lang = ?", [lang])
            for r in rows:
                w = str(r["written"])
                t = str(r["tts_text"])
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
    return out


def _decode_gemini_audio_to_wav(raw_bytes: bytes, mime_type: str, out_wav: Path) -> None:
    mime = (mime_type or "").lower()
    if "wav" in mime or raw_bytes[:4] == b"RIFF":
        tmp = out_wav.with_suffix(".gem_in.wav")
        tmp.write_bytes(raw_bytes)
    elif "mpeg" in mime or "mp3" in mime:
        tmp = out_wav.with_suffix(".gem_in.mp3")
        tmp.write_bytes(raw_bytes)
    elif "ogg" in mime or "opus" in mime:
        tmp = out_wav.with_suffix(".gem_in.ogg")
        tmp.write_bytes(raw_bytes)
    else:
        rate = 24000
        m = re.search(r"rate=(\d+)", mime)
        if m:
            rate = int(m.group(1))
        tmp = out_wav.with_suffix(".gem_in.wav")
        with wave.open(str(tmp), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(raw_bytes)

    # Pad 0.6s clean silence at the end so trailing syllables are NEVER clipped
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp), "-af", "apad=pad_dur=0.6", "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp.unlink(missing_ok=True)


def _try_gemini_tts(
    spoken_text: str,
    lang: str,
    out_wav: Path,
    voice_override: str | None = None,
) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        log.info("GEMINI_API_KEY empty — using edge-tts")
        return False, ""

    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    candidates = [
        m for m in [
            env_model,
            "gemini-3.8-flash-tts",
            "gemini-3.8-flash-lite-tts",
            "gemini-3.1-flash-tts-preview",
        ] if m
    ]
    voice = voice_override or GEMINI_VOICES.get(lang, "Charon")
    lang_code = GEMINI_LANG_CODES.get(lang, "en-US")
    style = GEMINI_STYLES.get(lang, GEMINI_STYLES["en"])

    # Ensure sentence-ending punctuation so Gemini TTS never rushes/clips the final word
    clean_input = spoken_text.strip()
    if clean_input and clean_input[-1] not in ".!?।":
        clean_input += "."

    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payloads = [
            {
                "contents": [
                    {
                        "role": "user",
                        "parts": [{"text": clean_input, "speechMetadata": {"style": style}}],
                    }
                ],
                "generationConfig": {
                    "temperature": 1.0,
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {
                        "languageCode": lang_code,
                        "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}},
                    },
                },
            },
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input}]}],
                "generationConfig": {
                    "temperature": 1.0,
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {
                        "languageCode": lang_code,
                        "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}},
                    },
                },
            },
        ]

        for p_idx, payload in enumerate(payloads):
            try:
                with httpx.Client(timeout=90) as client:
                    r = client.post(url, json=payload)
                if r.status_code == 429:
                    log.warning("Gemini TTS (%s) HTTP 429 — waiting 6s and retrying once", model)
                    time.sleep(6.0)
                    with httpx.Client(timeout=90) as client:
                        r = client.post(url, json=payload)
                if r.status_code == 400 and p_idx == 0:
                    continue
                if r.status_code != 200:
                    log.warning("Gemini TTS (%s) HTTP %d: %s", model, r.status_code, r.text[:200])
                    break
                data = r.json()
                parts = (((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                audio_part = next((p.get("inlineData") for p in parts if isinstance(p, dict) and p.get("inlineData")), None)
                if not audio_part or not audio_part.get("data"):
                    break
                raw_bytes = base64.b64decode(audio_part["data"])
                if len(raw_bytes) < 2000:
                    break
                _decode_gemini_audio_to_wav(raw_bytes, audio_part.get("mimeType", ""), out_wav)
                log.info("Gemini TTS SUCCESS (%s, voice=%s, lang=%s, bytes=%d)", model, voice, lang_code, len(raw_bytes))
                return True, f"{model}:{voice}"
            except Exception as e:
                log.warning("Gemini TTS (%s) exception: %s", model, str(e)[:160])
                break

    return False, ""


async def _edge_tts_synth(spoken_text: str, voice: str, rate: str, out_mp3: Path) -> list[dict]:
    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    boundaries: list[dict] = []
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                boundaries.append({
                    "word": chunk["text"],
                    "start": round(start_s, 3),
                    "end": round(start_s + dur_s, 3),
                })
    return boundaries


def synthesize_voice(
    spoken_text: str,
    lang: str,
    out_wav: Path,
    db: TursoDB | None = None,
    prefer_edge: bool = False,
    voice_override: str | None = None,
) -> dict:
    """Synthesizes natural 48kHz mono WAV (Gemini 3.8 Expressive TTS -> edge-tts fallback)."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    clean_spoken = apply_pron_dict(spoken_text, pdict)

    if not prefer_edge:
        ok, gem_tag = _try_gemini_tts(clean_spoken, lang, out_wav, voice_override=voice_override)
        if ok:
            return {"engine": "gemini-tts", "voice": gem_tag, "boundaries": [], "tts_text": clean_spoken}

    voice, rate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    tmp_mp3 = out_wav.with_suffix(".edge.mp3")
    boundaries = asyncio.run(_edge_tts_synth(clean_spoken, voice, rate, tmp_mp3))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_mp3), "-af", "apad=pad_dur=0.6", "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_mp3.unlink(missing_ok=True)
    return {"engine": "edge-tts", "voice": f"{voice}({rate})", "boundaries": boundaries, "tts_text": clean_spoken}
