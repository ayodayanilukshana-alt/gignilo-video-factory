"""
V27 Zero-Template AI Creative Universe Director (`factory/director/studio_director.py`).
  - AI Art Director invents a brand-new `design_system` from scratch for EVERY SINGLE IDEA
    (`surface`, `lighting`, `typography`, `captionStyle`, `outroStyle`, 6-color mood palette).
  - ZERO hardcoded visual template! ZERO fixed `sparkle_pop / typing_notes / echo_wall` pad loop!
  - ZERO hardcoded Beat 5 template! AI designs the entire visual journey (Beats 0-5) cohesively
    so an eerie mystery feels like a museum/cinema thriller, a funny history feels like a retro-TV
    editorial comedy, a psychology insight feels like a luxury gold sketchbook, and a sports/tech
    story feels like a kinetic neon sports broadcast!
  - 45 composable Remotion components (12 brand-new `DynamicCanvasEngine` + 10 `ProMotionShots` +
    Real Photo/Video + `bespoke_2d` + `ai_vector_stage`), 1.8s–3.1s fast cuts!
"""
import json
import logging
import math
import random
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

DYNAMIC_STAGING_TYPES = {
    "gallery_spotlight",
    "loupe_reveal",
    "selection_box_kinetic",
    "clothespin_wire",
    "retro_crt_tv",
    "collector_card_3d",
    "curtain_split_reveal",
    "ribbon_cutout_hero",
    "halo_silhouette",
    "ornate_frame_slash",
    "gallery_wall_grid",
    "ai_vector_stage",
}

PRO_MOTION_TYPES = {
    "caution_slam",
    "playlist_card",
    "neon_pill_grid",
    "chat_bubble_zoom",
    "typing_notes",
    "step_checklist",
    "sparkle_pop",
    "echo_wall",
    "social_post_card",
    "clapper_filmstrip",
}

MEDIA_SHOT_TYPES = {
    "gallery_spotlight",
    "loupe_reveal",
    "clothespin_wire",
    "retro_crt_tv",
    "collector_card_3d",
    "curtain_split_reveal",
    "ribbon_cutout_hero",
    "halo_silhouette",
    "ornate_frame_slash",
    "gallery_wall_grid",
    "full_broll",
    "dual_video_split",
    "polaroid_stack",
    "media_card",
    "media_mosaic",
    "social_post_card",
    "clapper_filmstrip",
}

VALID_SHOT_TYPES = DYNAMIC_STAGING_TYPES | PRO_MOTION_TYPES | {
    "sticker_hook", "stat_slam", "media_card", "full_broll", "media_mosaic",
    "route_map", "bar_compare", "growth_curve", "balance_scale", "magnifier_scan",
    "shield_filter", "compare_cards", "doc_highlight", "split_impact",
    "timeline_steps", "dual_video_split", "polaroid_stack", "phone_notification",
    "quote_spotlight", "kinetic_marquee", "bespoke_2d", "brand_outro",
}

FORMAT_ARCHETYPES = ["cinema_vox", "editorial_zine", "swiss_poster", "tech_terminal", "archival_casefile", "vibrant_creator"]
TRANSITION_CYCLE = ["zoom-punch", "whip-left", "flash", "whip-up", "whip-right", "hard"]
CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)",
    re.I,
)

# Diverse fallback palettes/surfaces ONLY used if LLM omits `design_system` — randomized per video!
SURFACES = ["dot_grid", "gallery_wall", "checker_floor", "luxury_paper", "obsidian_void", "editorial_cream", "aurora_mesh", "vintage_film", "split_ribbon"]
LIGHTINGS = ["overhead_lamp", "radial_halo", "diagonal_slash", "soft_studio", "dramatic_vignette", "neon_bloom"]
TYPOS = ["editorial_serif", "swiss_grotesk", "brutal_poster", "clean_tech"]
CAPTIONS = ["floating_cinema", "minimal_serif", "neon_pill", "bold_stroke", "highlight_strip"]
OUTROS = ["editorial_signature", "gallery_curtain", "swiss_poster", "retro_tv_off", "minimal_type", "card_cta"]

