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
   - Mix **5 distinct visual modalities** across **16–22 fast-paced cuts** (**NO shot sits still longer than ~2.6 seconds** — 1.2–1.8s in Hook, 2.0–2.6s max in Body!):
     1. **Real Moving HD Video & Archival Photos** via `<FullBleedBroll>` cutaways (between tactile cards!) and `<FramedMedia>` (Ken Burns push-in inside `<TactileCard theme={theme}>`).
     2. **Style-Native UI & Editorial Cards:** `<TactileCard theme={theme}>`, `<StickerSlam>`, `<BrowserCard>`, `<TelegramCard focusStep={1|2}>`, `<GlassDossier>` (`cinema_documentary`), `<ArchivalCutout>` (`archival_dossier`), `<CursorHighlight>` (`cursor_blueprint`), `<CautionTapeBanner>` (`dark_tech_3d`), and `<MosaicGrid>` (`royal_collage`).
     3. **50/50 High-Impact Split-Color Transitions** via `<SplitImpactBg>` + crisp transitions (`whip-left`, `whip-right`, `whip-up`, `zoom-punch`, `flash`, `hard`).
     4. **Custom Story-Specific 2D Animated SVG Art** (ONLY when visually explaining a concrete concept from THIS story — NEVER generic concentric radar rings!).
     5. **Kinetic Typography Slams** via `<KineticWords>` with live sweeping highlight marker bars.
2. **ZERO OVERFLOW / ZERO CLIPPING LAW:**
   - Canvas is `1080x1920`. Keep all foreground content inside `padding: "140px 56px 260px"`.
   - NEVER use `whiteSpace: "nowrap"` on multi-word headlines or captions.
   - ALWAYS render `<SafeCaptionBar words={EPISODE_WORDS} lang={EPISODE_LANG} accent={theme.accent} />` ONLY at the root level (it is pre-engineered with `flexWrap: "wrap"`, `left: 52, right: 52`, `maxWidth: "100%"`, `fontSize: 42`, and ZERO horizontal clipping!).
   - Keep `fontWeight: 600` or `700` and `letterSpacing: 0` on all Sinhala text (`Noto Sans Sinhala`).
3. **LIVING MOTION IN EVERY SHOT (Never Frozen Slides!):**
   - Wrap every shot's content in `<CameraDrift seed={i}>` for continuous 1.00→1.055 push-in/pull-out + micro-parallax.
   - Use staggered internal animations (`TelegramCard` step highlights, `KineticWords` spring reveal, live highlight marker sweeps, `SwiftRouteDiagram` path drawing).
   - Adapt background, border personality, and accent colors natively to the active `styleId` out of the 7 Style Archetypes.
4. **EXACT TIMELINE LOCK:**
   - Read exact `start_s` and `end_s` for every beat from `EPISODE_TIMELINE`. Never let a beat's scenes exceed its `[start_s, end_s]` window!
