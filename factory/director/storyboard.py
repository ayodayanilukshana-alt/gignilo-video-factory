"""
V8 Visual-Rich Senior Documentary Storyboard Director.
Ensures ANY real story (`produce_live` — History, Science, Tech, Psychology, Mystery, or Scam) gets:
  - 6 to 8 real, topic-matched visual scenes (`dc-full-broll-cut`, `dc-cinema-window`, `dc-doc-cutout`, `dc-media-collage`, `dc-split-clash`)
    using the exact Wikipedia archival lead image + Vision-Verified Pixabay HD videos & photos!
  - 2 to 3 custom-labeled 2D animated vector graphics (`dc-2d-diagram` with `dynamic_network_nodes`, `dynamic_growth_curve`, `dynamic_flow_3step`, `dynamic_vs_split`)!
  - 16 to 19 rapid scenes locked across the 8 beats (beats 0..7) with ZERO forced mid-video ad graphics!
"""
import json
import logging
from factory.llm import RelayRouter

log = logging.getLogger("vf.director")

VALID_SCENE_TYPES = {
    "dc-full-broll-cut",
    "dc-doc-cutout",
    "dc-kinetic-slam",
    "dc-media-collage",
    "dc-giant-type",
    "dc-cinema-window",
    "dc-split-clash",
    "dc-red-circle",
    "dc-caution-slam",
    "dc-stat-slam",
    "dc-timeline-glow",
    "dc-2d-diagram",
    "dc-domain-scan",
    "dc-phone-3d",
    "dc-channels-hub",
    "dc-search-cta",
}