DIRECTOR_SYSTEM = """You are a visionary Creative Director (A24 + Vox + Johnny Harris + Boutique Motion Studio).

CRITICAL ZERO-TEMPLATE MANDATE:
- NEVER make two videos look alike! DO NOT rely on one fixed template (no automatic "Apple Notes + sparkle + echo wall + dark grid + clock" combo!).
- First, READ THE STORY IDEA deeply and INVENT a completely custom **`design_system`** specifically tailored to THAT story's emotion, era, and genre:
  * `surface`: `"dot_grid"` | `"gallery_wall"` | `"checker_floor"` | `"luxury_paper"` | `"obsidian_void"` | `"editorial_cream"` | `"aurora_mesh"` | `"vintage_film"` | `"split_ribbon"`
  * `lighting`: `"overhead_lamp"` | `"radial_halo"` | `"diagonal_slash"` | `"soft_studio"` | `"dramatic_vignette"` | `"neon_bloom"`
  * `typography`: `"editorial_serif"` | `"swiss_grotesk"` | `"brutal_poster"` | `"clean_tech"`
  * `captionStyle`: `"floating_cinema"` | `"minimal_serif"` | `"neon_pill"` | `"bold_stroke"` | `"highlight_strip"`
  * `outroStyle`: `"editorial_signature"` | `"gallery_curtain"` | `"swiss_poster"` | `"retro_tv_off"` | `"minimal_type"` | `"card_cta"`
  * `isDark`: `true` or `false`
  * `bg`, `bgAlt`, `cardBg`, `ink`, `accent`, `accent2`, `danger` (7 rich bespoke hex colors fitting THIS story!).
  * `style_vibe`: 3-5 words describing your invented aesthetic (e.g. `"Dark Museum Mystery Gold"`, `"Playful Retro-TV Cream Purple"`, `"Theatrical Tarot Checkerboard"`, `"Minimal Swiss Grid & Cursors"`, `"Luxury Champagne Sketchbook"`, `"Electric Teal Pop-Art"`).

COMPOSABLE VISUAL STAGING TOOLKIT (Pick 6–9 harmonious types that belong to YOUR invented `design_system` — NEVER randomly mix clashing vibes!):
- **REAL PHOTO & VIDEO STAGES (AT LEAST 50% OF SHOTS MUST USE REAL VERIFIED PHOTOS/VIDEOS!):**
  * `"gallery_spotlight"`: Framed real photo on a museum wall under an overhead brass lamp + floating `tags: ["word1","word2"]`!
  * `"loupe_reveal"`: Real photo with glowing horizontal scanner/magnifier bar highlighting a clue (`badge`, `headline`, `subtext`, `entity_name`, `media_query`).
  * `"gallery_wall_grid"`: 2x2 hanging wall frames (`headline`, `media_query`, `media_query_2`, `media_query_3`).
  * `"retro_crt_tv"`: Mid-century vintage TV playing a real video/photo inside the CRT screen (`badge`, `headline`, `subtext`, `media_query`, `media_kind`).
  * `"collector_card_3d"`: 3D flipping collector/tarot card over a perspective checkerboard floor (`badge`, `headline`, `subtext`, `entity_name`, `media_query`).
  * `"curtain_split_reveal"`: Two sliding curtains parting to reveal the hero photo/subject (`badge`, `headline`, `subtext`, `media_query`).
  * `"clothespin_wire"`: Hanging photo/numbered card clipped with a wooden clothespin on a swaying wire (`badge`, `headline`, `items`, `media_query`).
  * `"ribbon_cutout_hero"`: Crisp canvas + bold horizontal color band behind hero photo + tilted sticker (`badge`, `headline`, `subtext`, `media_query`).
  * `"halo_silhouette"`: Deep dark stage + glowing neon circular aura behind circular hero photo + light streaks (`badge`, `headline`, `subtext`, `entity_name`, `media_query`).
  * `"ornate_frame_slash"`: Diagonal sash slicing behind a tilted ornate vintage framed portrait (`badge`, `headline`, `subtext`, `entity_name`, `media_query`).
  * `"full_broll"`, `"dual_video_split"`, `"polaroid_stack"`, `"media_card"`, `"social_post_card"`, `"clapper_filmstrip"`.
- **MOTION GRAPHICS & VECTOR PROP STAGES (Skinned by your `design_system`!):**
  * `"selection_box_kinetic"`: Dashed Figma bounding box + 4 anchor handles + animated mouse cursor clicking (`badge`, `headline`, `subtext`).
  * `"ai_vector_stage"`: Animated bespoke SVG prop (`prop_kind`: `"hourglass"|"pocket_watch"|"clock_247"|"eye"|"globe"|"compass"`, `prop_label`, `badge`, `headline`, `subtext`, optional `shapes`).
  * `"caution_slam"`, `"playlist_card"`, `"neon_pill_grid"`, `"chat_bubble_zoom"`, `"typing_notes"`, `"step_checklist"`, `"sparkle_pop"`, `"echo_wall"`, `"bespoke_2d"`, `"stat_slam"`, `"quote_spotlight"`, `"brand_outro"`.

ENTITY & MOOD ACCURACY (CRITICAL!):
- Whenever a real person, cricketer, historical figure, monument, temple, animal, ship, or city appears, set exact English `"entity_name"` (e.g. `"Kusal Mendis"`, `"Edvard Munch"`, `"Sigiriya"`, `"Emu"`, `"Victor Lustig"`, `"Mary Celeste"`) AND `"shot_mood"` (`"funny"|"mystery"|"eerie"|"triumph"|"shock"|"action"|"history"|"opportunity"`).
- Put exact `"spoken_anchor"` (2–3 words from that beat) on EVERY shot!
- Fast cuts: 1.8s–3.1s per shot! NEVER repeat the same shot type back-to-back!
- For `si`: Short, punchy headlines (3–6 words) in everyday Colombo Sinhala (keep `Remote Jobs`, `Video Editing`, `Graphic Design`, `Web Dev`, `Telegram`, `@GigniloBot`, `24/7`, `Bio Link` in English — ZERO Amu Sinhala!).

RETURN ONLY COMPACT VALID JSON:
{
  "design_system": {
    "style_vibe": "short unique vibe name",
    "surface": "gallery_wall",
    "lighting": "overhead_lamp",
    "typography": "editorial_serif",
    "captionStyle": "minimal_serif",
    "outroStyle": "editorial_signature",
    "isDark": true,
    "bg": "#15100D",
    "bgAlt": "#261D17",
    "cardBg": "#1F1814",
    "ink": "#FFFDF7",
    "accent": "#E8B959",
    "accent2": "#38BDF8",
    "danger": "#EF4444"
  },
  "shots": [...]
}
"""


