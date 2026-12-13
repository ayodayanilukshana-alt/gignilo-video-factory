"""
Single Continuous Gemini 3.8 Flash TTS Engine (Zero 429 Beat-Loop Fallbacks!).
- Synthesizes the ENTIRE script in ONE continuous Gemini TTS API call (`Orus` SI / `Puck` HI / `Charon` EN)
  with natural paragraph breaks (`\n\n`) between beats so voice timbre & cadence stay 100% human and consistent.
- Uses smart retry backoff (6s, 12s, 18s) across `gemini-3.8-flash-tts` -> `gemini-3.8-flash-lite-tts` -> `gemini-3.1-flash-tts-preview`.
- Only if ALL Gemini models fail, falls back to ONE continuous `edge-tts` call and logs `WARNING: FALLBACK_TO_EDGE_TTS`.
"""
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
from factory.audio.align import get_audio_duration, spoken_syllable_weight
from factory.turso import TursoDB

log = logging.getLogger("vf.tts")

EDGE_VOICES = {
    "si": ("si-LK-SameeraNeural", "+6%"),
    "hi": ("hi-IN-MadhurNeural", "+6%"),
    "en": ("en-US-AndrewMultilingualNeural", "+4%"),
}

GEMINI_VOICES = {"si": "Orus", "hi": "Puck", "en": "Charon"}
GEMINI_LANG_CODES = {"si": "si-LK", "hi": "hi-IN", "en": "en-US"}

CONSISTENT_STYLE = {
    "si": (
        "Calm, sharp, intelligent Colombo Sri Lankan documentary narrator like Vox. "
        "Maintain ONE steady, grounded human voice and consistent natural rhythm. "
        "Clear everyday spoken Colombo Sinhala, ZERO stiff newsreader tone, ZERO shouting, ZERO exaggerated gasping."
    ),
    "hi": (
        "Calm, sharp, engaging Indian documentary storyteller like Vox. "
        "Maintain ONE steady natural human voice and uniform crisp cadence, zero shouting."
    ),
    "en": (
        "Calm, authoritative documentary narrator like Vox or Lemmino. "
        "Maintain ONE steady, grounded human voice and smooth natural rhythm, zero hype."
    ),
}

TEMPO_BOOST = {"si": 1.06, "hi": 1.06, "en": 1.04}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gig-neelo", "@GigniloBot": "Gig-neelo Bot"},
    "si": {
        "GIGNILO": "ගිග් නීලෝ",
        "@GigniloBot": "ගිග් නීලෝ බොට්",
        "SWIFT": "ස්විෆ්ට්",
        "hackers": "හැකර්ස්ලා",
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
            out = re.sub(rf"(?<![a-zA-Z]){re.escape(written)}(?![a-zA-Z])", tts_txt, out, flags=re.IGNORECASE)
    out = re.sub(r"!+", ".", out)
    out = re.sub(r"\?{2,}", "?", out)
    return out.strip()


def _polish_continuous_wav(in_path: Path, out_wav: Path, lang: str, pad_tail: float = 0.52) -> None:
    tempo = TEMPO_BOOST.get(lang, 1.05)
    # Trim excessive silence (>0.34s) down to crisp ~0.34s documentary pauses so silencedetect still finds clean beat breaks!
    af = (
        f"highpass=f=80,"
        f"agate=threshold=0.009:ratio=2.2:attack=10:release=140,"
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB:"
        f"stop_periods=-1:stop_duration=0.34:stop_threshold=-39dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB,areverse,"
        f"atempo={tempo:.2f},apad=pad_dur={pad_tail:.2f}"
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


def _call_gemini_continuous(text: str, lang: str, voice: str, style: str, out_raw: Path) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        log.warning("GEMINI_API_KEY not set; cannot call Gemini TTS")
        return False, ""
    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    candidates = [m for m in [env_model, "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"] if m]
    lang_code = GEMINI_LANG_CODES.get(lang, "en-US")
    clean_input = text.strip()
    if clean_input and clean_input[-1] not in ".?।":
        clean_input += "."

    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payloads = [
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input, "speechMetadata": {"style": style}}]}],
                "generationConfig": {"temperature": 0.58, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
            },
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input}]}],
                "generationConfig": {"temperature": 0.58, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
            },
        ]
        for p_idx, payload in enumerate(payloads):
            for retry in range(3):
                try:
                    with httpx.Client(timeout=120) as client:
                        r = client.post(url, json=payload)
                    if r.status_code in (429, 503):
                        wait_s = 6.0 * (retry + 1)  # 6s, 12s, 18s backoff
                        log.warning("Gemini TTS (%s) HTTP %d — sleeping %.0fs (retry %d/3)", model, r.status_code, wait_s, retry + 1)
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
                    if len(raw_bytes) < 2000:
                        break
                    _decode_raw_audio(raw_bytes, ap.get("mimeType", ""), out_raw).replace(out_raw)
                    return True, f"{model}:{voice}"
                except Exception as e:
                    wait_s = 6.0 * (retry + 1)
                    log.warning("Gemini TTS (%s) retry %d/3 error (%s) — sleeping %.0fs", model, retry + 1, str(e)[:120], wait_s)
                    time.sleep(wait_s)
    return False, ""


