---
name: story-architect
description: Select high-fascination grounded stories from Turso vf_source_facts, enforce per-language anti-repetition, select region-safe real jobs from mirror_jobs, and rotate across 7 distinct Visual Style Archetypes.
---

# Story Architect Skill

## Story Selection Rules
1. Never invent facts, people, dates, or numbers. Ground 100% in `vf_source_facts.extract`.
2. Rotate across high-value, entertaining pillars:
   - **Scam Anatomy (35%)**: Sri Lanka CERT, India I4C, FTC documented scams (high sends & saves).
   - **History Twists & Cyber Heists (25%)**: Bangladesh Bank $81M typo heist, Pixar Toy Story 2 deletion, Mars Climate Orbiter, Carolyn Davidson Nike Swoosh, Apollo 13, Diners Club.
   - **Tech & Science Wonders (20%)**: 2006 Undersea Cable Blackout, Wi-Fi black holes, GPS, Voyager 1, Point Nemo, Linux, Nvidia.
   - **Work, Money & Psychology (20%)**: SWIFT, Bretton Woods, Suez Canal Ever Given, Sunk Cost, Anchoring, Dunning-Kruger.
3. Same hero story MAY be localized across `si`, `hi`, and `en` (audiences don't overlap), but NEVER repeated within the same language (`topic_hash` includes `lang`).

## 7 Visual Style Archetypes (7-Day Cooldown — NEVER Repeat Same Look!)
1. `tactile_editorial` — Warm light paper grid + `#D4FF00` lime / `#E11D48` crimson offset-shadow tilted cards + 50/50 split slams + viewfinder brackets (Signature `video_2.mp4` style!).
2. `cinema_documentary` — Deep dark cinema grade (`#090D14`) + full-bleed moving HD B-roll + translucent glass dossiers + warm gold `#FACC15` highlights (Vox/Netflix style).
3. `swiss_kinetic` — High-contrast Pure White ↔ Pitch Black instant flips + giant ghost typography + teal `#14B8A6` spotlight halos.
4. `archival_dossier` — Warm vintage gallery paper (`#EFEBE2`) + tilted archival photo cutouts + torn yellow highlight strips + sweeping red laser / hand-drawn red marker ovals.
5. `dark_tech_3d` — Matte obsidian (`#070A10`) + 3D tilted smartphone/browser cards + glowing neon pills + electric blue step timelines + blurred yellow/black caution tape.
6. `cursor_blueprint` — Off-white dot-grid (`#F4F4F2`) + sculpted glossy dark blobs + dashed selection bounding boxes + animated Mac mouse cursor clicks.
7. `royal_collage` — Deep purple (`#3B0764`) & crisp white contrast + geometric corner starbursts + 2×2 rounded media mosaic + bold lime `#D4FF00` highlights.

## Job Filtering Rules
- Only feature a job from `mirror_jobs` if:
  1. Company name is a real named company (NEVER "Direct Employer", "Unknown", or blank).
  2. Region-safe for the target audience (block US-only, UK-only, Canada-only, EU-only, Australia/NZ-only for `lk` and `in`).
  3. Theme fits the story logically (otherwise keep the focus purely on GIGNILO's free Telegram/WhatsApp channels + `@GigniloBot` Scam Check!).