def _clean_text(val: str, lang: str) -> str:
    txt = BEAT_LEAK_RE.sub("", CHECK_SYM_RE.sub("", str(val or ""))).strip()
    txt = BANNED_TXT_RE.sub("scam-screened" if lang != "si" else "scam-screen කරපු", txt)
    if lang == "si":
        from factory.script.writer import AMU_TO_NATURAL_SI
        for amu, nat in AMU_TO_NATURAL_SI:
            if amu in txt:
                txt = txt.replace(amu, nat)
    return txt


def _phrase_from_beat(display: str, max_words: int = 5) -> str:
    ws = [w for w in (display or "").split() if w]
    return " ".join(ws[:max_words]).rstrip(",.;:") if ws else ""


def _parse_and_repair_json(raw_text: str) -> dict:
    txt = (raw_text or "").strip()
    if not txt:
        return {}
    m_fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", txt, re.I)
    if m_fence:
        txt = m_fence.group(1).strip()
    fb = txt.find("{")
    if fb > 0:
        txt = txt[fb:]
    for cand in (txt, re.sub(r",\s*([}\]])", r"\1", txt)):
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
    dec = json.JSONDecoder()
    repaired = re.sub(r",\s*([}\]])", r"\1", txt)
    result: dict = {}
    for k in ("design_system", "custom_palette"):
        m = re.search(rf'"{k}"\s*:\s*(\{{[^{{}}]+\}})', repaired)
        if m:
            try:
                result[k] = json.loads(m.group(1))
            except Exception:
                pass
    shots_rec: list[dict] = []
    m_arr = re.search(r'"(?:shots|scenes)"\s*:\s*\[', repaired)
    if m_arr:
        pos = m_arr.end()
        n = len(repaired)
        while pos < n:
            while pos < n and repaired[pos] in " \t\r\n,":
                pos += 1
            if pos >= n or repaired[pos] == "]":
                break
            if repaired[pos] != "{":
                nxt = repaired.find("{", pos)
                if nxt == -1:
                    break
                pos = nxt
            try:
                item, end_pos = dec.raw_decode(repaired, pos)
                if isinstance(item, dict) and (item.get("type") or item.get("headline")):
                    shots_rec.append(item)
                pos = end_pos
            except Exception:
                nxt = repaired.find("},{", pos + 1)
                if nxt == -1:
                    break
                pos = nxt + 2
    if shots_rec:
        result["shots"] = shots_rec
    return result


