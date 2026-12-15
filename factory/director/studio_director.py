"""
V31 Non-Repeating Pro After-Effects Studio Director (`factory/director/studio_director.py`).
Uses the exact crisp V26.1 Remotion ProMotionShots + Bespoke2D + Real Photo engine,
WITHOUT ever repeating the same video structure:
  - Rotates across **8 Distinct Structural Blueprints** (tracked in Turso history so consecutive
    videos NEVER reuse the same blueprint, opening, pacing rhythm, or Beat 4-5 CTA sequence!):
      1. `breaking_dossier`  2. `cinema_magazine`  3. `kinetic_creator`  4. `social_thread`
      5. `data_vox`          6. `neon_pulse`       7. `film_reel`        8. `minimal_bold`
  - Strict Beat Isolation: Beats 0-3 NEVER contain GIGNILO/work text or logos!
  - Attaches exact `spoken_line` to EVERY shot so V31 `media.py` verifies `>= 8/10` exact real-image match!
"""
import json
import logging
import math
import random
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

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
    "full_broll",
    "dual_video_split",
    "polaroid_stack",
    "media_card",
    "media_mosaic",
    "social_post_card",
    "clapper_filmstrip",
}

VALID_SHOT_TYPES = PRO_MOTION_TYPES | {
    "sticker_hook", "stat_slam", "media_card", "full_broll", "media_mosaic",
    "route_map", "bar_compare", "growth_curve", "balance_scale", "magnifier_scan",
    "shield_filter", "compare_cards", "doc_highlight", "split_impact",
    "timeline_steps", "dual_video_split", "polaroid_stack", "phone_notification",
    "quote_spotlight", "kinetic_marquee", "bespoke_2d", "bot_card", "brand_outro",
}

FORMAT_ARCHETYPES = ["cinema_vox", "editorial_zine", "swiss_poster", "tech_terminal", "archival_casefile", "vibrant_creator"]
VALID_2D_KINDS = {"clock", "orbit_hub", "radar_scan", "vortex", "counter_dial", "badge_burst", "ring", "circle", "rect", "line", "wave", "bolt", "path", "text"}
TRANSITION_CYCLE = ["zoom-punch", "whip-left", "flash", "whip-up", "whip-right", "hard"]
CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)",
    re.I,
)
GIGNILO_LEAK_RE = re.compile(r"\b(gignilo|freelance|remote\s+job|24/7|bio\s+link|telegram\s+bot|bounties)\b", re.I)