DIRECTOR_SYSTEM = """You are an elite Vox / Johnny Harris / After Effects Senior Video Editor directing a visually stunning, fast-cut 9:16 documentary reel (16 to 18 rapid scenes across 8 beats — avg 2.2s to 3.0s per cut!).

CRITICAL VISUAL RICHNESS MANDATE (DO NOT MAKE EMPTY TEXT SLIDES!):
1. REAL FOOTAGE & ARCHIVAL PHOTOS EVERYWHERE IT FITS (6–8 visual media scenes per video!):
   - Use `"dc-full-broll-cut"` (2–3 times!) for dramatic full-bleed moving HD video B-roll cuts with lower-third kinetic headlines (`media_query`, `media_kind: "video"`).
   - Use `"dc-doc-cutout"` (1–2 times in Beats 1–3!) with `"use_source_image": true` to showcase the EXACT authentic archival photo from the Wikipedia source article alongside a concrete backup `media_query`!
   - Use `"dc-cinema-window"` (2 times!) for oversized kinetic typography + large framed moving HD video + curved 2D arrow.
   - Use `"dc-media-collage"` (1–2 times!) for a rich 3-panel visual collage (`media_query`, `media_query_2`, `media_query_3`).
   - Use `"dc-split-clash"` (1 time!) for Myth vs Reality or Before vs Now dual framed media!
2. CUSTOM DATA-DRIVEN 2D MOTION GRAPHICS (2–3 times per video!):
   - Use `"dc-2d-diagram"` with UNIVERSAL dynamic 2D art that adapts to THIS SPECIFIC STORY via `"art_data"`:
     * `art_id: "dynamic_network_nodes"` -> `art_data: {"nodes": ["LABEL1","LABEL2","LABEL3","LABEL4","LABEL5"]}` (short 1-2 word English labels from this story!)
     * `art_id: "dynamic_growth_curve"` -> `art_data: {"points": [{"label":"1956","value":15},{"label":"1980","value":55},{"label":"2026","value":95}]}`
     * `art_id: "dynamic_flow_3step"` -> `art_data: {"nodes": ["STEP1","STEP2","STEP3"]}`
     * `art_id: "dynamic_vs_split"` -> `art_data: {"top_label":"OLD MYTH / WAY","bottom_label":"REAL BREAKTHROUGH"}`
     * Also available when relevant: `"scam_radar_phone"`, `"scam_shield_art"`, `"global_fiber_map"`, `"subsea_cable"`, `"repair_ship_ocean"`.
3. KINETIC TYPOGRAPHY & ORGANIC GIGNILO CLOSING:
   - Use `"dc-kinetic-slam"`, `"dc-red-circle"`, `"dc-caution-slam"`, `"dc-stat-slam"` (bar values strictly 5..100!), `"dc-timeline-glow"`, `"dc-domain-scan"`.
   - NEVER show GIGNILO branding/graphics during Beats 0–4! Keep Beats 0–4 100% pure story visuals.
   - Beat 5 (Insight/Pain Pivot): Show relatable modern work/scam contrast (`dc-domain-scan`, `dc-split-clash`, or `dc-2d-diagram` with `scam_radar_phone`).
   - Beats 6–7 (Earned Solution + CTA): Showcase the real job on `"dc-phone-3d"`, then `"dc-channels-hub"`, and end on `"dc-search-cta"`.
4. CONCRETE ENGLISH VISUAL QUERIES: Every `media_query` MUST be a clear, concrete 2–4 word English phrase easy to film on Pixabay (e.g., `"cargo container ship"`, `"space probe stars"`, `"person working laptop"`, `"stock chart screen"`, `"old typewriter keys"`, `"ocean waves storm"`). NEVER put abstract words or Sinhala in `media_query`!
5. NEVER repeat the same scene `type` back-to-back. Alternate `"mode": "light"` and `"mode": "dark"` cleanly. Set `"bg_word"` (1 short uppercase English word) and `"text_scale"` (`"massive"|"large"|"medium"`) on every scene. ZERO raw flag emojis!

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
    has_wiki_img = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | ACTIVE STYLE DNA: {dna.get('name')} ({dna.get('archetype', 'mixed')})\n"
        f"SOURCE: {script.get('source_title', '')} ({script.get('source_host', '')}) | HAS_OFFICIAL_WIKI_PHOTO: {has_wiki_img}\n"
        f"ORGANIC MARKETING BRIDGE: {script.get('marketing_bridge', '')}\n\n"
        f"{acts_txt}\n\n"
        f"REAL REGION-SAFE JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"Direct 16–18 visually packed, fast-cut documentary scenes across ALL {len(acts)} beats (act 0 to {len(acts)-1}). "
        "Include 6–8 real video/photo scenes matching the exact events of THIS story (including `dc-doc-cutout` with `use_source_image: true` if HAS_OFFICIAL_WIKI_PHOTO is True, plus `dc-full-broll-cut`, `dc-cinema-window`, `dc-media-collage`), "
        "2–3 custom-labeled 2D diagrams (`dc-2d-diagram` with `art_data`), and keep Beats 0–4 100% pure story with ZERO GIGNILO branding until Beat 6!"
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
    for i, sc in enumerate(raw[:22]):
        st = str(sc.get("type") or "dc-full-broll-cut")
        if st not in VALID_SCENE_TYPES:
            st = "dc-full-broll-cut"
        if st == prev_t and st not in ("dc-channels-hub", "dc-search-cta"):
            st = "dc-kinetic-slam" if st != "dc-kinetic-slam" else "dc-cinema-window"
        prev_t = st
        sc["id"] = f"s{i+1:02d}"
        sc["type"] = st
        sc["act"] = max(0, min(max_act, int(sc.get("act", min(i // 2, max_act)))))
        sc["weight"] = max(0.7, min(2.0, float(sc.get("weight", 1.0))))
        if isinstance(sc.get("bars"), list):
            for b in sc["bars"]:
                if isinstance(b, dict):
                    b["value"] = max(5, min(100, int(float(b.get("value") or 50))))
        cleaned.append(sc)

    if len(cleaned) < 8:
        raise RuntimeError(f"Director generated too few scenes ({len(cleaned)})")
    return cleaned
