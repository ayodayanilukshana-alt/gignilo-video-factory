"""
V26 Remotion Pro After-Effects Fast-Cut Director (`factory/director/studio_director.py`).
Combines the crisp visual polish of `MotionStudio` (`video_2`) with the ultra-snappy,
After-Effects motion graphics energy of `video_3` (10 brand-new `ProMotionShots` components):
  - `caution_slam`, `playlist_card`, `neon_pill_grid`, `chat_bubble_zoom`, `typing_notes`,
    `step_checklist`, `sparkle_pop`, `echo_wall`, `social_post_card`, `clapper_filmstrip`
  - PLUS real verified photos/videos (`full_broll`, `dual_video_split`, `polaroid_stack`,
    `media_card`, `media_mosaic`) & clean `bespoke_2d` (`clock`, `badge_burst`, `radar_scan`,
    `counter_dial`, `vortex`, `orbit_hub`, `shield_filter`)!
  - 2-Pass fast-cut planning -> 22–28 brisk cuts (1.8s – 3.0s each!), ZERO template monotony!
"""
import json
import logging
import math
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
    "sticker_hook",
    "stat_slam",
    "media_card",
    "full_broll",
    "media_mosaic",
    "route_map",
    "bar_compare",
    "growth_curve",
    "balance_scale",
    "magnifier_scan",
    "shield_filter",
    "compare_cards",
    "doc_highlight",
    "split_impact",
    "browser_compare",
    "timeline_steps",
    "dual_video_split",
    "polaroid_stack",
    "phone_notification",
    "quote_spotlight",
    "kinetic_marquee",
    "bespoke_2d",
    "bot_card",
    "brand_outro",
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