# 8 COMPLETELY DIFFERENT V26.1 STRUCTURAL BLUEPRINTS (Different opening, mid-body rhythm, AE pool & Beat 4-5 CTA!)
STRUCTURAL_BLUEPRINTS: dict[str, dict] = {
    "breaking_dossier": {
        "format_id": "archival_casefile",
        "show_chrome": True,
        "opener": "caution_slam",
        "story_guide": "Open with `caution_slam` -> `polaroid_stack` -> `magnifier_scan` -> `full_broll` -> `doc_highlight` -> `typing_notes`.",
        "cta_guide": "Beat 4: `step_checklist` (3 GIGNILO benefits) + `media_card` (real workspace). Beat 5: `shield_filter` -> `brand_outro`.",
        "ae_pool": ["typing_notes", "doc_highlight", "magnifier_scan", "caution_slam", "quote_spotlight"],
    },
    "cinema_magazine": {
        "format_id": "editorial_zine",
        "show_chrome": False,
        "opener": "full_broll",
        "story_guide": "Open with full-screen `full_broll` -> `quote_spotlight` -> `dual_video_split` -> `media_card` -> `social_post_card` -> `stat_slam`.",
        "cta_guide": "Beat 4: `playlist_card` (Remote Jobs / Video Editing / Graphic Design / Web Dev) + `full_broll` (workspace). Beat 5: `chat_bubble_zoom` (`@GigniloBot`) -> `brand_outro`.",
        "ae_pool": ["quote_spotlight", "stat_slam", "playlist_card", "sparkle_pop", "kinetic_marquee"],
    },
    "kinetic_creator": {
        "format_id": "vibrant_creator",
        "show_chrome": False,
        "opener": "sparkle_pop",
        "story_guide": "Open with `sparkle_pop` -> `neon_pill_grid` -> `full_broll` -> `echo_wall` -> `media_card` -> `split_impact`.",
        "cta_guide": "Beat 4: `neon_pill_grid` (Remote / Video / Design / Web) + `bespoke_2d` (`badge_burst`, `NO SKILL? OK!`). Beat 5: `bespoke_2d` (`clock`, `24/7`) -> `brand_outro`.",
        "ae_pool": ["sparkle_pop", "neon_pill_grid", "echo_wall", "split_impact", "kinetic_marquee"],
    },
    "social_thread": {
        "format_id": "tech_terminal",
        "show_chrome": False,
        "opener": "social_post_card",
        "story_guide": "Open with `social_post_card` (with real photo!) -> `chat_bubble_zoom` -> `media_mosaic` -> `typing_notes` -> `full_broll` -> `playlist_card`.",
        "cta_guide": "Beat 4: `typing_notes` (GIGNILO offer) + `social_post_card` (workspace clip). Beat 5: `chat_bubble_zoom` (`@GigniloBot`) -> `brand_outro`.",
        "ae_pool": ["chat_bubble_zoom", "typing_notes", "playlist_card", "step_checklist", "stat_slam"],
    },
    "data_vox": {
        "format_id": "swiss_poster",
        "show_chrome": False,
        "opener": "stat_slam",
        "story_guide": "Open with giant `stat_slam` -> `media_card` -> `bar_compare` or `growth_curve` -> `full_broll` -> `route_map` -> `balance_scale`.",
        "cta_guide": "Beat 4: `compare_cards` (Crowded Sites vs GIGNILO 24/7) + `media_card` (real workspace). Beat 5: `bespoke_2d` (`clock`, `24/7`) -> `brand_outro`.",
        "ae_pool": ["stat_slam", "quote_spotlight", "step_checklist", "kinetic_marquee", "split_impact"],
    },
    "neon_pulse": {
        "format_id": "cinema_vox",
        "show_chrome": False,
        "opener": "neon_pill_grid",
        "story_guide": "Open with `neon_pill_grid` -> `full_broll` -> `caution_slam` -> `bespoke_2d` (`vortex` or `radar_scan`) -> `dual_video_split` -> `echo_wall`.",
        "cta_guide": "Beat 4: `bespoke_2d` (`orbit_hub` with Video Editing / Graphic Design / Web Dev / Remote Jobs) + `full_broll`. Beat 5: `shield_filter` -> `brand_outro`.",
        "ae_pool": ["neon_pill_grid", "echo_wall", "caution_slam", "kinetic_marquee", "sparkle_pop"],
    },
    "film_reel": {
        "format_id": "cinema_vox",
        "show_chrome": True,
        "opener": "clapper_filmstrip",
        "story_guide": "Open with `clapper_filmstrip` (with real photo!) -> `full_broll` -> `polaroid_stack` -> `echo_wall` -> `media_card` -> `sparkle_pop`.",
        "cta_guide": "Beat 4: `step_checklist` (Remote Jobs / Freelance Tasks / Bounties) + `media_card`. Beat 5: `bespoke_2d` (`clock`, `24/7`) -> `brand_outro`.",
        "ae_pool": ["echo_wall", "sparkle_pop", "quote_spotlight", "playlist_card", "typing_notes"],
    },
    "minimal_bold": {
        "format_id": "swiss_poster",
        "show_chrome": False,
        "opener": "quote_spotlight",
        "story_guide": "Open with `quote_spotlight` -> `full_broll` -> `stat_slam` -> `media_card` -> `step_checklist` -> `full_broll`.",
        "cta_guide": "Beat 4: `playlist_card` (Video Editing / Design / Web Dev / Remote Jobs) + `full_broll`. Beat 5: `typing_notes` (`@GigniloBot • 24/7`) -> `brand_outro`.",
        "ae_pool": ["quote_spotlight", "stat_slam", "step_checklist", "typing_notes", "split_impact"],
    },
}

BLUEPRINT_NAMES = list(STRUCTURAL_BLUEPRINTS.keys())

WORK_BROLL_POOL = [
    "video editor timeline monitor studio",
    "graphic designer tablet stylus desk",
    "web developer coding laptop night",
    "freelancer working laptop cafe window",
    "hands texting smartphone message dark",
    "creative desk dual monitor workspace",
    "person working laptop home office sunrise",
    "remote worker coffee laptop notebook",
]