def _call_director_chunk(router: RelayRouter, stage: str, prompt: str) -> dict:
    payload: dict = {}
    try:
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt}],
            expect_json=True,
            temperature=0.62,
            use_cache=False,
        )
        payload = res["json"] if isinstance(res.get("json"), dict) else _parse_and_repair_json(str(res.get("text") or res.get("content") or ""))
    except Exception as e1:
        log.warning("Director chunk strict JSON retry (%s)", str(e1)[:120])

    if len(payload.get("shots") or payload.get("scenes") or []) < 4:
        try:
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\n\nReturn compact single-line valid JSON only. Zero markdown."}],
                expect_json=False,
                temperature=0.35,
                use_cache=False,
            )
            raw_txt = str(res2.get("text") or res2.get("content") or "")
            payload = res2["json"] if (isinstance(res2.get("json"), dict) and res2["json"]) else _parse_and_repair_json(raw_txt)
        except Exception as e2:
            log.warning("Director chunk fallback (%s)", str(e2)[:120])
    return payload


def _harmonious_pad_pool(ds: dict) -> list[str]:
    """Selects dynamic pad shot types that MATCH THIS video's AI-invented `design_system` (ZERO fixed global template!)."""
    surf = str(ds.get("surface") or "")
    if surf in ("gallery_wall", "vintage_film"):
        return ["gallery_spotlight", "loupe_reveal", "ornate_frame_slash", "clothespin_wire", "ai_vector_stage"]
    if surf == "checker_floor":
        return ["collector_card_3d", "halo_silhouette", "ornate_frame_slash", "caution_slam", "ai_vector_stage"]
    if surf in ("editorial_cream", "split_ribbon"):
        return ["retro_crt_tv", "ribbon_cutout_hero", "selection_box_kinetic", "curtain_split_reveal", "ai_vector_stage"]
    if surf == "luxury_paper":
        return ["clothespin_wire", "curtain_split_reveal", "ornate_frame_slash", "ai_vector_stage", "gallery_spotlight"]
    if surf == "dot_grid":
        return ["selection_box_kinetic", "ornate_frame_slash", "curtain_split_reveal", "ribbon_cutout_hero", "step_checklist"]
    return ["halo_silhouette", "neon_pill_grid", "retro_crt_tv", "social_post_card", "ai_vector_stage", "clapper_filmstrip"]


