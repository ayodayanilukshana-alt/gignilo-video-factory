---
name: motion-graphics-coder
description: Write bespoke, senior-editor-quality Remotion TSX episodes (engine/src/episodes/ActiveEpisode.tsx) matching video_2.mp4 tactile craft across 7 distinct visual styles — combining real videos/photos, custom 2D SVG art, fast cuts, and zero text overflow.
---

# Motion Graphics Coder Skill (The Anti-Slop Heart)

## Your Mandate
You are writing a **bespoke React/Remotion composition** in `engine/src/episodes/ActiveEpisode.tsx` tailored specifically to THIS story's script, timeline, media assets, and assigned Style Archetype (1 of 7).

## Visual Craft Checklist (How to Match & Beat `video_2.mp4`)
1. **Use `MotionKit` Building Blocks (`../kit/MotionKit`):**
   - Wrap the episode in `<StageShell styleId={STYLE_ID} topRight="..." bottomLeft="..." footer="Pay & eligibility vary • Never pay to apply" showFooterFromSec={...}>`
   - Wrap every shot in `<Sequence from={startFrame} durationInFrames={durFrames + 8}>` (8-frame overlap eliminates black flashes!) and `<CutTransition type="whip-left"|"whip-right"|"whip-up"|"zoom-punch"|"flash"|"hard">`.
   - Mix **5 distinct visual modalities** across 12–16 fast-paced shots (1.4–2.2s in Hook, 2.5–4.5s in Body):
     1. **Real Moving HD Video & Archival Photos** via `<FullBleedBroll>` (dramatic cinema beats) and `<FramedMedia>` (inside `<TactileCard>` with bold offset shadows!).
     2. **Tactile Offset-Shadow & Style-Specific Cards:** Use `<TactileCard tilt={-1.5}>`, `<StickerSlam>`, `<BrowserCard>`, `<TelegramCard>`, `<GlassDossier>` (`cinema_documentary`), `<ArchivalCutout>` (`archival_dossier`), `<CursorHighlight>` (`cursor_blueprint`), `<CautionTapeBanner>` (`dark_tech_3d`), and `<MosaicGrid>` (`royal_collage`).
     3. **50/50 High-Impact Split-Color Transitions** via `<SplitImpact>` (bold vertical color split like `video_2.mp4` 00:20 & 00:28!).
     4. **Custom Story-Specific 2D Animated SVG Art** (ONLY when it visually explains a concrete concept from THIS story — e.g., animated wire transfer route `Dhaka -> NY -> Manila -> Colombo`, animated QR scan line, animated magnifying glass highlighting `"Fandation"`, animated timeline spine, or animated bar comparison — NEVER generic concentric radar rings!).
     5. **Kinetic Typography Slams** via `<KineticWords>` with sweeping highlight marker bars.
2. **ZERO OVERFLOW / ZERO CLIPPING LAW:**
   - Canvas is `1080x1920`. Keep all foreground content inside `padding: "140px 56px 260px"`.
   - NEVER use `whiteSpace: "nowrap"` on multi-word headlines or captions.
   - ALWAYS render `<SafeCaptionBar words={EPISODE_WORDS} lang={EPISODE_LANG} accent={theme.accent} />` ONLY at the root level (it is pre-engineered with `flexWrap: "wrap"`, `left: 54, right: 54`, `maxWidth: 972`, `fontSize: 42`, and ZERO horizontal clipping!).
   - Keep `fontWeight: 600` or `700` and `letterSpacing: 0` on all Sinhala text (`Noto Sans Sinhala`).
3. **FAST, ALIVE MOTION (Never Static Slides!):**
   - Alternate light/dark/accent moods cleanly within the active Style Archetype's palette.
   - Every shot must have active entrance physics (`spring` overshoot) AND subtle continuous camera motion (1.00→1.06 Ken Burns or micro parallax) so nothing freezes dead on screen.
4. **EXACT TIMELINE LOCK:**
   - Read exact `start_s` and `end_s` for every beat from `EPISODE_TIMELINE`. Never let a beat's scenes exceed its `[start_s, end_s]` window!
