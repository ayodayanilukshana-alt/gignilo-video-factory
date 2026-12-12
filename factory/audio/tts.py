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

EDGE_VOICES = {
    "si": "si-LK-SameeraNeural",
    "hi": "hi-IN-MadhurNeural",
    "en": "en-US-AndrewMultilingualNeural",
}

GEMINI_VOICES = {
    "si": "Puck",
    "hi": "Kore",
    "en": "Charon",
}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gig-nee-lo", "@GigniloBot": "Gig-nee-lo Bot"},
    "si": {"GIGNILO": "ගිග්නිලෝ", "@GigniloBot": "ගිග්නිලෝ බොට්", "Telegram": "ටෙලිග්‍රෑම්", "remote": "රිමෝට්", "scam": "ස්කෑම්"},
    "hi": {"GIGNILO": "गिग्नीलो", "@GigniloBot": "गिग्नीलो बॉट"},
}


def load_pron_dict(db: TursoDB | None, lang: str) -> dict[str, str]:
    mapping = dict(DEFAULT_PRON_DICT.get(lang, {}))
    if db and db.enabled:
        try:
            rows = db.execute("SELECT written, tts_text FROM vf_pron_dict WHERE lang = ?", [lang])
            for r in rows:
                mapping[str(r["written"])] = str(r["tts_text"])
        except Exception:
            pass
    return mapping


def apply_pron_dict(text: str, mapping: dict[str, str]) -> str:
    out = text
    # Sort longest keys first so @GigniloBot replaces before GIGNILO
    for written in sorted(mapping.keys(), key=len, reverse=True):
        tts_txt = mapping[written]
        if written.startswith("@"):
            out = re.sub(re.escape(written), tts_txt, out, flags=re.IGNORECASE)
        else:
            out = re.sub(rf"\b{re.escape(written)}\b", tts_txt, out, flags=re.IGNORECASE)
    return out


def _try_gemini_tts(spoken_text: str, lang: str, out_wav: Path) -> bool:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return False
    model = os.getenv("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts").strip()
    voice = GEMINI_VOICES.get(lang, "Charon")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": spoken_text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}
            },
        },
    }
    try:
        with httpx.Client(timeout=60) as client:
            r = client.post(url, json=payload)
        if r.status_code != 200:
            log.warning("Gemini TTS HTTP %d -> falling back to edge-tts", r.status_code)
            return False
        data = r.json()
        part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
        pcm_bytes = base64.b64decode(part["data"])
        if len(pcm_bytes) < 2000:
            return False
        raw_wav = out_wav.with_suffix(".gem.wav")
        with wave.open(str(raw_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(pcm_bytes)
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw_wav), "-ar", "48000", "-ac", "1", str(out_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        raw_wav.unlink(missing_ok=True)
        return True
    except Exception as e:
        log.warning("Gemini TTS error (%s) -> falling back to edge-tts", str(e)[:140])
        return False


async def _edge_tts_synth(spoken_text: str, voice: str, out_mp3: Path) -> list[dict]:
    comm = edge_tts.Communicate(spoken_text, voice=voice)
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
    """Synthesizes 48kHz mono WAV. Returns engine used + any word boundaries emitted."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    clean_spoken = apply_pron_dict(spoken_text, pdict)

    if not prefer_edge and _try_gemini_tts(clean_spoken, lang, out_wav):
        return {"engine": "gemini-tts", "voice": GEMINI_VOICES.get(lang, "Charon"), "boundaries": [], "tts_text": clean_spoken}

    voice = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    tmp_mp3 = out_wav.with_suffix(".edge.mp3")
    boundaries = asyncio.run(_edge_tts_synth(clean_spoken, voice, tmp_mp3))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "48000", "-ac", "1", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_mp3.unlink(missing_ok=True)
    return {"engine": "edge-tts", "voice": voice, "boundaries": boundaries, "tts_text": clean_spoken}