def normalize_studio_shots(
    raw_shots: list[dict],
    acts: list[dict],
    *,
    lang: str,
    design_system: dict,
    beat_durations: list[float] | None = None,
    story_topic: str = "",
) -> list[dict]:
    max_act = max(0, len(acts) - 1)
    cleaned: list[dict] = []
    prev_t = ""
    wiki_used = False
    used_queries: set[str] = set()
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary"
    harm_pool = _harmonious_pad_pool(design_system)

    for i, item in enumerate(raw_shots[:34]):
        sh = dict(item) if isinstance(item, dict) else {}
        st = str(sh.get("type") or harm_pool[i % len(harm_pool)])
        if st not in VALID_SHOT_TYPES:
            st = harm_pool[i % len(harm_pool)]
        if st == prev_t and st != "brand_outro":
            st = harm_pool[(i + 1) % len(harm_pool)]
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        if act_i < max_act and st in ("bot_card", "brand_outro"):
            sh["type"] = harm_pool[i % len(harm_pool)]
            st = sh["type"]
        sh["act"] = act_i
        sh["weight"] = max(0.65, min(1.30, float(sh.get("weight", 1.0))))
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        for fld in ("badge", "headline", "highlight", "subtext", "stat_label", "top_label", "bottom_label", "caption_1", "caption_2", "bubble_text", "prop_label"):
            if sh.get(fld):
                sh[fld] = _clean_text(sh[fld], lang)
        for lst_k in ("items", "tags"):
            if isinstance(sh.get(lst_k), list):
                sh[lst_k] = [_clean_text(str(x), lang)[:40] for x in sh[lst_k][:5] if str(x).strip()]

        if sh.get("use_source_image"):
            if wiki_used:
                sh["use_source_image"] = False
            else:
                wiki_used = True

        mq = str(sh.get("media_query") or "").strip().lower()
        if mq:
            if mq in used_queries:
                sh["media_query"] = f"{mq} scene {i+1}"
            used_queries.add(mq)

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        if st != "brand_outro" and not str(sh.get("headline") or "").strip():
            sh["headline"] = _phrase_from_beat(beat_disp, 5)

        if st in MEDIA_SHOT_TYPES and not sh.get("media_query") and not sh.get("entity_name") and not sh.get("use_source_image"):
            sh["media_query"] = q_topic
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # Top up any long beat strictly using THIS video's own harmonious style pool!
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = [w for w in beat_disp.split() if w]
        b_dur = float(beat_durations[a_i]) if (beat_durations and a_i < len(beat_durations)) else (4.5 if a_i == 0 else 10.0)
        target_cuts = max(2, min(5, int(math.ceil(b_dur / 2.85))))

        if a_i < max_act:
            while len(grp) < target_cuts:
                k = len(grp)
                st_idx = min(max(0, len(ws) - 3), int(k * len(ws) / max(1, target_cuts)))
                phrase = " ".join(ws[st_idx : st_idx + 4]).rstrip(",.;:") if ws else _phrase_from_beat(beat_disp, 4)
                t_pick = harm_pool[(a_i * 2 + k) % len(harm_pool)]
                if grp and grp[-1].get("type") == t_pick:
                    t_pick = harm_pool[(a_i * 2 + k + 1) % len(harm_pool)]
                sh_new: dict = {
                    "act": a_i,
                    "type": t_pick,
                    "transition": TRANSITION_CYCLE[(a_i * 3 + k) % len(TRANSITION_CYCLE)],
                    "weight": 0.95,
                    "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                    "headline": phrase,
                    "subtext": " ".join(ws[st_idx + 4 : st_idx + 9]).rstrip(",.;:") if len(ws) > st_idx + 4 else "",
                }
                if t_pick in MEDIA_SHOT_TYPES:
                    sh_new["media_query"] = "creative remote workspace laptop" if a_i == max_act - 1 else q_topic
                    sh_new["media_kind"] = "photo"
                elif t_pick == "ai_vector_stage":
                    sh_new["prop_kind"] = ["hourglass", "eye", "globe", "compass", "pocket_watch"][(a_i + k) % 5]
                grp.append(sh_new)
        else:
            if not grp:
                grp.append({
                    "act": max_act, "type": "ai_vector_stage", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7", "prop_kind": "clock_247", "prop_label": "24/7",
                    "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else "24/7 Scam-Screened Work",
                })
            if not any(s["type"] == "brand_outro" for s in grp):
                grp.append({
                    "act": max_act, "type": "brand_outro", "transition": "zoom-punch", "weight": 0.85,
                    "spoken_anchor": "@GigniloBot", "outro_pill": "NEVER PAY TO APPLY",
                    "outro_handle": "@GigniloBot • Link in Bio",
                    "outro_sub": "Telegram Bot & Channels • 24/7 Jobs, Freelance & Bounties",
                })
            grp.sort(key=lambda x: 99 if x["type"] == "brand_outro" else 10)
        final_shots.extend(grp)

    for idx_f, s in enumerate(final_shots):
        s["id"] = f"s{idx_f+1:02d}"
        if idx_f > 0 and s.get("transition") == final_shots[idx_f - 1].get("transition"):
            s["transition"] = TRANSITION_CYCLE[idx_f % len(TRANSITION_CYCLE)]
    return final_shots


