import asyncio
import base64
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
    "si": ("si-LK-SameeraNeural", "+7%"),
    "hi": ("hi-IN-MadhurNeural", "+7%"),
    "en": ("en-US-AndrewMultilingualNeural", "+5%"),
}

GEMINI_VOICES = {
    "si": "Orus",      # Consistent, grounded, warm male documentary storyteller
    "hi": "Puck",      # Natural conversational Indian creator
    "en": "Charon",    # Crisp Vox / documentary narrator
}

GEMINI_LANG_CODES = {"si": "si-LK", "hi": "hi-IN", "en": "en-US"}

UNIFIED_STYLES = {
    "si": (
        "Consistent, sharp, intelligent Colombo Sri Lankan documentary narrator like Vox or Johnny Harris. "
        "Maintain ONE steady, engaging, natural human voice and uniform rhythm from the first word to the last word. "
        "Clear crisp pronunciation, brief natural pauses between paragraphs, ZERO stiff newsreader tone, ZERO sudden speedups, ZERO shouting."
    ),
    "hi": (
        "Consistent, clear, engaging young Indian documentary storyteller like Vox. "
        "Maintain ONE steady natural human voice and uniform crisp cadence from start to finish, brief pauses between paragraphs, zero shouting."
    ),
    "en": (
        "Consistent, crisp, engaging documentary narrator like Vox or Johnny Harris. "
        "Maintain ONE steady, grounded human voice and smooth uniform rhythm from start to finish, brief pauses between paragraphs."
    ),
}

# Gentle uniform tempo polish applied ONCE to the entire continuous WAV (never speeds up mid-sentence!)
TEMPO_BOOST = {"si": 1.07, "hi": 1.07, "en": 1.05}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gig-neelo", "@GigniloBot": "Gig-neelo Bot"},
    "si": {
        "GIGNILO": "ගිග් නීලෝ",
        "@GigniloBot": "ගිග් නීලෝ බොට්",
        "Telegram": "ටෙලිග්‍රෑම්",
        "WhatsApp": "වට්ස්ඇප්",
        "remote": "රිමෝට්",
        "freelance": "ෆ්‍රීලාන්ස්",
        "scam": "ස්කෑම්",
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


def _polish_continuous_wav(in_path: Path, out_wav: Path, lang: str) -> None:
    """
    Uniform studio polish for ONE continuous voice track:
    - Trims dead leading silence cleanly.
    - Only trims unusually long dead gaps (>0.38s) so natural pauses stay intact & smooth!
    - Applies ONE uniform gentle tempo boost (1.07x) + clean 0.50s tail pad.
    """
    tempo = TEMPO_BOOST.get(lang, 1.06)
    af = (
        f"highpass=f=80,"
        f"agate=threshold=0.009:ratio=2.2:attack=10:release=150,"
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB:"
        f"stop_periods=-1:stop_duration=0.38:stop_threshold=-39dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.03:start_threshold=-40dB,areverse,"
        f"atempo={tempo:.2f},apad=pad_dur=0.50"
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
    if "mpeg" in mime or "mp3" in mime:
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


def _call_gemini_continuous(full_text: str, lang: str, voice: str, style: str, out_raw: Path) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return False, ""
    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    candidates = [m for m in [env_model, "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"] if m]
    lang_code = GEMINI_LANG_CODES.get(lang, "en-US")
    clean_input = full_text.strip()
    if clean_input and clean_input[-1] not in ".?।":
        clean_input += "."

    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payloads = [
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input, "speechMetadata": {"style": style}}]}],
                "generationConfig": {"temperature": 0.55, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
            },
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input}]}],
                "generationConfig": {"temperature": 0.55, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
            },
        ]
        for p_idx, payload in enumerate(payloads):
            for retry in range(3):
                try:
                    with httpx.Client(timeout=120) as client:
                        r = client.post(url, json=payload)
                    if r.status_code in (429, 503):
                        wait_s = 6.0 * (retry + 1)
                        log.warning("Gemini TTS (%s) HTTP %d — waiting %.0fs (retry %d/3)", model, r.status_code, wait_s, retry + 1)
                        time.sleep(wait_s)
                        continue
                    if r.status_code == 400 and p_idx == 0:
                        break
                    if r.status_code != 200:
                        log.warning("Gemini TTS (%s) HTTP %d: %s", model, r.status_code, r.text[:160])
                        break
                    parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                    ap = next((p.get("inlineData") for p in parts if isinstance(p, dict) and p.get("inlineData")), None)
                    if not ap or not ap.get("data"):
                        break
                    raw_bytes = base64.b64decode(ap["data"])
                    if len(raw_bytes) < 4000:
                        break
                    _decode_raw_audio(raw_bytes, ap.get("mimeType", ""), out_raw).replace(out_raw)
                    log.info("SINGLE-VOICE Continuous Gemini TTS SUCCESS (%s:%s, %d bytes)", model, voice, len(raw_bytes))
                    return True, f"{model}:{voice}"
                except Exception as e:
                    log.warning("Gemini TTS (%s) attempt %d error: %s", model, retry + 1, str(e)[:140])
                    time.sleep(3.0)
    return False, ""


