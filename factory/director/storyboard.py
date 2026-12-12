"""
V6 Director's Cut Storyboard Compiler.
The AI explicitly directs:
  - `text_scale`: "massive" | "large" | "medium" (controls punchy screen-filling typography!)
  - `bg_word`: Giant semi-transparent watermark word drifting behind the motion graphics!
  - Exact scene variety across 12 After Effects primitives (NEVER repeating a type back-to-back!)
  - 100% locked to the 6 narrative beats (act 0..5) for razor-tight zero-drift sync!
"""
import json
import logging
from factory.llm import RelayRouter

log = logging.getLogger("vf.director")

VALID_SCENE_TYPES = {
    "dc-kinetic-slam",
    "dc-media-collage",
    "dc-giant-type",       # Massive word-slammed kinetic typography + giant drifting transparent watermark + spotlight halo!
    "dc-cinema-window",    # Oversized headline + framed HD Pixabay video clip + curved 2D arrow + transparent watermark!
    "dc-split-clash",      # High-contrast 50/50 split (Myth vs Reality / Before vs Now) with framed media & slam badge!
    "dc-red-circle",       # Editorial cutout card + animated hand-drawn red marker oval circling the twist/number!
    "dc-caution-slam",     # Dark 3D tilted warning card + depth-blurred sliding yellow/black caution tape!
    "dc-stat-slam",        # Massive 150px rolling number + animated comparison bars (values 0-100 ONLY!) + framed media!
    "dc-timeline-glow",    # Clean high-legibility 3-step glowing timeline!
    "dc-2d-diagram",       # Custom multi-layered animated 2D vector illustration ("world_clock_blackout"|"subsea_cable"|"satellite_vs_ocean"|"repair_ship_ocean"|"global_fiber_map"|"scam_radar_phone"|"scam_shield_art"|"money_flow_art")!
    "dc-domain-scan",      # Sleek Safari URL scam vs official domain scanner!
    "dc-phone-3d",         # 3D angled iPhone with crisp job/bot notification + blue chat bubble!
    "dc-channels-hub",     # GIGNILO Free Telegram Channels + @GigniloBot explainer hub!
    "dc-search-cta",       # Floating glowing G tiles + animated glass Search Bar CTA!
}