def plan_studio_shots(
    router: RelayRouter,
    script: dict,
    style_id: str,
    jobs: list[dict],
    *,
    lang: str,
    region: str,
    format_id: str = "cinema_vox",
    beat_durations: list[float] | None = None,
    avoid_recent_vibes: list[str] | None = None,
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    stage = "script_si" if lang == "si" else "storyboard"
    bd = beat_durations or [4.5, 11.0, 12.0, 10.5, 9.5, 8.0]

    def _beat_line(i: int) -> str:
        dur = bd[i] if i < len(bd) else 10.0
        n_c = max(2, min(5, int(math.ceil(dur / 2.85))))
        return f"BEAT {i} ({acts[i].get('mood','story')} | {dur:.1f}s -> PLAN {n_c} FAST CUTS): {acts[i].get('display','')}"

    acts_a = "\n".join(_beat_line(i) for i in range(min(3, len(acts))))
    acts_b = "\n".join(_beat_line(i) for i in range(3, len(acts)))
    avoid_txt = f"\nDO NOT REUSE THESE RECENTLY USED VIDEO STYLES: {', '.join(avoid_recent_vibes[:6])}" if avoid_recent_vibes else ""

    prompt_a = (
        f"PART 1 OF 2 — INVENT A COMPLETELY ORIGINAL `design_system` + PLAN BEATS 0, 1, 2!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}{avoid_txt}\n\n"
        f"{acts_a}\n\n"
        "CREATIVE RULES:\n"
        "1) First invent a BRAND-NEW `design_system` (`style_vibe`, `surface`, `lighting`, `typography`, `captionStyle`, `outroStyle`, `isDark`, 7 bespoke hex colors) uniquely inspired by THIS exact story!\n"
        "2) Plan fast 1.8s–3.0s cuts across Beats 0–2 using 55%+ REAL verified photos/videos (`gallery_spotlight`, `loupe_reveal`, `retro_crt_tv`, `collector_card_3d`, `curtain_split_reveal`, `clothespin_wire`, `ribbon_cutout_hero`, `halo_silhouette`, `ornate_frame_slash`, `gallery_wall_grid`, `full_broll`, `polaroid_stack`, `clapper_filmstrip`) + matching kinetic/vector shots (`selection_box_kinetic`, `ai_vector_stage`, etc.)!\n"
        "3) Put exact English `entity_name` whenever ANY real person/animal/place/object is mentioned, plus `shot_mood` and `spoken_anchor` on EVERY shot!\n"
        "Return compact valid JSON with `design_system` and `shots` (act 0, 1, or 2)."
    )
    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(2, int(s.get("act", 0))))

    ds = p1.get("design_system") if isinstance(p1.get("design_system"), dict) else {}
    # Guarantee every field exists with randomized anti-repetition defaults if omitted
    if not ds.get("surface"):
        ds["surface"] = random.choice(SURFACES)
    if not ds.get("lighting"):
        ds["lighting"] = random.choice(LIGHTINGS)
    if not ds.get("typography"):
        ds["typography"] = random.choice(TYPOS)
    if not ds.get("captionStyle"):
        ds["captionStyle"] = random.choice(CAPTIONS)
    if not ds.get("outroStyle"):
        ds["outroStyle"] = random.choice(OUTROS)

    prompt_b = (
        f"PART 2 OF 2 — CONTINUE THE EXACT SAME `design_system` ({json.dumps(ds, ensure_ascii=False)}) FOR BEATS 3, 4, 5!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | STORY: {story_topic}\n"
        f"REAL JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"{acts_b}\n\n"
        "CREATIVE RULES:\n"
        "- Stay 100% faithful to YOUR invented `design_system` above (NEVER abruptly switch to an unrelated template!).\n"
        "- Beat 3 (Story Twist/Payoff): high-impact real photo reveal (`loupe_reveal` / `curtain_split_reveal` / `collector_card_3d` / `gallery_spotlight` / `full_broll`).\n"
        "- Beat 4–5 (GIGNILO Offer & CTA): invent a FRESH visual presentation matching THIS video's aesthetic (e.g., `retro_crt_tv` or `ribbon_cutout_hero` showing freelance creative work, `selection_box_kinetic` clicking `@GigniloBot`, `clothespin_wire` for jobs/tasks/bounties, `ai_vector_stage` with `prop_kind: \"clock_247\"` or `\"pocket_watch\"` when voice says `24/7`, finishing cleanly on `brand_outro` styled via your chosen `outroStyle`)!\n"
        "- Put `spoken_anchor` and `shot_mood` on EVERY shot. Return compact valid JSON with `shots` (act 3, 4, or 5)."
    )
    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 3))
        s["act"] = raw_a if 3 <= raw_a <= 5 else max(3, min(5, raw_a + 3))

    shots = normalize_studio_shots(shots_a + shots_b, acts, lang=lang, design_system=ds, beat_durations=bd, story_topic=story_topic)
    log.info("🎨 V27 AI Creative Universe: vibe='%s' surface=%s typo=%s outro=%s | %d brisk cuts!", ds.get("style_vibe", "custom"), ds.get("surface"), ds.get("typography"), ds.get("outroStyle"), len(shots))
    custom_pal = {
        "lightBg": ds.get("bg") if not ds.get("isDark") else "#F5EFE6",
        "darkBg": ds.get("bg") if ds.get("isDark") else "#0A101D",
        "accent": ds.get("accent") or "#D4FF00",
        "accent2": ds.get("accent2") or "#38BDF8",
        "danger": ds.get("danger") or "#EF4444",
        "preferDark": bool(ds.get("isDark", True)),
    }
    meta = {
        "format_id": format_id,
        "anim_style": "ai_universe",
        "custom_palette": custom_pal,
        "design_system": ds,
    }
    return shots, meta