async def _edge_tts_synth_full(spoken_text: str, voice: str, rate: str, out_mp3: Path) -> list[dict]:
    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    boundaries: list[dict] = []
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                st = chunk["offset"] / 10_000_000.0
                du = chunk["duration"] / 10_000_000.0
                boundaries.append({"word": chunk["text"], "start": round(st, 3), "end": round(st + du, 3)})
    return boundaries


def synthesize_acts_voice(
    acts: list[dict],
    lang: str,
    out_wav: Path,
    db: TursoDB | None = None,
    prefer_edge: bool = False,
    voice_override: str | None = None,
) -> dict:
    """
    V12 SINGLE-VOICE CONTINUOUS SYNTHESIS!
    Synthesizes ALL beats together in ONE continuous call with natural paragraph breaks (`\n\n`)
    so the voice timbre, accent, and speed are 100.0% IDENTICAL from 0.00s to the end!
    NEVER mixes two different voices inside one video!
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    voice = voice_override if (voice_override and voice_override != "auto") else GEMINI_VOICES.get(lang, "Charon")
    style = UNIFIED_STYLES.get(lang, UNIFIED_STYLES["en"])

    beat_texts = [
        apply_pron_dict(str(a.get("spoken") or a.get("text") or a.get("display") or ""), pdict)
        for a in acts
    ]
    # Join beats with clean paragraph breaks so the narrator naturally breathes between beats
    full_script = "\n\n".join(t for t in beat_texts if t)

    raw_p = out_wav.parent / "_single_raw.wav"
    boundaries: list[dict] = []
    used_engine = "gemini-tts"
    used_voice = ""

    ok = False
    if not prefer_edge:
        ok, tag = _call_gemini_continuous(full_script, lang, voice, style, raw_p)
        if ok:
            used_voice = tag

    if not ok:
        # Strict single-voice fallback: ENTIRE video uses ONE consistent edge-tts voice!
        used_engine = "edge-tts"
        ev, erate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
        used_voice = f"{ev}({erate})"
        tmp_mp3 = out_wav.parent / "_single_edge.mp3"
        boundaries = asyncio.run(_edge_tts_synth_full(full_script.replace("\n\n", " "), ev, erate, tmp_mp3))
        raw_p = tmp_mp3

    _polish_continuous_wav(raw_p, out_wav, lang)
    raw_p.unlink(missing_ok=True)
    total_dur = round(get_audio_duration(out_wav), 3)

    return {
        "engine": used_engine,
        "voice": used_voice,
        "single_wav": str(out_wav),
        "boundaries": boundaries,
        "act_durations": [],  # Computed by V12 DP Acoustic Pause Aligner from the continuous WAV!
        "act_wavs": [],
        "total_duration_s": total_dur,
    }
