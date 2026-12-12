import json
import math
from pathlib import Path
import random
import re
import struct
import subprocess
import wave


def _write_mono_wav(path: Path, samples: list[float], sr: int) -> None:
    frames = bytearray()
    for s in samples:
        frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))


def ensure_cinema_audio_kit(cache_dir: Path) -> dict[str, Path]:
    """
    Generates a genuine 118 BPM Modern Documentary Beat (kick, rimshot, 16th hi-hat,
    warm minor-7th Rhodes chords, sub-bass) + 4 crisp cinema SFX (boom, whoosh, pop, click).
    100% copyright-free!
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "music": cache_dir / "doc_rhythm_beat_118.wav",
        "boom": cache_dir / "sfx_boom.wav",
        "whoosh": cache_dir / "sfx_whoosh.wav",
        "pop": cache_dir / "sfx_pop.wav",
        "click": cache_dir / "sfx_click.wav",
    }

    if not paths["music"].exists():
        random.seed(118)
        sr = 24000
        bpm = 118.0
        beat_s = 60.0 / bpm
        bar_s = beat_s * 4.0
        bars = 8
        total_s = bar_s * bars
        total_n = int(total_s * sr)
        # Warm moody Am7 -> Fmaj7 -> Dm7 -> Em7 chord progression
        chords = [
            (110.0, [220.0, 261.63, 329.63, 392.00]),
            (110.0, [220.0, 261.63, 329.63, 392.00]),
            (87.31, [174.61, 220.00, 261.63, 329.63]),
            (87.31, [174.61, 220.00, 261.63, 329.63]),
            (73.42, [146.83, 174.61, 220.00, 261.63]),
            (73.42, [146.83, 174.61, 220.00, 261.63]),
            (82.41, [164.81, 196.00, 246.94, 293.66]),
            (98.00, [196.00, 246.94, 293.66, 392.00]),
        ]
        step16 = beat_s / 4.0
        out = []
        lp_hat = 0.0
        for i in range(total_n):
            t = i / sr
            bar_idx = min(bars - 1, int(t / bar_s))
            bar_t = t - bar_idx * bar_s
            root, tones = chords[bar_idx]

            # 16th-note grid index inside the bar (0..15)
            s16_idx = int(bar_t / step16) % 16
            s16_t = bar_t - s16_idx * step16

            # 1) Punchy deep kick on steps 0, 6, 10 (modern documentary syncopation!)
            kick = 0.0
            if s16_idx in (0, 6, 10):
                kf = 125.0 * math.exp(-s16_t * 34.0) + 42.0
                kick = math.sin(2 * math.pi * kf * s16_t) * math.exp(-s16_t * 16.0) * 0.44

            # 2) Crisp muted snare / rimshot on beats 2 & 4 (steps 4, 12)
            snare = 0.0
            if s16_idx in (4, 12):
                nz = random.uniform(-1.0, 1.0)
                body = math.sin(2 * math.pi * 210 * s16_t) * math.exp(-s16_t * 36.0)
                snare = (nz * math.exp(-s16_t * 42.0) * 0.24 + body * 0.20)

            # 3) Subtle rhythmic 16th shaker / closed hi-hat (gives forward momentum!)
            nz_h = random.uniform(-1.0, 1.0)
            lp_hat += 0.55 * (nz_h - lp_hat)
            accent_h = 0.085 if s16_idx % 2 == 0 else 0.045
            hat = (nz_h - lp_hat) * math.exp(-s16_t * 70.0) * accent_h

            # 4) Warm Rhodes electric piano chord swell on bar start + offbeat
            chord_env = math.exp(-bar_t * 0.9) * (0.7 + 0.3 * math.sin(2 * math.pi * (bar_t / beat_s)))
            pad = sum(math.sin(2 * math.pi * f * t) for f in tones) * 0.062 * chord_env
            sub = math.sin(2 * math.pi * root * t) * 0.16

            # Smooth loop fade
            fade = min(1.0, t / 0.15, (total_s - t) / 0.15)
            out.append((kick + snare + hat + pad + sub) * 0.72 * fade)
        _write_mono_wav(paths["music"], out, sr)

    if not paths["boom"].exists():
        random.seed(9)
        sr, n = 48000, int(48000 * 0.62)
        ph = 0.0
        out = []
        for i in range(n):
            t = i / sr
            f = 105.0 * math.exp(-t * 5.0) + 34.0
            ph += 2 * math.pi * f / sr
            sub = math.sin(ph) * math.exp(-t * 4.4)
            punch = math.sin(2 * math.pi * 175 * t) * math.exp(-t * 28.0) * 0.4
            air = random.uniform(-1.0, 1.0) * math.exp(-t * 16.0) * 0.22
            out.append((sub * 0.85 + punch + air) * 0.80)
        _write_mono_wav(paths["boom"], out, sr)

    if not paths["whoosh"].exists():
        random.seed(11)
        sr, n = 48000, int(48000 * 0.19)
        lp = 0.0
        out = []
        for i in range(n):
            t = i / n
            env = math.sin(math.pi * t) ** 1.6
            lp += (0.06 + 0.38 * math.sin(math.pi * t)) * (random.uniform(-1.0, 1.0) - lp)
            tone = 0.10 * math.sin(2 * math.pi * (190 + 580 * t) * (i / sr))
            out.append((lp * 0.85 + tone) * env * 0.44)
        _write_mono_wav(paths["whoosh"], out, sr)

    if not paths["pop"].exists():
        sr, n = 48000, int(48000 * 0.095)
        ph = 0.0
        out = []
        for i in range(n):
            t = i / n
            ph += 2 * math.pi * (420 + 720 * (1 - (1 - t) ** 2)) / sr
            env = math.exp(-t * 15.0) * math.sin(min(1.0, t * 25.0) * math.pi / 2)
            out.append(math.sin(ph) * env * 0.48)
        _write_mono_wav(paths["pop"], out, sr)

    if not paths["click"].exists():
        random.seed(23)
        sr, n = 48000, int(48000 * 0.05)
        out = []
        for i in range(n):
            t = i / sr
            c = math.sin(2 * math.pi * 2100 * t) * math.exp(-t * 98.0) * 0.55
            thud = random.uniform(-1.0, 1.0) * math.exp(-t * 115.0) * 0.45
            out.append((c + thud) * 0.72)
        _write_mono_wav(paths["click"], out, sr)

    return paths


def _build_sfx_track(cut_events: list[tuple[float, str]], total_dur: float, kit: dict[str, Path], out_sfx: Path) -> Path:
    sr = 48000
    total_samples = max(sr, int(math.ceil(total_dur * sr)))
    mix = [0.0] * total_samples

    def load_pcm(p: Path) -> list[float]:
        with wave.open(str(p), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            vals = struct.unpack(f"<{len(raw)//2}h", raw)
            return [v / 32767.0 for v in vals]

    banks = {
        "boom": (load_pcm(kit["boom"]), 0.48),
        "whoosh": (load_pcm(kit["whoosh"]), 0.28),
        "pop": (load_pcm(kit["pop"]), 0.34),
        "click": (load_pcm(kit["click"]), 0.36),
    }
    for ts, kind in cut_events:
        if ts < 0.0 or ts >= total_dur - 0.35:
            continue
        src, gain = banks.get(kind, banks["whoosh"])
        start_i = int(ts * sr)
        for j, smp in enumerate(src):
            idx = start_i + j
            if idx < total_samples:
                mix[idx] += smp * gain

    _write_mono_wav(out_sfx, mix, sr)
    return out_sfx


def mix_and_mux(
    silent_mp4: Path,
    voice_wav: Path,
    out_mp4: Path,
    work_dir: Path,
    music_path: Path | None = None,
    cut_events: list[tuple[float, str]] | None = None,
) -> dict:
    work_dir.mkdir(parents=True, exist_ok=True)
    kit = ensure_cinema_audio_kit(work_dir)
    bed = music_path if (music_path and music_path.exists()) else kit["music"]

    vid_dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(silent_mp4)],
            text=True,
        ).strip()
    )
    dur = max(5.0, vid_dur)
    fade_st = max(0.5, dur - 2.0)

    sfx_wav = _build_sfx_track(cut_events or [], dur, kit, work_dir / "sfx_track.wav")
    mix_wav = work_dir / "mix.wav"
    final_wav = work_dir / "final.wav"

    fc = (
        f"[0:a]apad=whole_dur={dur:.2f},highpass=f=80,"
        f"equalizer=f=3200:t=q:w=1.2:g=2.5,"
        f"acompressor=threshold=-17dB:ratio=3.2:attack=4:release=85,asplit=2[v1][v2];"
        f"[1:a]volume=-14.5dB,atrim=0:{dur:.2f},afade=t=out:st={fade_st:.2f}:d=2.0[m];"
        f"[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=12:release=240[md];"
        f"[2:a]volume=-8dB,atrim=0:{dur:.2f}[sx];"
        f"[v2][md][sx]amix=inputs=3:normalize=0,alimiter=limit=0.90[mix]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(voice_wav),
            "-stream_loop", "-1", "-i", str(bed),
            "-i", str(sfx_wav),
            "-filter_complex", fc, "-map", "[mix]", "-ar", "48000", str(mix_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    p1 = subprocess.run(
        ["ffmpeg", "-i", str(mix_wav), "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.S)
    if m:
        meas = json.loads(m.group(0))
        ln_filter = (
            f"loudnorm=I=-14:TP=-1.0:LRA=11:"
            f"measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
            f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:"
            f"offset={meas['target_offset']}:linear=true"
        )
    else:
        ln_filter = "loudnorm=I=-14:TP=-1.0:LRA=11"

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mix_wav), "-af", ln_filter, "-ar", "48000", str(final_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(silent_mp4), "-i", str(final_wav),
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return {"duration_s": round(dur, 2), "size_bytes": out_mp4.stat().st_size, "sfx_hits": len(cut_events or [])}
