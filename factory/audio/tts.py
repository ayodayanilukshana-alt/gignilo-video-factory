import asyncio
import base64
import logging
import os
from pathlib import Path
import re
import subprocess
import wave
import edge_tts
import httpx
from factory.turso import TursoDB

log = logging.getLogger("vf.tts")

# Natural, conversational neural fallback voices (used only if Gemini TTS is rate-limited)
EDGE_VOICES = {
    "si": ("si-LK-SameeraNeural", "+4%"),
    "hi": ("hi-IN-MadhurNeural", "+5%"),
    "en": ("en-US-AvaMultilingualNeural", "+5%"),
}

# Expressive Google AI Studio prebuilt studio voices
GEMINI_VOICES = {
    "si": "Puck",
    "hi": "Aoede",
    "en": "Zephyr",
}

GEMINI_STYLE_PROMPTS = {
    "si": (
        "Read the following Sinhala script aloud in a warm, natural, energetic Sri Lankan "
        "conversational voice — like a sharp Colombo YouTuber talking to a friend. "
        "Do NOT sound like a stiff newsreader. Keep natural rhythm, smooth English loanwords, "
        "and crisp pacing. Read ONLY the text after the colon:"
    ),
    "hi": (
        "Read the following Hindi/Hinglish script aloud in a lively, warm, natural Indian "
        "creator voice — like a smart senior talking to a friend. Crisp engaging pace, "
        "natural intonation, zero robotic stiffness. Read ONLY the text after the colon:"
    ),
    "en": (
        "Read the following script aloud in a crisp, warm, engaging documentary narrator voice "
        "like Vox or Johnny Harris — conversational, energetic, natural pauses, zero robotic tone. "
        "Read ONLY the text after the colon:"
    ),
}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gigneelo", "@GigniloBot": "Gigneelo Bot"},
    "si": {
        "GIGNILO": "ගිග්නිලෝ",
        "@GigniloBot": "ගිග්නිලෝ බොට්",
        "Telegram": "ටෙලිග්‍රෑම්",
        "remote": "රිමෝට්",
        "freelance": "ෆ්‍රීලාන්ස්",
        "scam": "ස්කෑම්",
    },
    "hi": {"GIGNILO": "गिग्नीलो", "@GigniloBot": "गिग्नीलो बॉट"},
}


def load_pron_dict(db: TursoDB | None, lang: str) -> dict[str, str]:
    mapping = dict(DEFAULT_PRON_DICT.get(lang, {}))
    if db and db.enabled:
        try:
            rows = db.execute("SELECT written, tts_text FROM vf_pron_dict WHERE lang = ?", [lang])
            for r in rows:
                w = str(r["written"])
                t = str(r["tts_text"])
                # Smooth out legacy hyphenated English form if present
                if lang == "en" and t == "Gig-nee-lo":
                    t = "Gigneelo"
                elif lang == "en" and t == "Gig-nee-lo Bot":
                    t = "Gigneelo Bot"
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
        # Raw 24kHz 16-bit mono PCM (audio/L16;codec=pcm;rate=24000)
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

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp), "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp.unlink(missing_ok=True)


def _try_gemini_tts(spoken_text: str, lang: str, out_wav: Path) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        log.info("GEMINI_API_KEY empty — using edge-tts")
        return False, ""

    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    candidates = [m for m in [env_model, "gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts"] if m]
    voice = GEMINI_VOICES.get(lang, "Zephyr")
    style_cue = GEMINI_STYLE_PROMPTS.get(lang, GEMINI_STYLE_PROMPTS["en"])
    prompt_text = f"{style_cue}\n\n{spoken_text}"

    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt_text}]}],
            "generationConfig": {
                "temperature": 1.0,
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}
                },
            },
        }
        try:
            with httpx.Client(timeout=75) as client:
                r = client.post(url, json=payload)
            if r.status_code != 200:
                log.warning("Gemini TTS (%s) HTTP %d: %s", model, r.status_code, r.text[:180])
                continue
            data = r.json()
            parts = (((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            audio_part = next((p.get("inlineData") for p in parts if isinstance(p, dict) and p.get("inlineData")), None)
            if not audio_part or not audio_part.get("data"):
                log.warning("Gemini TTS (%s) returned no inlineData audio", model)
                continue
            raw_bytes = base64.b64decode(audio_part["data"])
            if len(raw_bytes) < 2000:
                log.warning("Gemini TTS (%s) audio too short (%d bytes)", model, len(raw_bytes))
                continue
            _decode_gemini_audio_to_wav(raw_bytes, audio_part.get("mimeType", ""), out_wav)
            log.info("Gemini TTS SUCCESS (%s, voice=%s, bytes=%d)", model, voice, len(raw_bytes))
            return True, f"{model}:{voice}"
        except Exception as e:
            log.warning("Gemini TTS (%s) exception: %s", model, str(e)[:160])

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
) -> dict:
    """Synthesizes natural 48kHz mono WAV (Gemini Expressive TTS -> edge-tts fallback)."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    clean_spoken = apply_pron_dict(spoken_text, pdict)

    if not prefer_edge:
        ok, gem_tag = _try_gemini_tts(clean_spoken, lang, out_wav)
        if ok:
            return {"engine": "gemini-tts", "voice": gem_tag, "boundaries": [], "tts_text": clean_spoken}

    voice, rate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    tmp_mp3 = out_wav.with_suffix(".edge.mp3")
    boundaries = asyncio.run(_edge_tts_synth(clean_spoken, voice, rate, tmp_mp3))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_mp3.unlink(missing_ok=True)
    return {"engine": "edge-tts", "voice": f"{voice}({rate})", "boundaries": boundaries, "tts_text": clean_spoken}
