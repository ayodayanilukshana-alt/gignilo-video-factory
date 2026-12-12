"""
Phase 2 — After Effects Motion Graphics Storyboard Director (Blueprint Section 3.2 Stage 7 & 5.4).
Compiles the 3-act script + selected Style DNA + real region-safe jobs into 18–22 fast-cut
AE Motion Graphics scenes (avg 1.8–2.6s per cut), strictly mapped per Act so visuals NEVER drift from audio!
"""
import json
import logging
from factory.llm import RelayRouter

log = logging.getLogger("vf.director")

VALID_SCENE_TYPES = {
    "ae-cursor-select",
    "ae-kinetic-flip",
    "ae-caution-3d",
    "ae-neon-pills",
    "ae-blue-timeline",
    "ae-ripped-editorial",
    "ae-red-circle-wall",
    "ae-polaroid-wire",
    "ae-black-rings",
    "ae-purple-mosaic",
    "ae-retro-tv",
    "ae-ocean-cross-section",
    "ae-phone-3d",
    "ae-domain-scan",
    "ae-channels-hub",
    "ae-search-cta",
}

DIRECTOR_SYSTEM = """You are an elite After Effects Motion Graphics Director building a fast-cut 9:16 vertical reel (18 to 22 rapid scenes, alternating light/dark/brand moods — NEVER repeating the same scene type twice in a row!).

AVAILABLE AFTER-EFFECTS SCENE PRIMITIVES (choose ONLY from this exact list):
1. "ae-cursor-select": Off-white dot-grid + dashed selection bounding box + animated mouse cursor click. Fields: kicker, headline, subtext.
2. "ae-kinetic-flip": High-contrast pure white or pure black flip + glowing spotlight halo + tilted highlight pill. Fields: mode ("light"|"dark"), kicker, headline, highlight, subtext.
3. "ae-caution-3d": Dark moody 3D tilted alert card framed by blurred foreground yellow/black caution tape! Fields: kicker, headline, highlight, subtext.
4. "ae-neon-pills": Glowing neon dark-glass toggle & arrow pill board. Fields: kicker, headline, pills (array of 4 short 1-2 word strings).
5. "ae-blue-timeline": Crisp Apple/iOS white vertical 3-node timeline card where blue nodes light up one by one! Fields: kicker, headline, steps (array of 3 {"title", "sub"}).
6. "ae-ripped-editorial": Warm paper gallery with torn yellow highlight strip + sweeping red X-ray laser scanner! Fields: kicker, headline, highlight, subtext, source_credit.
7. "ae-red-circle-wall": Cutting-mat grid desk with angled editorial card + live hand-drawn animated red marker oval! Fields: kicker, headline, highlight, subtext.
8. "ae-polaroid-wire": Moody dark tile studio with 3 swinging Polaroids hanging on a wire with clothespins! Fields: headline, polaroids (array of 3 {"num","title","sub"}).
9. "ae-black-rings": Pure black concentric rotating geometric rings + massive display typography slam. Fields: kicker, headline, highlight.
10. "ae-purple-mosaic": Giant semi-transparent ghost watermark typography + bold starburst geometric corners! Fields: mode ("light"|"brand"), kicker, headline, highlight, subtext.
11. "ae-retro-tv": Warm cream backdrop + illustrated vintage red TV displaying animated bar chart or stat inside CRT screen! Fields: kicker, headline, stat_value, stat_label.
12. "ae-ocean-cross-section": Custom multi-layer animated vector ocean waves + 4,000m subsea cables + glowing data packets / shockwave! (Use ONLY for ocean/cable/earth/submarine stories). Fields: mode ("dark"|"alert"), kicker, headline, stat_value, subtext.
13. "ae-phone-3d": 3D tilted smartphone with realistic shadow + popping Telegram/iOS job alert + blue chat bubble! Fields: mode ("light"|"dark"), notif_app, notif_badge, notif_title, notif_body, bubble_text.
14. "ae-domain-scan": Sleek Safari URL compare with animated red strike-through on fake scam link vs green official domain! Fields: kicker, headline, bad_url, bad_note, good_url, good_note.
15. "ae-channels-hub": Clean vector-icon GIGNILO Telegram Channels + @GigniloBot explainer card! (MUST be scene N-1 in Act 3). Fields: kicker, headline, channels (array of 3 {"icon":"lk"|"in"|"globe"|"bot"|"shield","name","desc","tag"}).
16. "ae-search-cta": Dark studio with 4 floating tilted glowing G tiles + animated glass Search Bar CTA! (MUST be final scene in Act 3). Fields: kicker, headline, search_query, cta_sub.

STRICT RULES:
- Tag EVERY scene with `"act": 0` (hook, 4-5 fast cuts), `"act": 1` (story, 9-11 fast cuts), or `"act": 2` (cta/bridge, 5-6 fast cuts).
- Keep on-screen text PUNCHY (3–9 words per headline) in the target language's display script (`si` = Sinhala + English terms, `hi` = Roman Hinglish, `en` = English). ZERO raw Unicode flag emojis!
- Vary `font_mood` across scenes ("impact", "editorial", "brush", "modern") so Sinhala FM/Unicode fonts match each scene's emotion!
- Vary `transition` ("whip-left", "whip-up", "zoom-punch", "flash-cut", "diagonal-wipe").

RETURN ONLY VALID JSON:
{"scenes": [ { "id": "s01", "act": 0, "type": "...", "mode": "light|dark|brand|alert", "font_mood": "impact|editorial|brush|modern", "transition": "...", "sfx": "boom|whoosh|pop|click", "weight": 1.0, ... } ]}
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
    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | STYLE DNA ARCHETYPE: {dna.get('name')} ({dna.get('archetype', 'mixed')})\n"
        f"SOURCE: {script.get('source_title', '')} ({script.get('source_host', '')})\n\n"
        f"ACT 0 (HOOK): {acts[0]['display']}\n"
        f"ACT 1 (STORY): {acts[1]['display']}\n"
        f"ACT 2 (BRIDGE + GIGNILO CHANNELS + BOT CTA): {acts[2]['display']}\n\n"
        f"REAL REGION-SAFE JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        "Generate 18–21 fast-cut, visually diverse After Effects scenes matching the 3 acts. "
        "Act 2 MUST showcase the real job(s) on `ae-phone-3d` or `ae-blue-timeline`, include `ae-channels-hub`, and end on `ae-search-cta`."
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
    prev_type = ""
    for i, sc in enumerate(raw_scenes[:24]):
        st = str(sc.get("type") or "ae-kinetic-flip")
        if st not in VALID_SCENE_TYPES:
            st = "ae-kinetic-flip"
        if st == prev_type and st not in ("ae-channels-hub", "ae-search-cta"):
            st = "ae-black-rings" if st != "ae-black-rings" else "ae-cursor-select"
        prev_type = st
        sc["id"] = f"s{i+1:02d}"
        sc["type"] = st
        sc["act"] = max(0, min(2, int(sc.get("act", 1))))
        sc["weight"] = max(0.6, min(2.4, float(sc.get("weight", 1.0))))
        cleaned.append(sc)

    if len(cleaned) < 8:
        raise RuntimeError(f"Director generated too few scenes ({len(cleaned)})")
    return cleaned