DIRECTOR_SYSTEM = """You are an elite After Effects Motion Graphics & Viral Documentary Director for Remotion `MotionStudio`.

YOUR SIGNATURE STYLE:
Fuse ultra-crisp documentary storytelling with **rapid-fire After Effects motion graphics** (1.8s–3.0s per cut — NEVER boring static slides or repetitive boxes!).

10 HIGH-ENERGY AFTER-EFFECTS MOTION GRAPHICS COMPONENTS (USE HEAVILY — 6 to 10 PER VIDEO!):
1. `"caution_slam"`: 3D tilted hero poster + sweeping yellow/black caution tape bars (`badge`, `headline`, `subtext`, `bg_word`). Explosive hook/shock reveal!
2. `"playlist_card"`: 3D tilted dark Spotify/tracklist UI with glowing active item (`badge`, `headline`, `items`: 3-4 short bullet items).
3. `"neon_pill_grid"`: Dark board with glowing neon capsules + spinning circular arrow buttons (`headline`, `items`: 3-4 punchy 1-2 word keywords!).
4. `"chat_bubble_zoom"`: Blurred 3D phone lockscreen with crisp glowing blue chat bubble popping (`app_name`, `headline`, `subtext`).
5. `"typing_notes"`: Clean light Apple Notes UI typing live with blinking amber cursor (`badge`, `headline`, `subtext`).
6. `"step_checklist"`: Clean white vertical stepper with glowing circular icon nodes lighting up step-by-step (`badge`, `items`: 3 concise points!).
7. `"sparkle_pop"`: Bright high-contrast flash with giant rotating neon 4-point stars around punchy black text (`headline`, `subtext`).
8. `"echo_wall"`: Full-screen repeating faded typography wall with ONLY the focal words flashing bold (`headline`, `highlight`).
9. `"social_post_card"`: Dark X/Social live composer card typing + embedded REAL photo/video + animated counters (`badge`, `headline`, `entity_name`, `media_query`, `media_kind`).
10. `"clapper_filmstrip"`: Camera viewfinder + film clapperboard + dropping 35mm film-negative photos + red underline (`badge`, `headline`, `subtext`, `entity_name`, `media_query`, `media_query_2`).

REAL PHOTOGRAPHY & EDITORIAL 2D COMPONENTS (MIX DYNAMICALLY WITH THE 10 ABOVE!):
- Real Verified Photos & HD Video: `"full_broll"`, `"dual_video_split"`, `"polaroid_stack"`, `"media_card"`, `"media_mosaic"` — whenever ANY real person, cricketer, temple, monument, stadium, city, or animal is mentioned, set exact English `"entity_name"` (e.g. `"Kusal Mendis"`, `"Virat Kohli"`, `"Sigiriya"`) AND `"shot_mood"` (`"mystery"|"loss"|"tension"|"triumph"|"action"|"history"`)!
- Editorial 2D Animations (`"bespoke_2d"`): `clock` (`speed: 2.8`, `label: "24/7"` ONLY when Beat 5 says `24/7`!), `badge_burst`, `radar_scan`, `counter_dial`, `vortex`, `orbit_hub`, `wave`.
- Editorial Accents: `"stat_slam"`, `"quote_spotlight"`, `"kinetic_marquee"`, `"split_impact"`, `"shield_filter"`, `"brand_outro"`.

CRITICAL RULES:
- NEVER repeat the same shot type back-to-back! NEVER use plain `quote_spotlight` / `stat_slam` more than 2 times in a video — use the 10 After Effects components + real photos instead!
- Set `"spoken_anchor"` (exact 2-3 words from that beat) on EVERY shot for razor-sharp audio sync!
- Invent a fresh story-matched `"custom_palette"` (`lightBg`, `darkBg`, `accent`, `accent2`, `danger`, `preferDark`).
- For `si`: Keep visible headlines punchy (3–6 words) in natural everyday Colombo Sinhala (keep `Remote Jobs`, `Video Editing`, `Graphic Design`, `Web Dev`, `Telegram`, `@GigniloBot`, `24/7`, `Bio Link` in English — ZERO Amu Sinhala!).

RETURN ONLY COMPACT VALID JSON:
{
  "anim_style": "snappy_whip|kinetic_punch|cinema_drift",
  "custom_palette": {"lightBg":"#F5EFE6","darkBg":"#081214","accent":"#22C55E","accent2":"#38BDF8","danger":"#F43F5E","preferDark":true},
  "shots": [
    {"act":0,"type":"caution_slam","mode":"dark","transition":"hard","spoken_anchor":"exact words","badge":"ALERT","headline":"...","subtext":"..."}
  ]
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
            clean["label"] = _clean_text(str(clean["label"]), lang)[:32]
        if clean.get("sublabel"):
            clean["sublabel"] = _clean_text(str(clean["sublabel"]), lang)[:44]
        if isinstance(clean.get("items"), list):
            clean["items"] = [_clean_text(str(x), lang)[:22] for x in clean["items"][:6] if str(x).strip()]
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
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\n\nReturn compact single-line valid JSON only. Zero markdown."}],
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
    beat_durations: list[float] | None = None,
    story_topic: str = "",
) -> list[dict]:
    max_act = max(0, len(acts) - 1)
    cleaned: list[dict] = []
    prev_t = ""
    wiki_used = False
    used_queries: set[str] = set()
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary"

    for i, item in enumerate(raw_shots[:34]):
        sh = dict(item) if isinstance(item, dict) else {}
        st = str(sh.get("type") or "sparkle_pop")
        if st not in VALID_SHOT_TYPES:
            st = "sparkle_pop"
        if st == prev_t and st not in ("bespoke_2d", "brand_outro"):
            st = "echo_wall" if st != "echo_wall" else "neon_pill_grid"
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        if act_i < max_act and st in ("bot_card", "brand_outro"):
            sh["type"] = "sparkle_pop"
            st = "sparkle_pop"
        sh["act"] = act_i
        sh["weight"] = max(0.65, min(1.30, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark" if i % 2 == 0 else "light"
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        if st == "bespoke_2d":
            layers = _sanitize_2d_layers(sh.get("canvas_layers") or [], lang)
            if not layers:
                if act_i == max_act:
                    layers = [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 2.8, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}]
                else:
                    layers = [{"kind": "counter_dial", "x": 450, "y": 320, "r": 175, "targetPct": 90, "color": "accent", "label": "LIVE"}]
            sh["canvas_layers"] = layers

        for fld in ("badge", "headline", "highlight", "subtext", "stat_label", "top_label", "bottom_label", "caption_1", "caption_2", "bubble_text"):
            if sh.get(fld):
                sh[fld] = _clean_text(sh[fld], lang)
        if isinstance(sh.get("items"), list):
            sh["items"] = [_clean_text(str(x), lang)[:40] for x in sh["items"][:5] if str(x).strip()]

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
        if st not in ("brand_outro", "bot_card") and not str(sh.get("headline") or "").strip():
            sh["headline"] = _phrase_from_beat(beat_disp, 5)

        if st in MEDIA_SHOT_TYPES and not sh.get("media_query") and not sh.get("entity_name") and not sh.get("use_source_image"):
            sh["media_query"] = f"{q_topic}"
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # Top up any long beat so every cut stays ultra-snappy (1.8s–3.0s) using Video_3 AE Motion Graphics!
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    ae_pad_cycle = ["sparkle_pop", "typing_notes", "neon_pill_grid", "echo_wall", "chat_bubble_zoom", "step_checklist"]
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
                t_pick = ae_pad_cycle[(a_i * 2 + k) % len(ae_pad_cycle)]
                if grp and grp[-1].get("type") == t_pick:
                    t_pick = ae_pad_cycle[(a_i * 2 + k + 1) % len(ae_pad_cycle)]
                sh_new = {
                    "act": a_i,
                    "type": t_pick,
                    "mode": "dark" if t_pick in ("neon_pill_grid", "chat_bubble_zoom") else "light",
                    "transition": TRANSITION_CYCLE[(a_i * 3 + k) % len(TRANSITION_CYCLE)],
                    "weight": 0.95,
                    "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                    "headline": phrase,
                    "subtext": " ".join(ws[st_idx + 4 : st_idx + 9]).rstrip(",.;:") if len(ws) > st_idx + 4 else "",
                    "items": [w.rstrip(",.;:") for w in ws[st_idx : st_idx + 4]] if t_pick in ("neon_pill_grid", "step_checklist") else None,
                }
                grp.append(sh_new)
        else:
            if not grp:
                grp.append({
                    "act": max_act, "type": "bespoke_2d", "mode": "dark", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7", "badge": "ALWAYS LIVE",
                    "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else "24/7 Scam-Screened Work",
                    "canvas_layers": [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 2.8, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}],
                })
            if len(grp) < 2:
                grp.append({
                    "act": max_act, "type": "chat_bubble_zoom", "mode": "dark", "transition": "zoom-punch", "weight": 0.9,
                    "spoken_anchor": "@GigniloBot", "app_name": "Telegram • @GigniloBot",
                    "headline": "Search @GigniloBot" if lang != "si" else "Telegram එකේ @GigniloBot Search කරන්න",
                    "subtext": "Bio Link • Free Join",
                })
            if not any(s["type"] == "brand_outro" for s in grp):
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.80,
                    "spoken_anchor": "apply", "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY",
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
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    stage = "script_si" if lang == "si" else "storyboard"
    bd = beat_durations or [4.5, 11.0, 12.5, 11.0, 10.0, 8.0]

    def _beat_line(i: int) -> str:
        dur = bd[i] if i < len(bd) else 10.0
        n_c = max(2, min(5, int(math.ceil(dur / 2.75))))
        return f"BEAT {i} ({acts[i].get('mood','story')} | {dur:.1f}s -> PLAN {n_c} FAST AE CUTS): {acts[i].get('display','')}"

    acts_a = "\n".join(_beat_line(i) for i in range(min(3, len(acts))))
    acts_b = "\n".join(_beat_line(i) for i in range(3, len(acts)))

    prompt_a = (
        f"PART 1 OF 2 — FAST-CUT AFTER EFFECTS + REAL PHOTO STORYBOARD FOR BEATS 0, 1, 2!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}\n\n"
        f"{acts_a}\n\n"
        "RULES:\n"
        "- Follow exact cut count per beat above (1.8s–3.0s per cut — snappy After Effects rhythm!).\n"
        "- Mix REAL verified photo/video shots (`full_broll`, `polaroid_stack`, `dual_video_split`, `social_post_card`, `clapper_filmstrip` with exact English `entity_name` & `shot_mood`) with high-energy AE motion graphics (`caution_slam`, `playlist_card`, `neon_pill_grid`, `typing_notes`, `sparkle_pop`, `echo_wall`, `bespoke_2d` [`counter_dial`/`radar_scan`/`vortex`])!\n"
        "- NEVER put GIGNILO logos/orbits in Beats 0-2! Put exact `spoken_anchor` on every shot.\n"
        "- Return compact valid JSON with `anim_style`, `custom_palette`, and `shots` (act 0, 1, or 2)."
    )
    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(2, int(s.get("act", 0))))

    prompt_b = (
        f"PART 2 OF 2 — FAST-CUT AFTER EFFECTS STORYBOARD FOR BEATS 3, 4, 5!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | STORY: {story_topic}\n"
        f"REAL JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"{acts_b}\n\n"
        "RULES:\n"
        "- Beat 3 (Story Twist/Payoff): dramatic mix of real photo (`clapper_filmstrip` / `social_post_card` / `full_broll`) + `sparkle_pop` or `echo_wall`!\n"
        "- Beat 4 (GIGNILO Offer): rapid AE motion graphics! e.g. `step_checklist` (`items`: 3 clear GIGNILO benefits) -> `bespoke_2d` `badge_burst` (`NO SKILL? OK!`, `items: [\"Remote Jobs\",\"Video Editing\",\"Graphic Design\",\"Web Dev\",\"Bounties\"]`) -> `neon_pill_grid` or `typing_notes`!\n"
        "- Beat 5 (CTA): `bespoke_2d` fast-spinning `clock` (`speed: 2.8`, `label: \"24/7\"`, `spoken_anchor: \"24/7\"`) -> `chat_bubble_zoom` (`app_name: \"Telegram • @GigniloBot\"`, `spoken_anchor: \"@GigniloBot\"`) -> crisp `brand_outro`!\n"
        "- Put `spoken_anchor` on EVERY shot. Return compact valid JSON with `shots` (act 3, 4, or 5)."
    )
    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 3))
        s["act"] = raw_a if 3 <= raw_a <= 5 else max(3, min(5, raw_a + 3))

    shots = normalize_studio_shots(shots_a + shots_b, acts, lang=lang, beat_durations=bd, story_topic=story_topic)
    ae_cnt = sum(1 for s in shots if s["type"] in PRO_MOTION_TYPES or s["type"] == "bespoke_2d")
    log.info("🎬 V26 Remotion AE Director planned %d snappy cuts (%d AE motion-graphics shots)!", len(shots), ae_cnt)
    meta = {
        "format_id": format_id,
        "anim_style": str(p1.get("anim_style") or "snappy_whip"),
        "custom_palette": p1.get("custom_palette") if isinstance(p1.get("custom_palette"), dict) else None,
    }
    return shots, meta