DIRECTOR_SYSTEM = """You are an elite After Effects Motion Graphics & Viral Documentary Director for Remotion `MotionStudio`.

YOUR MISSION:
Deliver crisp, fast-cut After Effects motion graphics (`1.8s – 3.1s` per cut) fused with **EXACT, VERIFIED REAL PHOTOS & HD VIDEOS** — strictly following the assigned **`STRUCTURAL_BLUEPRINT`** so NO two consecutive videos share the same template or flow!

ALL 34 AVAILABLE COMPONENTS:
- **10 Pro Motion Graphics (`ProMotionShots`):** `caution_slam`, `playlist_card`, `neon_pill_grid`, `chat_bubble_zoom`, `typing_notes`, `step_checklist`, `sparkle_pop`, `echo_wall`, `social_post_card` (embeds real photo/video!), `clapper_filmstrip` (embeds real photos/videos!).
- **Real Media Stages:** `full_broll`, `dual_video_split` (needs TWO different queries `media_query` & `media_query_2`), `polaroid_stack` (two queries), `media_card`, `media_mosaic` (3 queries).
- **Editorial 2D & Kinetic:** `bespoke_2d` (`clock`, `orbit_hub`, `radar_scan`, `vortex`, `counter_dial`, `badge_burst`), `stat_slam`, `quote_spotlight`, `kinetic_marquee`, `split_impact`, `doc_highlight`, `magnifier_scan`, `bar_compare`, `growth_curve`, `route_map`, `balance_scale`, `compare_cards`, `shield_filter`, `brand_outro`.

STRICT ACCURACY & QUALITY RULES:
1. **EXACT REAL MEDIA ONLY:** Whenever a real person, cricketer, artist, place, animal, monument, or trending event is mentioned, set exact English `"entity_name"` AND a clear concrete `"media_query"` + `"shot_mood"` (`"action"|"mystery"|"funny"|"triumph"|"tension"|"history"|"work"`) so our `>= 8/10` Vision Gate finds the EXACT real photo/video!
2. **FOLLOW THE ASSIGNED BLUEPRINT:** Use the blueprint's opener, mid-body rhythm, and Beat 4-5 CTA combo — DO NOT revert to one generic template!
3. **STRICT BEAT ISOLATION:** Beats 0, 1, 2, 3 are 100% STORY ONLY! NEVER put GIGNILO, remote jobs, or 24/7 logos in Beats 0-3!
4. **EXACT `spoken_anchor`:** Put 2–3 exact words from that beat's `display` text on EVERY shot for razor-sharp voice sync.
5. **NATURAL LANGUAGE LOCK:** For `si`, keep headlines short (3–6 words) in everyday Colombo Sinhala (keep `Remote Jobs`, `Video Editing`, `Graphic Design`, `Web Dev`, `Telegram`, `@GigniloBot`, `24/7`, `Bio Link` in English — ZERO Amu Sinhala!).
6. Invent a fresh story-matched **`custom_palette`** (`lightBg`, `darkBg`, `accent`, `accent2`, `danger`, `preferDark`).

RETURN ONLY COMPACT VALID JSON:
{
  "anim_style": "snappy_whip|kinetic_punch|cinema_drift",
  "custom_palette": {"lightBg":"#F5EFE6","darkBg":"#081214","accent":"#22C55E","accent2":"#38BDF8","danger":"#F43F5E","preferDark":true},
  "shots": [...]
}
"""


def pick_non_repeating_blueprint(avoid_recent: list[str] | None = None, seed_count: int = 0) -> str:
    recent = [b for b in (avoid_recent or []) if b in STRUCTURAL_BLUEPRINTS]
    candidates = [b for b in BLUEPRINT_NAMES if b not in recent[:5]]
    if not candidates:
        candidates = [b for b in BLUEPRINT_NAMES if b != (recent[0] if recent else "")]
    return random.choice(candidates) if candidates else BLUEPRINT_NAMES[seed_count % len(BLUEPRINT_NAMES)]