async def _edge_tts_synth_continuous(spoken_text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])


def _estimate_proportional_act_durations(beat_texts: list[str], total_dur: float) -> list[float]:
    weights = [
        sum(spoken_syllable_weight(w) for w in txt.split()) + 1.4
        for txt in beat_texts
    ]
    tot_w = max(1.0, sum(weights))
    return [round(total_dur * (wt / tot_w), 3) for wt in weights]


def synthesize_acts_voice(
    acts: list[dict],
    lang: str,
    out_wav: Path,
    db: TursoDB | None = None,
    prefer_edge: bool = False,
    voice_override: str | None = None,
) -> dict:
    """
    Single Continuous Gemini 3.8 Flash TTS Engine:
    - Joins all narrative beats with `\n\n` and synthesizes in ONE single API request (zero 429 beat-loop failures!).
    - Preserves 100% consistent human timbre & cadence from 0.00s to end.
    - Falls back to ONE continuous edge-tts call only if all Gemini TTS models fail.
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    voice = voice_override if (voice_override and voice_override != "auto") else GEMINI_VOICES.get(lang, "Charon")
    style = CONSISTENT_STYLE.get(lang, CONSISTENT_STYLE["en"])

    beat_texts = [apply_pron_dict(str(a.get("spoken") or a.get("text") or a.get("display") or ""), pdict) for a in acts]
    continuous_text = "\n\n".join(t for t in beat_texts if t)

    if not prefer_edge:
        raw_p = out_wav.parent / "_gemini_continuous_raw.wav"
        ok, gem_tag = _call_gemini_continuous(continuous_text, lang, voice, style, raw_p)
        if ok and raw_p.exists():
            _polish_continuous_wav(raw_p, out_wav, lang, pad_tail=0.52)
            raw_p.unlink(missing_ok=True)
            master_dur = round(get_audio_duration(out_wav), 3)
            act_durs = _estimate_proportional_act_durations(beat_texts, master_dur)
            log.info("Single-Call Continuous Gemini TTS SUCCESS (%s, %d beats, %.2fs)", gem_tag, len(beat_texts), master_dur)
            return {
                "engine": "gemini-tts",
                "voice": gem_tag,
                "single_wav": str(out_wav),
                "act_durations": act_durs,
                "act_wavs": [],
                "total_duration_s": master_dur,
            }

    # Fallback: single continuous edge-tts call (never mixes voices mid-video)
    ev, erate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    log.warning("WARNING: FALLBACK_TO_EDGE_TTS — Gemini TTS failed across all models; synthesizing single continuous voice %s", ev)
    mp3_p = out_wav.parent / "_edge_continuous_raw.mp3"
    asyncio.run(_edge_tts_synth_continuous(continuous_text, ev, erate, mp3_p))
    _polish_continuous_wav(mp3_p, out_wav, lang, pad_tail=0.52)
    mp3_p.unlink(missing_ok=True)
    master_dur = round(get_audio_duration(out_wav), 3)
    act_durs = _estimate_proportional_act_durations(beat_texts, master_dur)
    return {
        "engine": "edge-tts",
        "voice": f"{ev}({erate})",
        "single_wav": str(out_wav),
        "act_durations": act_durs,
        "act_wavs": [],
        "total_duration_s": master_dur,
    }
