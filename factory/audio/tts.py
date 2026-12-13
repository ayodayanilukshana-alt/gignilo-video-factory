"""
Phase A3: Beat-Level Consistent Single-Voice TTS Engine.
Solves BOTH earlier failure modes:
  - Groups beats into 4–5 clean chunks (150ms silence join) so every beat's exact audio duration
    is measured ground truth (zero cumulative drift!).
  - Strict Single-Voice Lock: Uses polite 4.2s pacing + 3 retries with backoff on Gemini TTS;
    if Gemini is unavailable on ANY chunk, falls back cleanly to ONE single edge-tts voice
    for the ENTIRE video (NEVER mixes two voices inside one video!).
"""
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

GEMINI_VOICES = {"si": "Orus", "hi": "Puck", "en": "Charon"}
GEMINI_LANG_CODES = {"si": "si-LK", "hi": "hi-IN", "en": "en-US"}

# ONE consistent documentary direction across every chunk so voice prosody stays uniform!
CONSISTENT_STYLE = {
    "si": (
        "Calm, sharp, intelligent Colombo Sri Lankan documentary narrator like Vox. "
        "Maintain ONE steady, grounded human voice and consistent rhythm. Clear natural spoken Sinhala, "
        "ZERO stiff newsreader tone, ZERO shouting, ZERO exaggerated surprise."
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


def _polish_beat_wav(in_path: Path, out_wav: Path, lang: str, pad_tail: float = 0.15) -> None:
    tempo = TEMPO_BOOST.get(lang, 1.06)
    af = (
        f"highpass=f=80,"
        f"agate=threshold=0.009:ratio=2.2:attack=10:release=140,"
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB:"
        f"stop_periods=-1:stop_duration=0.30:stop_threshold=-39dB,"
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


def _call_gemini_chunk(text: str, lang: str, voice: str, style: str, out_raw: Path) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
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
                    with httpx.Client(timeout=100) as client:
                        r = client.post(url, json=payload)
                    if r.status_code in (429, 503):
                        wait_s = 7.0 * (retry + 1)
                        log.warning("Gemini TTS (%s) HTTP %d — sleeping %.0fs (retry %d/3)", model, r.status_code, wait_s, retry + 1)
                        time.sleep(wait_s)
                        continue
                    if r.status_code == 400 and p_idx == 0:
                        break
                    if r.status_code != 200:
                        break
                    parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                    ap = next((p.get("inlineData") for p in parts if isinstance(p, dict) and p.get("inlineData")), None)
                    if not ap or not ap.get("data"):
                        break
                    raw_bytes = base64.b64decode(ap["data"])
                    if len(raw_bytes) < 1500:
                        break
                    _decode_raw_audio(raw_bytes, ap.get("mimeType", ""), out_raw).replace(out_raw)
                    return True, f"{model}:{voice}"
                except Exception as e:
                    log.warning("Gemini TTS (%s) retry %d error: %s", model, retry + 1, str(e)[:120])
                    time.sleep(3.0)
    return False, ""


async def _edge_tts_synth_beat(spoken_text: str, voice: str, rate: str, out_mp3: Path) -> list[dict]:
    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    bounds: list[dict] = []
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                st = chunk["offset"] / 10_000_000.0
                du = chunk["duration"] / 10_000_000.0
                bounds.append({"word": chunk["text"], "start": round(st, 3), "end": round(st + du, 3)})
    return bounds


def _concat_wavs(wavs: list[Path], out_wav: Path) -> None:
    if len(wavs) == 1:
        shutil.copyfile(wavs[0], out_wav)
        return
    concat_txt = out_wav.parent / "_beats_concat.txt"
    concat_txt.write_text(chr(10).join(f"file '{p.resolve().as_posix()}'" for p in wavs), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", "-ar", "48000", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    concat_txt.unlink(missing_ok=True)


def synthesize_acts_voice(
    acts: list[dict],
    lang: str,
    out_wav: Path,
    db: TursoDB | None = None,
    prefer_edge: bool = False,
    voice_override: str | None = None,
) -> dict:
    """
    Phase A3 Beat-Level Single-Voice Lock TTS:
    - Synthesizes each of the 5–6 narrative beats with ONE consistent voice & 150ms inter-beat gap.
    - Guarantees STRICT SINGLE-ENGINE LOCK (never mixes Gemini + edge-tts inside one video!).
    - Measures exact ground-truth duration of every beat WAV so shots & captions NEVER drift!
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    voice = voice_override if (voice_override and voice_override != "auto") else GEMINI_VOICES.get(lang, "Charon")
    style = CONSISTENT_STYLE.get(lang, CONSISTENT_STYLE["en"])

    beat_texts = [apply_pron_dict(str(a.get("spoken") or a.get("text") or a.get("display") or ""), pdict) for a in acts]

    # Try ALL beats on Gemini TTS first (polite 4.2s spacing prevents 429 RPM throttling!)
    if not prefer_edge:
        gem_wavs: list[Path] = []
        gem_durs: list[float] = []
        gem_tag = ""
        gem_ok = True
        for i, txt in enumerate(beat_texts):
            if i > 0:
                time.sleep(4.2)
            raw_p = out_wav.parent / f"_gbeat_{i:02d}_raw.wav"
            pol_p = out_wav.parent / f"beat_{i:02d}.wav"
            ok, tag = _call_gemini_chunk(txt, lang, voice, style, raw_p)
            if not ok:
                gem_ok = False
                log.warning("Gemini TTS unavailable on beat %d — switching ENTIRE video cleanly to single edge-tts voice!", i)
                break
            gem_tag = tag
            pad_tail = 0.48 if i == len(beat_texts) - 1 else 0.15
            _polish_beat_wav(raw_p, pol_p, lang, pad_tail=pad_tail)
            raw_p.unlink(missing_ok=True)
            gem_wavs.append(pol_p)
            gem_durs.append(round(get_audio_duration(pol_p), 3))

        if gem_ok and len(gem_wavs) == len(beat_texts):
            _concat_wavs(gem_wavs, out_wav)
            master_dur = round(get_audio_duration(out_wav), 3)
            log.info("Phase A3 Beat-Level Single-Voice Gemini TTS SUCCESS (%s, %d beats, %.2fs)", gem_tag, len(gem_wavs), master_dur)
            return {
                "engine": "gemini-tts",
                "voice": gem_tag,
                "single_wav": str(out_wav),
                "act_durations": gem_durs,
                "act_wavs": [str(p) for p in gem_wavs],
                "total_duration_s": master_dur,
            }

    # Strict Single-Voice Fallback: synthesize ALL beats with ONE edge-tts voice (zero voice switching!)
    ev, erate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    edge_wavs: list[Path] = []
    edge_durs: list[float] = []
    for i, txt in enumerate(beat_texts):
        mp3_p = out_wav.parent / f"_ebeat_{i:02d}.mp3"
        pol_p = out_wav.parent / f"beat_{i:02d}.wav"
        asyncio.run(_edge_tts_synth_beat(txt, ev, erate, mp3_p))
        pad_tail = 0.48 if i == len(beat_texts) - 1 else 0.15
        _polish_beat_wav(mp3_p, pol_p, lang, pad_tail=pad_tail)
        mp3_p.unlink(missing_ok=True)
        edge_wavs.append(pol_p)
        edge_durs.append(round(get_audio_duration(pol_p), 3))

    _concat_wavs(edge_wavs, out_wav)
    master_dur = round(get_audio_duration(out_wav), 3)
    log.info("Phase A3 Beat-Level Single-Voice edge-tts SUCCESS (%s, %d beats, %.2fs)", ev, len(edge_wavs), master_dur)
    return {
        "engine": "edge-tts",
        "voice": f"{ev}({erate})",
        "single_wav": str(out_wav),
        "act_durations": edge_durs,
        "act_wavs": [str(p) for p in edge_wavs],
        "total_duration_s": master_dur,
    }