def _clean_text(val: object, lang: str) -> str:
    if isinstance(val, (dict, list)):
        return ""
    txt = str(val or "").strip()
    if "{" in txt or "}" in txt or "':" in txt:
        return ""
    txt = BEAT_LEAK_RE.sub("", CHECK_SYM_RE.sub("", txt)).strip()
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


def _sanitize_2d_layers(raw_layers: list, lang: str) -> list[dict]:
    out: list[dict] = []
    if not isinstance(raw_layers, list):
        return out
    for item in raw_layers[:5]:
        if not isinstance(item, dict):
            continue
        k = str(item.get("kind") or "").strip().lower()
        if k not in VALID_2D_KINDS:
            continue
        clean = dict(item)
        clean["kind"] = k
        if clean.get("label"):
            clean["label"] = _clean_text(clean["label"], lang)[:32]
        if clean.get("sublabel"):
            clean["sublabel"] = _clean_text(clean["sublabel"], lang)[:44]
        if isinstance(clean.get("items"), list):
            clean["items"] = [_clean_text(x, lang)[:22] for x in clean["items"][:6] if str(x).strip()]
        out.append(clean)
    return out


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
    m_as = re.search(r'"anim_style"\s*:\s*"([^"]+)"', repaired)
    if m_as:
        result["anim_style"] = m_as.group(1)
    m_pal = re.search(r'"custom_palette"\s*:\s*(\{[^{}]+\})', repaired)
    if m_pal:
        try:
            result["custom_palette"] = json.loads(m_pal.group(1))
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
            temperature=0.52,
            use_cache=False,
        )
        payload = res["json"] if isinstance(res.get("json"), dict) else _parse_and_repair_json(str(res.get("text") or res.get("content") or ""))
    except Exception as e1:
        log.warning("Director chunk strict JSON retry (%s)", str(e1)[:120])

    if len(payload.get("shots") or payload.get("scenes") or []) < 4:
        try:
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\nReturn compact single-line valid JSON only. Zero markdown."}],
                expect_json=False,
                temperature=0.30,
                use_cache=False,
            )
            raw_txt = str(res2.get("text") or res2.get("content") or "")
            payload = res2["json"] if (isinstance(res2.get("json"), dict) and res2["json"]) else _parse_and_repair_json(raw_txt)
        except Exception as e2:
            log.warning("Director chunk fallback (%s)", str(e2)[:120])
    return payload


