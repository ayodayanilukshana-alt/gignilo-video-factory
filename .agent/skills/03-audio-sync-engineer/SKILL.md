---
name: audio-sync-engineer
description: Generate consistent single-voice narration via ONE continuous Gemini 3.8 Flash TTS call (eliminating 429 rate-limit fallbacks), snap beat boundaries with FFmpeg silencedetect, align word timestamps, and master final audio to -14 LUFS with ducked music & SFX.
---

# Audio & Sync Engineer Skill

## Rules
1. **Single Continuous Gemini TTS Call:** Synthesize ALL 6 beats joined by `\n\n` in **ONE single API call** (`Orus` SI / `Puck` HI / `Charon` EN, `temperature: 0.58`) with 6s/12s/18s backoff across `gemini-3.8-flash-tts` -> `gemini-3.8-flash-lite-tts` -> `gemini-3.1-flash-tts-preview`. Never make 6 separate per-beat Gemini requests (avoids 429 RPM throttling). Fall back to a single continuous `edge-tts` call ONLY if all Gemini models fail (logging `WARNING: FALLBACK_TO_EDGE_TTS`).
2. **Acoustic Pause-Snapped Beat Boundaries:** Measure the polished continuous WAV (`atempo=1.06` SI/HI, `1.04` EN, `520ms` ending pad) with `ffprobe` and snap `beatBounds` strictly to FFmpeg `silencedetect` pauses + spoken syllable weights — zero cumulative drift!
3. **Phonetic Pronunciation & Clause Sync:** Lock Sinhala phonetic mappings (`GIGNILO` -> `ගිග් නීලෝ`, `@GigniloBot` -> `ගිග් නීලෝ බොට්`, `SWIFT`, `hackers`, `scam`, `remote`, `Telegram`, `WhatsApp`) and run `silencedetect` + spoken syllable weighting (`2016`, `$20M`, `98%`, `@GigniloBot`) for exact `SafeCaptionBar` word timestamps.
4. **Broadcast Mix (`-14 LUFS`):** Highpass 80Hz + subtle presence EQ + voice compression + sidechain-ducked 118 BPM editorial groove (`-14.5dB`) + restrained cut SFX (`boom`, `whoosh`, `pop`, `click`) + 2-pass linear loudnorm (`I=-14, TP=-1.0`).
