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
    "si": ("si-LK-SameeraNeural", "+9%"),
    "hi": ("hi-IN-MadhurNeural", "+9%"),
    "en": ("en-US-AndrewMultilingualNeural", "+7%"),
}

GEMINI_VOICES = {
    "si": "Orus",      # Grounded, warm male documentary narrator
    "hi": "Puck",      # Natural conversational Indian creator
    "en": "Charon",    # Crisp Vox / documentary narrator
}

GEMINI_LANG_CODES = {"si": "si-LK", "hi": "hi-IN", "en": "en-US"}

# CALM, COMPOSED DOCUMENTARY DIRECTION — ZERO fake shouting, gasping, or theatrical over-acting!
ACT_STYLES = {
    "si": {
        "hook": "sharp, intelligent, engaging Colombo Sri Lankan documentary narrator like Vox or Johnny Harris, brisk crisp conversational storytelling pace, warm confident human voice, ZERO stiff newsreader tone, ZERO shouting or fake gasps",
        "story": "sharp, clear, engaging Sri Lankan documentary storyteller explaining fascinating real details step-by-step to a friend, brisk smooth rhythm, warm human tone, zero robotic stiffness",
        "cta": "warm, trustworthy, grounded Sri Lankan creator sharing helpful practical info naturally, calm confident tone, clear ending",
    },
    "hi": {
        "hook": "calm, composed, intelligent Indian documentary narrator like Vox, intriguing yet grounded conversational voice, zero shouting or fake melodrama",
        "story": "smooth, clear Indian documentary storyteller explaining real facts naturally, warm steady cadence, zero over-acting",
        "cta": "warm, confident, trustworthy Indian creator sharing a useful free resource calmly and clearly",
    },
    "en": {
        "hook": "calm, composed, authoritative documentary narrator like Vox or Lemmino, quietly intriguing, grounded conversational delivery, zero hype or shouting",
        "story": "clear, steady, thoughtful documentary narrator walking through real history and facts with natural human cadence",
        "cta": "warm, grounded, practical creator closing calmly and clearly",
    },
}

# Natural documentary tempo (1.05x = smooth, crisp, never sleepy, never rushed!)
TEMPO_BOOST = {"si": 1.10, "hi": 1.10, "en": 1.07}

DEFAULT_PRON_DICT = {
    "en": {"GIGNILO": "Gig-neelo", "@GigniloBot": "Gig-neelo Bot"},
    "si": {"GIGNILO": "ගිග් නීලෝ", "@GigniloBot": "ගිග් නීලෝ බොට්", "Telegram": "ටෙලිග්‍රෑම්", "WhatsApp": "වට්ස්ඇප්", "remote": "රිමෝට්", "freelance": "ෆ්‍රීලාන්ස්", "scam": "ස්කෑම්"},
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
    # Calm down melodramatic exclamation marks so Gemini TTS NEVER over-acts or shouts!
    out = re.sub(r"!+", ".", out)
    out = re.sub(r"\?{2,}", "?", out)
    return out.strip()


def _polish_act_wav(in_path: Path, out_wav: Path, lang: str, pad_tail: float = 0.06) -> None:
    """Trims dead leading/trailing silence precisely so acoustic word alignment starts at 0.00s!"""
    tempo = TEMPO_BOOST.get(lang, 1.05)
    af = (
        f"highpass=f=80,"
        f"agate=threshold=0.010:ratio=2.5:attack=10:release=140,"
        f"silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB:"
        f"stop_periods=-1:stop_duration=0.22:stop_threshold=-38dB,"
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


def _call_gemini_single(text: str, lang: str, voice: str, style: str, out_raw: Path) -> tuple[bool, str]:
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
        # CRITICAL: Low temperature (0.62) keeps voice grounded, natural & documentary-grade!
        payloads = [
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input, "speechMetadata": {"style": style}}]}],
                "generationConfig": {"temperature": 0.62, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
            },
            {
                "contents": [{"role": "user", "parts": [{"text": clean_input}]}],
                "generationConfig": {"temperature": 0.60, "responseModalities": ["AUDIO"], "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
            },
        ]
        for p_idx, payload in enumerate(payloads):
            try:
                with httpx.Client(timeout=90) as client:
                    r = client.post(url, json=payload)
                if r.status_code == 429:
                    time.sleep(6.0)
                    with httpx.Client(timeout=90) as client:
                        r = client.post(url, json=payload)
                if r.status_code == 400 and p_idx == 0:
                    continue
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
                log.warning("Gemini TTS (%s) exception: %s", model, str(e)[:140])
                break
    return False, ""


async def _edge_tts_synth(spoken_text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(spoken_text, voice=voice, rate=rate)
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])


def synthesize_acts_voice(
    acts: list[dict],
    lang: str,
    out_wav: Path,
    db: TursoDB | None = None,
    prefer_edge: bool = False,
    voice_override: str | None = None,
) -> dict:
    """
    Synthesizes each short documentary beat separately, preserves per-beat WAV paths
    so the Acoustic Pause Aligner can snap words & clauses to exact real speech timing!
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pdict = load_pron_dict(db, lang)
    voice = voice_override if (voice_override and voice_override != "auto") else GEMINI_VOICES.get(lang, "Charon")
    styles = ACT_STYLES.get(lang, ACT_STYLES["en"])

    act_wavs: list[Path] = []
    act_durations: list[float] = []
    used_engine = "gemini-tts"
    used_voice = ""

    for i, act in enumerate(acts):
        if i > 0 and not prefer_edge:
            time.sleep(1.8)
        txt = apply_pron_dict(str(act.get("spoken") or act.get("text") or act.get("display") or ""), pdict)
        mood = str(act.get("mood") or "story")
        style = styles.get(mood, styles["story"])
        raw_p = out_wav.parent / f"_act_{i}_raw.wav"
        pol_p = out_wav.parent / f"act_{i:02d}_pol.wav"

        ok = False
        if not prefer_edge:
            ok, tag = _call_gemini_single(txt, lang, voice, style, raw_p)
            if ok:
                used_voice = tag
        if not ok:
            used_engine = "edge-tts"
            ev, erate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
            used_voice = f"{ev}({erate})"
            tmp_mp3 = out_wav.parent / f"_act_{i}.edge.mp3"
            asyncio.run(_edge_tts_synth(txt, ev, erate, tmp_mp3))
            raw_p = tmp_mp3

        pad_tail = 0.45 if i == len(acts) - 1 else 0.08
        _polish_act_wav(raw_p, pol_p, lang, pad_tail=pad_tail)
        raw_p.unlink(missing_ok=True)
        act_wavs.append(pol_p)
        act_durations.append(round(get_audio_duration(pol_p), 3))

    if len(act_wavs) == 1:
        shutil.copyfile(act_wavs[0], out_wav)
    else:
        concat_txt = out_wav.parent / "_acts_concat.txt"
        concat_txt.write_text(chr(10).join(f"file '{p.resolve().as_posix()}'" for p in act_wavs), encoding="utf-8")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", "-ar", "48000", str(out_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        concat_txt.unlink(missing_ok=True)

    return {
        "engine": used_engine,
        "voice": used_voice,
        "act_durations": act_durations,
        "act_wavs": [str(p) for p in act_wavs],
        "total_duration_s": round(sum(act_durations), 3),
    }
