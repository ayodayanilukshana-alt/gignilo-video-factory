import json
import math
from pathlib import Path
import random
import re
import struct
import subprocess
import wave


def ensure_builtin_music_and_sfx(cache_dir: Path) -> tuple[Path, Path]:
    """Generates a clean, royalty-free editorial ambient loop + subtle whoosh SFX if none supplied."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    music_wav = cache_dir / "editorial_bed.wav"
    whoosh_wav = cache_dir / "whoosh.wav"

    if not music_wav.exists():
        sr, sec = 24000, 20
        total = sr * sec
        chords = [110.0, 110.0, 98.0, 87.31]
        bpm = 104.0
        beat = 60.0 / bpm
        frames = bytearray()
        for i in range(total):
            t = i / sr
            bar = int(t / (beat * 4)) % len(chords)
            r = chords[bar]
            bt = (t % beat) / beat
            pulse = 0.65 + 0.35 * math.exp(-bt * 5.0)
            s = (
                math.sin(2 * math.pi * r * t) * 0.32
                + math.sin(2 * math.pi * r * 1.5 * t) * 0.16
                + math.sin(2 * math.pi * r * 2.0 * t) * 0.12
            ) * pulse * 0.45 * min(1.0, t / 0.5, (sec - t) / 0.5)
            frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)))
        with wave.open(str(music_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))

    if not whoosh_wav.exists():
        random.seed(7)
        sr, n = 48000, int(48000 * 0.24)
        lp = 0.0
        frames = bytearray()
        for i in range(n):
            t = i / n
            env = math.sin(math.pi * t) ** 1.6
            lp += (0.05 + 0.32 * math.sin(math.pi * t)) * (random.uniform(-1.0, 1.0) - lp)
            frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, lp * env * 0.5)) * 32767)))
        with wave.open(str(whoosh_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))

    return music_wav, whoosh_wav


def mix_and_mux(
    silent_mp4: Path,
    voice_wav: Path,
    out_mp4: Path,
    work_dir: Path,
    music_path: Path | None = None,
) -> dict:
    """Voice cleanup + sidechain-ducked background music + 2-pass -14 LUFS loudnorm + H.264 copy mux."""
    work_dir.mkdir(parents=True, exist_ok=True)
    default_music, _ = ensure_builtin_music_and_sfx(work_dir)
    bed = music_path if (music_path and music_path.exists()) else default_music

    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(voice_wav)],
        text=True,
    ).strip()
    dur = max(5.0, float(dur_str) + 1.2)
    fade_st = max(0.5, dur - 2.5)

    mix_wav = work_dir / "mix.wav"
    final_wav = work_dir / "final.wav"

    # Voice EQ/comp + sidechain ducking on music
    fc = (
        f"[0:a]highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,asplit=2[v1][v2];"
        f"[1:a]volume=-18dB,atrim=0:{dur:.2f},afade=t=out:st={fade_st:.2f}:d=2.5[m];"
        f"[m][v1]sidechaincompress=threshold=0.04:ratio=8:attack=15:release=300[md];"
        f"[v2][md]amix=inputs=2:normalize=0,alimiter=limit=0.89[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(voice_wav), "-stream_loop", "-1", "-i", str(bed), "-filter_complex", fc, "-map", "[mix]", "-ar", "48000", str(mix_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Pass 1: Measure loudness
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

    # Pass 2: Apply exact linear loudnorm
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mix_wav), "-af", ln_filter, "-ar", "48000", str(final_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Mux final audio with video (zero video re-encode!)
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
    return {"duration_s": round(dur, 2), "size_bytes": out_mp4.stat().st_size}