def normalize_studio_shots(
    raw_shots: list[dict],
    acts: list[dict],
    *,
    lang: str,
    blueprint_id: str = "cinema_magazine",
    beat_durations: list[float] | None = None,
    story_topic: str = "",
) -> list[dict]:
    bp = STRUCTURAL_BLUEPRINTS.get(blueprint_id) or STRUCTURAL_BLUEPRINTS["cinema_magazine"]
    ae_pool = list(bp["ae_pool"])
    max_act = max(0, len(acts) - 1)
    cleaned: list[dict] = []
    prev_t = ""
    wiki_used = False
    used_queries: set[str] = set()
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary"
    work_shuf = list(WORK_BROLL_POOL)
    random.shuffle(work_shuf)
    w_cursor = 0

    for i, item in enumerate(raw_shots[:34]):
        if not isinstance(item, dict):
            continue
        sh = dict(item)
        st = str(sh.get("type") or ae_pool[i % len(ae_pool)])
        if st not in VALID_SHOT_TYPES:
            st = ae_pool[i % len(ae_pool)]
        if st == prev_t and st not in ("bespoke_2d", "brand_outro"):
            st = ae_pool[(i + 1) % len(ae_pool)]
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        if act_i < max_act and st in ("bot_card", "brand_outro"):
            sh["type"] = ae_pool[i % len(ae_pool)]
            st = sh["type"]
        sh["act"] = act_i
        sh["weight"] = max(0.65, min(1.30, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark" if i % 2 == 0 else "light"
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        # STRICT BEAT ISOLATION: Never allow GIGNILO/work content in Story Beats 0..3!
        if act_i <= 3:
            for fk in ("badge", "headline", "subtext", "media_query"):
                if GIGNILO_LEAK_RE.search(str(sh.get(fk) or "")):
                    sh[fk] = q_topic if fk == "media_query" else ""

        if st == "bespoke_2d":
            layers = _sanitize_2d_layers(sh.get("canvas_layers") or [], lang)
            if not layers:
                if act_i == max_act:
                    layers = [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 2.8, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}]
                elif act_i == max_act - 1:
                    layers = [{"kind": "badge_burst", "x": 450, "y": 320, "color": "accent", "label": "GIGNILO", "items": ["Remote Jobs", "Video Editing", "Graphic Design", "Web Dev"]}]
                else:
                    layers = [{"kind": "counter_dial", "x": 450, "y": 320, "r": 175, "targetPct": 90, "color": "accent", "label": "LIVE"}]
            sh["canvas_layers"] = layers

        for fld in ("badge", "headline", "highlight", "subtext", "stat_label", "top_label", "bottom_label", "caption_1", "caption_2", "bubble_text"):
            if sh.get(fld):
                sh[fld] = _clean_text(sh[fld], lang)
        if isinstance(sh.get("items"), list):
            sh["items"] = [_clean_text(x, lang)[:40] for x in sh["items"][:5] if str(x).strip()]

        if sh.get("use_source_image"):
            if wiki_used or act_i >= 4:
                sh["use_source_image"] = False
            else:
                wiki_used = True

        mq = str(sh.get("media_query") or "").strip().lower()
        if mq:
            if mq in used_queries:
                sh["media_query"] = work_shuf[w_cursor % len(work_shuf)] if act_i >= 4 else f"{mq} scene {i+1}"
                w_cursor += 1
            used_queries.add(str(sh.get("media_query") or "").lower())

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        sh["spoken_line"] = beat_disp[:190]
        if st not in ("brand_outro", "bot_card") and not str(sh.get("headline") or "").strip():
            sh["headline"] = _phrase_from_beat(beat_disp, 5)

        if st in MEDIA_SHOT_TYPES and not sh.get("media_query") and not sh.get("entity_name") and not sh.get("use_source_image"):
            sh["media_query"] = work_shuf[w_cursor % len(work_shuf)] if act_i >= 4 else q_topic
            w_cursor += 1
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # Top up sparse beats strictly using THIS blueprint's OWN AE pool (NOT one global hardcoded cycle!)
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = [w for w in beat_disp.split() if w]
        b_dur = float(beat_durations[a_i]) if (beat_durations and a_i < len(beat_durations)) else (4.5 if a_i == 0 else 10.5)
        target_cuts = max(2, min(5, int(math.ceil(b_dur / 2.85))))

        if a_i < max_act:
            while len(grp) < target_cuts:
                k = len(grp)
                st_idx = min(max(0, len(ws) - 3), int(k * len(ws) / max(1, target_cuts)))
                phrase = " ".join(ws[st_idx : st_idx + 4]).rstrip(",.;:") if ws else _phrase_from_beat(beat_disp, 4)
                t_pick = ae_pool[(a_i * 2 + k) % len(ae_pool)]
                if grp and grp[-1].get("type") == t_pick:
                    t_pick = ae_pool[(a_i * 2 + k + 1) % len(ae_pool)]
                grp.append({
                    "act": a_i,
                    "type": t_pick,
                    "mode": "dark" if t_pick in ("neon_pill_grid", "chat_bubble_zoom", "caution_slam", "playlist_card") else "light",
                    "transition": TRANSITION_CYCLE[(a_i * 3 + k) % len(TRANSITION_CYCLE)],
                    "weight": 0.95,
                    "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                    "spoken_line": beat_disp[:190],
                    "headline": phrase,
                    "subtext": " ".join(ws[st_idx + 4 : st_idx + 9]).rstrip(",.;:") if len(ws) > st_idx + 4 else "",
                    "items": [w.rstrip(",.;:") for w in ws[st_idx : st_idx + 4]] if t_pick in ("neon_pill_grid", "step_checklist", "playlist_card") else None,
                })
        else:
            if not grp:
                cta_first = ae_pool[0] if ae_pool else "chat_bubble_zoom"
                grp.append({
                    "act": max_act, "type": cta_first, "mode": "dark", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7", "spoken_line": beat_disp[:190], "badge": "GIGNILO 24/7",
                    "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else "24/7 Scam-Screened Work",
                    "subtext": "Telegram • @GigniloBot • Bio Link",
                })
            if not any(s["type"] == "brand_outro" for s in grp):
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.80,
                    "spoken_anchor": "@GigniloBot", "spoken_line": beat_disp[:190],
                    "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY",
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
    avoid_recent_blueprints: list[str] | None = None,
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    stage = "script_si" if lang == "si" else "storyboard"
    bd = beat_durations or [4.5, 10.5, 12.0, 10.5, 9.5, 8.0]

    bp_id = pick_non_repeating_blueprint(avoid_recent_blueprints)
    bp = STRUCTURAL_BLUEPRINTS[bp_id]
    chosen_fmt = bp["format_id"]

    def _beat_line(i: int) -> str:
        dur = bd[i] if i < len(bd) else 10.0
        n_c = max(2, min(5, int(math.ceil(dur / 2.8))))
        return f"BEAT {i} ({acts[i].get('mood','story')} | {dur:.1f}s -> PLAN {n_c} FAST CUTS): {acts[i].get('display','')}"

    acts_story = "\n".join(_beat_line(i) for i in range(min(4, len(acts))))
    acts_cta = "\n".join(_beat_line(i) for i in range(4, len(acts)))

    # Pass 1: STRICTLY Story Beats 0, 1, 2, 3 ONLY (Zero GIGNILO bleed!)
    prompt_a = (
        f"PART 1 OF 2 — STRUCTURAL BLUEPRINT: `{bp_id}` (BEATS 0, 1, 2, 3 STORY ONLY!)\n"
        f"BLUEPRINT OPENER & STORY FLOW: {bp['story_guide']}\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}\n\n"
        f"{acts_story}\n\n"
        "RULES:\n"
        f"- MUST open Beat 0 with `{bp['opener']}` and follow the `{bp_id}` visual flow so this video looks completely different from previous renders!\n"
        "- Mix verified REAL photos/videos (`full_broll`, `media_card`, `social_post_card`, `clapper_filmstrip`, `dual_video_split`, `polaroid_stack` with exact English `entity_name` & `shot_mood`) with fast AE motion graphics!\n"
        "- STRICT: `act` MUST be 0, 1, 2, or 3 ONLY! NEVER put GIGNILO/work content in Beats 0-3! Put `spoken_anchor` on EVERY shot.\n"
        "- Invent a vivid story-matched `custom_palette`. Return compact valid JSON with `anim_style`, `custom_palette`, and `shots`."
    )
    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(3, int(s.get("act", 0))))

    # Pass 2: STRICTLY GIGNILO Bridge & CTA Beats 4, 5 ONLY — Following THIS Blueprint's Unique CTA Structure!
    prompt_b = (
        f"PART 2 OF 2 — STRUCTURAL BLUEPRINT: `{bp_id}` (BEATS 4 AND 5 GIGNILO CTA ONLY!)\n"
        f"BLUEPRINT CTA FLOW (FOLLOW THIS — DO NOT USE GENERIC TEMPLATES!): {bp['cta_guide']}\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | REAL JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"{acts_cta}\n\n"
        "RULES:\n"
        "- Strictly follow the BLUEPRINT CTA FLOW above so Beat 4-5 has a fresh structure unique to this video!\n"
        "- STRICT: `act` MUST be 4 or 5 ONLY! Put `spoken_anchor` on EVERY shot. End Beat 5 with `brand_outro`.\n"
        "- Return compact valid JSON with `shots`."
    )
    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 4))
        s["act"] = 5 if raw_a >= 5 or str(s.get("type") or "") == "brand_outro" else 4

    shots = normalize_studio_shots(
        shots_a + shots_b, acts, lang=lang, blueprint_id=bp_id, beat_durations=bd, story_topic=story_topic
    )
    log.info("🎬 V31 Pro Director: blueprint='%s' (fmt=%s, chrome=%s) | %d fast cuts!", bp_id, chosen_fmt, bp["show_chrome"], len(shots))
    meta = {
        "blueprint_id": bp_id,
        "format_id": chosen_fmt,
        "show_chrome": bool(bp["show_chrome"]),
        "ae_pool": list(bp["ae_pool"]),
        "anim_style": str(p1.get("anim_style") or "snappy_whip"),
        "custom_palette": p1.get("custom_palette") if isinstance(p1.get("custom_palette"), dict) else None,
    }
    return shots, meta