DIRECTOR_SYSTEM = """You are an elite After Effects Motion Director creating a jaw-dropping, high-retention 9:16 vertical reel (17 to 20 fast-cut, visually packed scenes — avg 2.2s/cut! mapped across the 6 beats!).

SENIOR-EDITOR DESIGN RULES:
1. HAMMER WORDS INTO THE VIEWER'S BRAIN: Keep headlines ultra-punchy (2–6 words max!). Set `"text_scale": "massive"` for dramatic 2–4 word twists/hooks, `"large"` for 4–6 words, `"medium"` for cards.
2. GIANT TRANSPARENT WATERMARK (`bg_word`): On EVERY scene, provide a short 1–2 word uppercase English impact word for `"bg_word"` (e.g., "OFFLINE", "98%", "SCAM", "FIBER", "GIGNILO", "SYSTEM", "FREE") that drifts in giant semi-transparent outline type behind the graphics!
3. TRUE VISUAL VARIETY: NEVER repeat the same scene `type` twice in a row. Alternate `"mode": "light"` and `"mode": "dark"` rhythmically within the video's cohesive Style DNA!
4. CHOOSE ONLY FROM THESE 14 PRIMITIVES (use "dc-kinetic-slam" for rapid 1.5s word punches and "dc-media-collage" for 3-panel visual collages with media_query, media_query_2, media_query_3!):
   - "dc-giant-type": Massive kinetic typography slam + spotlight ring + drifting transparent `bg_word`. Fields: mode, text_scale, bg_word, kicker, headline, highlight, subtext.
   - "dc-cinema-window": Big bold headline + framed moving HD video (`media_query`, `media_kind`: "video") + animated 2D arrow. Fields: mode, text_scale, bg_word, kicker, headline, highlight, media_query, media_kind, frame_badge, subtext.
   - "dc-split-clash": Top vs Bottom contrast cards with framed video/photos. Fields: mode, bg_word, headline, top_label, top_text, media_query, bottom_label, bottom_text, media_query_2.
   - "dc-red-circle": Editorial paper/dark cutout + live animated hand-drawn red marker oval around `highlight`! Fields: mode, bg_word, kicker, headline, highlight, subtext, source_credit.
   - "dc-caution-slam": Dark 3D alert card framed by moving depth-blurred yellow/black caution tape! Fields: bg_word, kicker, headline, subtext.
   - "dc-stat-slam": Massive rolling number (`stat_value`, `stat_label`) + optional 2-bar chart (`bars`: values MUST be integers 1..100, NEVER >100!) + optional `media_query`. Fields: mode, bg_word, kicker, stat_value, stat_label, media_query, media_kind, bars.
   - "dc-timeline-glow": High-legibility 3-step glowing node progression. Fields: mode, bg_word, kicker, headline, steps (3 items of {"title","sub"}).
   - "dc-2d-diagram": Multi-layered bespoke 2D vector art (`art_id`: "world_clock_blackout"|"subsea_cable"|"satellite_vs_ocean"|"repair_ship_ocean"|"global_fiber_map"|"scam_radar_phone"|"scam_shield_art"|"money_flow_art"). Fields: mode, bg_word, art_id, kicker, headline, stat_value, subtext.
   - "dc-domain-scan": Safari URL fake scam link vs official portal compare. Fields: mode, bg_word, kicker, headline, bad_url, bad_note, good_url, good_note.
   - "dc-phone-3d": 3D angled iPhone with crisp GIGNILO job alert + chat bubble. Fields: mode, bg_word, notif_app, notif_badge, notif_title, notif_body, bubble_text.
   - "dc-channels-hub": GIGNILO Free Telegram Channels + @GigniloBot hub (MUST be in final beat!). Fields: mode, bg_word, kicker, headline, channels (3 items of {"icon":"lk"|"in"|"globe"|"bot"|"shield","name","desc","tag"}).
   - "dc-search-cta": Closing CTA with floating G tiles + animated Search Pill (MUST be last scene!). Fields: bg_word, kicker, headline, search_query, cta_sub.
5. Tag every scene with `"act": 0..5` matching the 6 beats! Keep `media_query` simple & visual in English ("ocean waves storm", "container ship sea", "laptop workspace", "cybersecurity code"). ZERO raw flag emojis!

RETURN ONLY VALID JSON:
{"scenes": [ { "id": "s01", "act": 0, "type": "...", "mode": "light|dark", "text_scale": "massive|large|medium", "bg_word": "WORD", "font_mood": "impact|editorial|poster|modern", "transition": "whip-left|whip-up|zoom-punch|diagonal-wipe|flash-cut", "sfx": "boom|whoosh|pop|click", "weight": 1.0, ... } ]}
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
    acts_txt = "\n".join(f"BEAT {i} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts))
    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | ACTIVE STYLE DNA: {dna.get('name')} ({dna.get('archetype', 'mixed')})\n"
        f"SOURCE: {script.get('source_title', '')} ({script.get('source_host', '')})\n\n"
        f"{acts_txt}\n\n"
        f"REAL REGION-SAFE JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"Generate 13–15 bold, fast-cut Director's Cut scenes distributed cleanly across ALL {len(acts)} beats (act 0 to {len(acts)-1}). "
        "Beat 3 MUST include a sleek GIGNILO mid-video visual tease (`dc-giant-type` or `dc-2d-diagram` with scam_shield_art). "
        "Final beat MUST include `dc-phone-3d`, `dc-channels-hub`, and end on `dc-search-cta`."
    )
    res = router.complete_messages(
        "storyboard",
        [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": user_prompt}],
        expect_json=True,
        temperature=0.45,
        use_cache=True,
    )
    raw = (res.get("json") or {}).get("scenes") or []
    cleaned: list[dict] = []
    prev_t = ""
    max_act = max(0, len(acts) - 1)
    for i, sc in enumerate(raw[:18]):
        st = str(sc.get("type") or "dc-giant-type")
        if st not in VALID_SCENE_TYPES:
            st = "dc-giant-type"
        if st == prev_t and st not in ("dc-channels-hub", "dc-search-cta"):
            st = "dc-red-circle" if st != "dc-red-circle" else "dc-giant-type"
        prev_t = st
        sc["id"] = f"s{i+1:02d}"
        sc["type"] = st
        sc["act"] = max(0, min(max_act, int(sc.get("act", min(i // 2, max_act)))))
        sc["weight"] = max(0.7, min(2.0, float(sc.get("weight", 1.0))))
        # Sanitize bar values so NO 400% bug can EVER happen!
        if isinstance(sc.get("bars"), list):
            for b in sc["bars"]:
                if isinstance(b, dict):
                    b["value"] = max(5, min(100, int(float(b.get("value") or 50))))
        cleaned.append(sc)
    if len(cleaned) < 6:
        raise RuntimeError(f"Director generated too few scenes ({len(cleaned)})")
    return cleaned
