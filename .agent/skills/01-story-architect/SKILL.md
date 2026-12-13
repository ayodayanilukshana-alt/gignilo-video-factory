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

## 7 Visual Style Archetypes (Atomic 7-Day Cooldown via `reference_styles` — NEVER Repeat Same Look!)
1. `tactile_editorial` — Warm paper grid (`#F1EFEA`) + tilted hard-offset lime (`#D4FF00`) / crimson (`#E11D48`) sticker cards + 50/50 vertical splits + viewfinder brackets.
2. `cinema_documentary` — Deep obsidian (`#080C14`) + full-bleed dark-graded moving HD B-roll + frosted glass dossiers + warm amber gold (`#F59E0B`) accents (no hard cartoon borders).
3. `swiss_kinetic` — Ultra-crisp Pure White ↔ Pitch Black instant flips + oversized bold Swiss typography + electric cyan/teal (`#06B6D4`) spotlight circles.
4. `archival_dossier` — Warm vintage parchment (`#EFE9DC`) + torn-edge paper strips + sweeping red scanner line + archival photo frames + classic serif display contrast.
5. `dark_tech_3d` — Matte charcoal (`#0A0D12`) + 3D perspective-tilted UI cards + glowing emerald (`#10B981`) / cobalt (`#3B82F6`) neon pills + caution tape stripes.
6. `cursor_blueprint` — Crisp architectural dot-grid (`#F4F4F2`) + sculpted glossy dark corner shapes + dashed selection bounding boxes + animated Mac mouse cursor clicks.
7. `royal_collage` — Deep royal violet (`#2E1065`) & clean white + geometric starburst corners + 2×2 rounded media mosaic + vibrant electric lime (`#A3E635`).

## Job Filtering Rules
- Only feature a job from `mirror_jobs` if:
  1. Company name is a real named company (NEVER "Direct Employer", "Unknown", or blank).
  2. Region-safe for the target audience (block US-only, UK-only, Canada-only, EU-only, Australia/NZ-only for `lk` and `in`).
  3. Theme fits the story logically (otherwise keep the focus purely on GIGNILO's free Telegram/WhatsApp channels + `@GigniloBot` Scam Check!).
