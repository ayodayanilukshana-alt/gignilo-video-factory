"""
Phase 2 — Mixed-Media Senior Art Director (Storyboard Compiler V5).
Plans 14–16 deliberate, cohesive Mixed-Media scenes combining:
  - Framed real documentary photos & short HD video clips (NEVER raw full-bleed wallpaper!)
  - Bespoke 2D vector editorial art (fiber cross-sections, maps, animated arrows, charts)
  - ONE unified Art Direction color world per video (so it looks human-directed, NEVER automated!)
"""
import json
import logging
from factory.llm import RelayRouter

log = logging.getLogger("vf.director")

VALID_SCENE_TYPES = {
    "mm-hero-frame",       # Oversized display headline + large framed HD video/photo window + animated 2D callout arrow!
    "mm-editorial-cutout", # Tilted documentary newspaper/magazine cutout photo + yellow highlighter sweep + red marker circle!
    "mm-split-compare",    # Two crisp framed media/art cards (Myth vs Reality / Before vs Now) with animated 2D connector!
    "mm-2d-art-feature",   # Large bespoke 2D vector art showcase ("subsea_cable" | "satellite_vs_ocean" | "global_fiber_map" | "scam_shield_art") + bold stat!
    "mm-stat-card",        # High-craft framed documentary photo/video top + massive rolling telemetry stat & progress bar bottom!
    "mm-timeline-ios",     # Sleek Apple/iOS vertical 3-node glowing timeline card!
    "mm-domain-forensic",  # Crisp Safari browser scam vs official domain compare with animated red strike-through!
    "mm-phone-telegram",   # 3D angled iPhone with crisp Unicode Telegram job card + blue chat bubble!
    "mm-channels-hub",     # GIGNILO Free Telegram Channels + @GigniloBot explainer hub!
    "mm-search-cta",       # Cohesive closing CTA with floating G badges + animated glass Search Bar!
}

DIRECTOR_SYSTEM = """You are an elite Vox / Johnny Harris / After Effects Senior Art Director creating a cohesive, human-crafted 9:16 vertical reel (14 to 16 deliberate scenes).

CRITICAL HUMAN-EDITOR RULES:
1. NEVER make empty text-only boxes! Almost every story scene MUST pair bold concise typography (3–8 words) with EITHER a curated real documentary photo/video inside a sleek frame (`media_query` + `media_kind`: "video"|"photo"|"wiki") OR a bespoke 2D animated vector art piece (`art_id`).
2. ONE UNIFIED COLOR WORLD: Only alternate between `mode: "light"` and `mode: "dark"` inside the video's single Style DNA — never chaotic rainbow backgrounds!
3. Choose ONLY from these 10 mixed-media scene types (NEVER repeat the same type twice in a row):
   - "mm-hero-frame": Bold headline + large framed live video/photo card + animated 2D pointer badge. Fields: mode, kicker, headline, highlight, media_query, media_kind ("video"|"photo"), frame_badge, subtext.
   - "mm-editorial-cutout": Documentary photo cutout + torn highlight strip + hand-drawn red marker circle. Fields: mode, kicker, headline, highlight, media_query, media_kind ("photo"|"wiki"), source_credit.
   - "mm-split-compare": Two framed visual windows (Top Myth/Old vs Bottom Reality/New) with animated VS arrow. Fields: mode, headline, top_label, top_text, media_query, bottom_label, bottom_text, media_query_2.
   - "mm-2d-art-feature": Bespoke multi-layered 2D animated vector illustration + giant stat/headline. Fields: mode, art_id ("subsea_cable"|"satellite_vs_ocean"|"global_fiber_map"|"scam_shield_art"), kicker, headline, stat_value, subtext.
   - "mm-stat-card": Framed live media top + huge rolling stat + animated bar chart bottom. Fields: mode, kicker, headline, stat_value, stat_label, media_query, media_kind, bars (optional 2-item array).
   - "mm-timeline-ios": Clean iOS 3-step glowing node timeline. Fields: mode, kicker, headline, steps (3 items of {"title","sub"}).
   - "mm-domain-forensic": Safari URL scam vs legit comparison. Fields: mode, kicker, headline, bad_url, bad_note, good_url, good_note.
   - "mm-phone-telegram": 3D angled smartphone with live GIGNILO job card + chat bubble. Fields: mode, notif_app, notif_badge, notif_title, notif_body, bubble_text.
   - "mm-channels-hub": GIGNILO Telegram Channels + @GigniloBot explainer (scene N-1). Fields: mode, kicker, headline, channels (3 items of {"icon":"lk"|"in"|"globe"|"bot"|"shield","name","desc","tag"}).
   - "mm-search-cta": Closing CTA with animated search pill (final scene). Fields: kicker, headline, search_query, cta_sub.
4. Keep `media_query` super concrete & visual in English (e.g., "cargo ship ocean storm", "stock market board red", "undersea fiber optic cable", "laptop workspace desk").
5. Tag every scene with `"act"` matching the exact act index (`0`, `1`, `2`, ...). ZERO raw Unicode flag emojis!

RETURN ONLY VALID JSON:
{"scenes": [ { "id": "s01", "act": 0, "type": "...", "mode": "light|dark", "font_mood": "impact|editorial|modern", "transition": "whip-left|whip-up|zoom-punch|diagonal-wipe", "sfx": "boom|whoosh|pop|click", "weight": 1.0, ... } ]}
"""


def build_ae_storyboard(
    router: RelayRouter,
    script: dict,
    dna: dict,
    jobs: list[dict],
    *,
    lang: str,
    region: str,
) -> list[dict]:
    acts = script.get("acts") or []
    acts_txt = "\n".join(f"ACT {i} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts))
    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | ART DIRECTION: {dna.get('name')}\n"
        f"SOURCE: {script.get('source_title', '')} ({script.get('source_host', '')})\n\n"
        f"{acts_txt}\n\n"
        f"REAL REGION-SAFE JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        "Generate 14–16 high-craft, cohesive Mixed-Media scenes (framed real photos/videos + 2D vector art) "
        "matching every Act cleanly. Final act MUST include real job(s) on `mm-phone-telegram`, `mm-channels-hub`, and end on `mm-search-cta`."
    )
    res = router.complete_messages(
        "storyboard",
        [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": user_prompt}],
        expect_json=True,
        temperature=0.4,
        use_cache=True,
    )
    raw_scenes = (res.get("json") or {}).get("scenes") or []
    cleaned: list[dict] = []
    prev_t = ""
    max_act = max(0, len(acts) - 1)
    for i, sc in enumerate(raw_scenes[:20]):
        st = str(sc.get("type") or "mm-hero-frame")
        if st not in VALID_SCENE_TYPES:
            st = "mm-hero-frame"
        if st == prev_t and st not in ("mm-channels-hub", "mm-search-cta"):
            st = "mm-editorial-cutout" if st != "mm-editorial-cutout" else "mm-stat-card"
        prev_t = st
        sc["id"] = f"s{i+1:02d}"
        sc["type"] = st
        sc["act"] = max(0, min(max_act, int(sc.get("act", 1))))
        sc["weight"] = max(0.7, min(2.2, float(sc.get("weight", 1.0))))
        cleaned.append(sc)
    if len(cleaned) < 8:
        raise RuntimeError(f"Director generated too few scenes ({len(cleaned)})")
    return cleaned
