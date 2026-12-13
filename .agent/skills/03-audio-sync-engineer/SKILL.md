---
name: audio-sync-engineer
description: Generate consistent single-voice beat-level narration (Gemini 3.8 Flash TTS with strict single-engine lock), measure exact beat durations, align word timestamps, and master final audio to -14 LUFS with ducked music & SFX.
---

# Audio & Sync Engineer Skill

## Rules
1. **Strict Single-Voice Lock:** Never mix Gemini TTS and edge-tts inside the same video. Synthesize all 6 beats with ONE consistent voice (`Orus` SI / `Puck` HI / `Charon` EN) with 4.2s spacing + 3 retries; if Gemini fails on any beat, synthesize ALL 6 beats cleanly with one edge-tts voice.
2. **Exact Ground-Truth Beat Boundaries:** Measure every polished beat WAV (`150ms` inter-beat gap, `480ms` ending pad) using `ffprobe`. Shot timings lock strictly inside each beat's `[start_s, end_s]` window — zero cumulative drift!
3. **Acoustic Clause Sync:** Inside each short 6–12s beat WAV, run FFmpeg `silencedetect` + spoken syllable weighting (`2016`, `98%`, `@GigniloBot` expanded accurately) to emit exact word timestamps for `SafeCaptionBar`.
4. **Broadcast Mix (`-14 LUFS`):** Highpass 80Hz + subtle presence EQ + voice compression + sidechain-ducked 118 BPM editorial groove (`-15dB`) + restrained cut SFX (`boom`, `whoosh`, `pop`, `click`) + 2-pass linear loudnorm (`I=-14, TP=-1.0`).
