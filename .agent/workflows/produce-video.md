---
description: Produce ONE broadcast-grade, bespoke GIGNILO short video end-to-end (Story -> Script -> Single Voice -> Real Media -> Bespoke TSX -> Visual QC Self-Heal -> Final MP4 + Release Upload)
---

# /produce-video Workflow

Follow these exact steps in order using our `.agent/skills/` instructions:

1. **Prepare Context (Skill 01):**
   Run `python -m factory.agent.tools fetch-brief --slot <tt_lk|yt_in|yt_gl|tt_gl> --style auto --out out/current_brief.json`
   Read `out/current_brief.json` (contains the grounded Wikipedia/CERT/FTC source extract, region-safe real jobs, selected Style Archetype out of 7, and genre/hook rules).

2. **Write & Lint Script (Skill 02):**
   Write a gripping 6-beat (48–68s) dual-track script following `.agent/skills/02-script-linguist/SKILL.md` and save to `out/current_script.json`.
   Verify with pre-TTS linter:
   `python -m factory.agent.tools lint-script --script out/current_script.json --lang <si|hi|en>`
   Fix any errors until exit code is 0.

3. **Synthesize Single-Voice Audio & Exact Timing (Skill 03):**
   Run `python -m factory.agent.tools build-audio --script out/current_script.json --lang <si|hi|en> --out-dir out/current_run`
   Read `out/current_run/timeline.json` to get exact measured beat start/end timestamps (`start_s`, `end_s`) and word timings.

4. **Curate Real Videos & Photos (Skill 04):**
   Plan 4–6 concrete visual queries tailored to the story (including `use_source_image: true` for Wikipedia lead photo when relevant) in `out/current_run/media_plan.json`, then run:
   `python -m factory.agent.tools fetch-media --plan out/current_run/media_plan.json --source-url "<url>" --topic "<title>" --out-dir engine/public/cache`
   Inspect `out/current_run/media_manifest.json` to see which real MP4 videos and JPG photos passed the Vision Relevance Gate.

5. **Code Bespoke Remotion Episode (Skill 05):**
   Read `.agent/skills/05-motion-graphics-coder/SKILL.md` carefully.
   Write a bespoke, senior-editor-quality React composition at `engine/src/episodes/ActiveEpisode.tsx` using `MotionKit` + custom story-specific 2D SVG/UI art + the downloaded real videos/photos + exact `timeline.json` beat boundaries + the chosen Style Archetype!

6. **Compile & Visual Self-Healing QC Loop (Skill 06):**
   - Run `cd engine && npx tsc --noEmit` — fix any TypeScript errors immediately.
   - Run `python -m factory.agent.tools preview-frames --props out/current_run/episode_props.json --out out/current_run/preview_sheet.jpg`
   - Visually inspect `out/current_run/preview_sheet.jpg`! Check every single frame for: text clipping/overflow, overlap, broken Sinhala glyphs, contrast, empty boring space, and semantic mistakes.
   - If ANY flaw exists, patch `engine/src/episodes/ActiveEpisode.tsx` and re-run preview-frames until 10/10!

7. **Final Render, -14 LUFS Audio Mix & Publish (Skill 07):**
   Run `python -m factory.agent.tools render-publish --brief out/current_brief.json --script out/current_script.json --run-dir out/current_run --fps 30`
   Confirm FFprobe QC passes, MP4 is uploaded to `gignilo-media` Releases, and social upload pack is saved to Turso `vf_posts`!
