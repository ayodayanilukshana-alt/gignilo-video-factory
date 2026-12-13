---
name: visual-qc-healer
description: Compile-check ActiveEpisode.tsx with TypeScript, render 6 keyframe stills into a contact sheet, run Vision QC for clipping/overlap/glyph/semantic flaws, and auto-patch TSX before final render.
---

# Visual QC & Self-Healing Skill

## Mandatory Gate Before Rendering Full MP4
1. **TypeScript Compile Gate:** Run `npx tsc --noEmit` in `engine/`. If ANY error appears, patch `engine/src/episodes/ActiveEpisode.tsx` immediately (up to 3 passes).
2. **6-Frame Still Preview:** Render 6 evenly distributed frames (Hook, Context, Escalation, Twist, Bridge, CTA) using `npx remotion still src/index.ts ActiveEpisode ...` and stitch into a 3×2 numbered `preview_sheet.jpg`.
3. **Visual Defect Audit:** Inspect `preview_sheet.jpg` with Vision QC checking:
   - `text_clipped`: Is ANY word cut off on the left, right, top, or bottom edge (including inside the caption bar)?
   - `text_overlap`: Does ANY card, badge, or graphic collide with another text element or the caption bar?
   - `sinhala_glyph_broken`: Are there any tofu boxes (`▯`) or broken vowel signs?
   - `semantic_error`: Does any ✓/✕ or graphic contradict the narration?
   - `boring_or_empty`: Are frames visually rich, tactile, and alive (matching `video_2.mp4` craft)?
4. **Self-Heal:** If `score < 82` or ANY critical defect is true, feed the exact defect list back to the Motion Graphics Coder to patch `ActiveEpisode.tsx` and re-verify!
