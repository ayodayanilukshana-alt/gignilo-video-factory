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


def ensure_builtin_music_and_sfx(cache_dir: Path) -> tuple[Path, Path, Path]:
    """Generates clean royalty-free editorial pulse bed + crisp whoosh + subtle pop SFX."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    music_wav = cache_dir / "editorial_bed.wav"
    whoosh_wav = cache_dir / "whoosh.wav"
    pop_wav = cache_dir / "pop.wav"

    if not music_wav.exists():
        sr, sec = 24000, 24
        total = sr * sec
        # Modern Vox/documentary plucked pulse + warm bass
        chords = [110.0, 110.0, 87.31, 98.0]
        arp = [220.0, 261.63, 329.63, 392.0, 220.0, 329.63, 293.66, 261.63]
        bpm = 110.0
        step = 60.0 / bpm / 2.0
        out = []
        for i in range(total):
            t = i / sr
            st_idx = int(t / step)
            st_t = (t % step) / step
            bar = (st_idx // 8) % len(chords)
            root = chords[bar]
            note = arp[st_idx % len(arp)]
            pluck = math.sin(2 * math.pi * note * t) * math.exp(-st_t * 7.0) * 0.16
            bass = (math.sin(2 * math.pi * root * t) * 0.30 + math.sin(2 * math.pi * root * 2 * t) * 0.10) * (0.6 + 0.4 * math.exp(-((t % (step * 2)) / (step * 2)) * 4.5))
            fade = min(1.0, t / 0.5, (sec - t) / 0.5)
            out.append((pluck + bass) * 0.48 * fade)
        _write_mono_wav(music_wav, out, sr)

    if not whoosh_wav.exists():
        random.seed(11)
        sr, n = 48000, int(48000 * 0.24)
        lp = 0.0
        out = []
        for i in range(n):
            t = i / n
            env = math.sin(math.pi * t) ** 1.6
            lp += (0.05 + 0.34 * math.sin(math.pi * t)) * (random.uniform(-1.0, 1.0) - lp)
            tone = 0.12 * math.sin(2 * math.pi * (160 + 520 * t) * (i / sr))
            out.append((lp * 0.85 + tone) * env * 0.48)
        _write_mono_wav(whoosh_wav, out, sr)

    if not pop_wav.exists():
        sr, n = 48000, int(48000 * 0.11)
        ph = 0.0
        out = []
        for i in range(n):
            t = i / n
            ph += 2 * math.pi * (380 + 680 * (1 - (1 - t) ** 2)) / sr
            env = math.exp(-t * 14.0) * math.sin(min(1.0, t * 25.0) * math.pi / 2)
            out.append(math.sin(ph) * env * 0.50)
        _write_mono_wav(pop_wav, out, sr)

    return music_wav, whoosh_wav, pop_wav


def _build_sfx_track(cut_events: list[tuple[float, str]], total_dur: float, whoosh_wav: Path, pop_wav: Path, out_sfx: Path) -> Path:
    """Places restrained transition SFX at exact scene cut timestamps (pure Python PCM mix, ultra-fast)."""
    sr = 48000
    total_samples = max(sr, int(math.ceil(total_dur * sr)))
    mix = [0.0] * total_samples

    def load_pcm(p: Path) -> list[float]:
        with wave.open(str(p), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            vals = struct.unpack(f"<{len(raw)//2}h", raw)
            return [v / 32767.0 for v in vals]

    w_pcm = load_pcm(whoosh_wav)
    p_pcm = load_pcm(pop_wav)

    for ts, kind in cut_events:
        if ts <= 0.15 or ts >= total_dur - 0.5:
            continue
        src = p_pcm if kind == "pop" else w_pcm
        gain = 0.36 if kind == "pop" else 0.30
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
    """Voice cleanup + sidechain-ducked editorial music + scene-synced SFX + 2-pass -14 LUFS + H.264 copy mux."""
    work_dir.mkdir(parents=True, exist_ok=True)
    default_music, whoosh_wav, pop_wav = ensure_builtin_music_and_sfx(work_dir)
    bed = music_path if (music_path and music_path.exists()) else default_music

    vid_dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(silent_mp4)],
            text=True,
        ).strip()
    )
    dur = max(5.0, vid_dur)
    fade_st = max(0.5, dur - 2.2)

    sfx_wav = _build_sfx_track(cut_events or [], dur, whoosh_wav, pop_wav, work_dir / "sfx_track.wav")
    mix_wav = work_dir / "mix.wav"
    final_wav = work_dir / "final.wav"

    # Pad voice cleanly to full video duration so final words NEVER cut off; gentle noise gate softens breaths
    fc = (
        f"[0:a]apad=whole_dur={dur:.2f},highpass=f=75,"
        f"acompressor=threshold=-18dB:ratio=3:attack=5:release=90,asplit=2[v1][v2];"
        f"[1:a]volume=-17dB,atrim=0:{dur:.2f},afade=t=out:st={fade_st:.2f}:d=2.2[m];"
        f"[m][v1]sidechaincompress=threshold=0.035:ratio=7:attack=15:release=280[md];"
        f"[2:a]volume=-10dB,atrim=0:{dur:.2f}[sx];"
        f"[v2][md][sx]amix=inputs=3:normalize=0,alimiter=limit=0.89[mix]"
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
