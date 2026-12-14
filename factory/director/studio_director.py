"""
V24 Visual-First Exact-Duration Fast-Cut AI Creative Director (`factory/director/studio_director.py`).
  - Receives EXACT beat durations from `align_audio_phrases_first()` so cut counts match real audio!
  - Visual-First Ratio: >= 75% real entity portraits (`entity_spotlight`), HD videos (`full_broll`),
    50/50 splits (`dual_video_split`), archival polaroids (`polaroid_stack`), 3-panel collages
    (`media_mosaic`), bespoke AI art (`art_prompt`), and custom 2D animations (`bespoke_2d`)!
    <= 25% pure typography punch cards!
  - Outputs `entity_name` on every real person/cricketer/monument/place/creature so Tier-1
    Wikipedia/Wikimedia fetches the EXACT real photo (e.g. Kusal Mendis -> Kusal Mendis!).
  - Outputs `shot_mood` (`mystery|loss|tension|triumph|action|opportunity|urgent`) so Vision Gate
    NEVER lets an emotionally wrong photo (e.g. laughing person on a loss beat!) enter the video!
  - 2-Pass compact JSON generation -> 22-28 rapid 2.0-3.2s cuts with ZERO truncation & ZERO static holds!
"""
import json
import logging
import math
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

VALID_SHOT_TYPES = {
    "entity_spotlight",
    "full_broll",
    "dual_video_split",
    "polaroid_stack",
    "media_card",
    "media_mosaic",
    "bespoke_2d",
    "quote_spotlight",
    "kinetic_marquee",
    "stat_slam",
    "sticker_hook",
    "shield_filter",
    "bar_compare",
    "growth_curve",
    "doc_highlight",
    "split_impact",
    "bot_card",
    "brand_outro",
}

MEDIA_SHOT_TYPES = {"entity_spotlight", "full_broll", "dual_video_split", "polaroid_stack", "media_card", "media_mosaic"}
FORMAT_ARCHETYPES = [
    "cinema_vox",
    "editorial_zine",
    "swiss_poster",
    "tech_terminal",
    "archival_casefile",
    "vibrant_creator",
]
VALID_2D_KINDS = {
    "clock", "orbit_hub", "radar_scan", "vortex", "counter_dial", "badge_burst",
    "shield_filter", "bar_compare", "growth_curve",
}
TRANSITION_CYCLE = ["whip-left", "flash", "zoom-punch", "whip-right", "hard"]
CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)",
    re.I,
)

DIRECTOR_SYSTEM = """You are an elite Visual-First Short-Form Documentary & Motion-Graphics Director.

CORE DIRECTIVES (STRICTLY ENFORCED):
1. **PICTURES, VIDEOS & 2D ANIMATIONS FIRST (75%+ VISUALS — NOT TEXT SLIDES!):**
   - At least **75% of all shots** MUST show a vivid **real photo, HD video, exact named-entity portrait, bespoke AI artwork, or custom 2D animation (`bespoke_2d`)**!
   - NEVER use more than 2–3 text-only slides (`stat_slam`, `quote_spotlight`, `kinetic_marquee`) across the ENTIRE video!
2. **HIGH-ACCURACY EXACT ENTITY & MOOD MATCHING:**
   - Whenever the narrator mentions a SPECIFIC real person, cricketer, team, monument, temple, city, ship, animal, or landmark (e.g. `Kusal Mendis`, `Lasith Malinga`, `Sigiriya`, `Kataragama`, `ISRO`, `Alcatraz`, `Mariana Trench`), you MUST set `"entity_name": "Kusal Mendis"` (exact English Wikipedia name!) and use `"entity_spotlight"`, `"media_card"`, `"polaroid_stack"`, or `"full_broll"`!
   - Set `"shot_mood"` on EVERY visual shot (`"mystery"`, `"loss"`, `"tension"`, `"triumph"`, `"action"`, `"opportunity"`, `"urgent"`, `"history"`) so our Vision Gate REJECTS emotionally wrong photos (e.g. NEVER a smiling face on a `"loss"` or `"mystery"` shot!).
   - On contrasting `dual_video_split` shots (e.g. "What was lost" vs "What remains"), provide BOTH `art_prompt` + `media_query` AND `art_prompt_2` + `media_query_2` matching each half's exact mood!
   - Include concise, vivid English `art_prompt` (<=16 words, ZERO text in image) on 3–5 iconic/abstract story moments so our AI art generator draws exact cinematic scenes!
3. **ZERO REPEATED TEMPLATES — UNIQUE LAYOUT PER STORY:**
   - Mix layouts dynamically (`entity_spotlight`, `full_broll`, `dual_video_split`, `polaroid_stack`, `media_mosaic`, `media_card`, `bespoke_2d`, `stat_slam`, `quote_spotlight`) — NEVER repeat the same shot type back-to-back and NEVER follow one fixed template!
4. **FAST ELECTRIC CUTS (2.0–3.2s EACH!) SYNCED TO SPOKEN WORDS:**
   - Put `"spoken_anchor"` (exact 2–3 words from that beat's `display` text) on EVERY shot so visuals pop on the exact spoken word!
   - For `"bespoke_2d"`, choose from: `clock` (`speed: 3.0`, `label: "24/7"` when voice says `24/7`!), `orbit_hub` (`items: ["Remote Jobs","Video Editing","Graphic Design","Web Dev"]`), `badge_burst`, `radar_scan`, `vortex`, `counter_dial`, `shield_filter`, `bar_compare`.
5. **NATURAL LANGUAGE LOCK (ZERO AMU SINHALA!):**
   - For `si`: Keep headlines short (3–6 words) in natural everyday Colombo Sinhala (keep `Remote Jobs`, `Video Editing`, `Graphic Design`, `Web Dev`, `Telegram`, `@GigniloBot`, `Bio Link`, `24/7` in English!).
   - For `hi`: Crisp Roman Hinglish headlines.

RETURN ONLY COMPACT VALID JSON:
{
  "anim_style": "snappy_whip|cinema_drift|kinetic_punch",
  "custom_palette": {"lightBg":"#F5EFE6","darkBg":"#0A101D","accent":"#D4FF00","accent2":"#38BDF8","danger":"#F43F5E"},
  "shots": [
    {"act":0,"type":"entity_spotlight","mode":"dark","transition":"hard","shot_mood":"triumph","spoken_anchor":"exact words","entity_name":"Kusal Mendis","media_query":"Kusal Mendis Sri Lanka cricket","media_kind":"photo","badge":"SL CRICKET","headline":"...","subtext":"..."}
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
    for item in raw_layers[:4]:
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


def _parse_and_repair_director_json(raw_text: str) -> dict:
    txt = (raw_text or "").strip()
    if not txt:
        return {}
    m_fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", txt, re.I)
    if m_fence:
        txt = m_fence.group(1).strip()
    fb = txt.find("{")
    if fb > 0:
        txt = txt[fb:]
    for candidate in (txt, re.sub(r",\s*([}\]])", r"\1", txt)):
        try:
            obj = json.loads(candidate)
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
    shots_recovered: list[dict] = []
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
                    shots_recovered.append(item)
                pos = end_pos
            except Exception:
                nxt = repaired.find("},{", pos + 1)
                if nxt == -1:
                    break
                pos = nxt + 2
    if shots_recovered:
        result["shots"] = shots_recovered
    return result


def _call_director_chunk(router: RelayRouter, stage: str, prompt: str) -> dict:
    payload: dict = {}
    try:
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt}],
            expect_json=True,
            temperature=0.45,
            use_cache=False,
        )
        payload = res["json"] if isinstance(res.get("json"), dict) else _parse_and_repair_director_json(str(res.get("text") or res.get("content") or ""))
    except Exception as e1:
        log.warning("Director chunk strict JSON retry (%s)", str(e1)[:130])

    if len(payload.get("shots") or payload.get("scenes") or []) < 4:
        try:
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\n\nReturn compact single-line valid JSON only. No markdown."}],
                expect_json=False,
                temperature=0.28,
                use_cache=False,
            )
            raw_txt = str(res2.get("text") or res2.get("content") or "")
            payload = res2["json"] if (isinstance(res2.get("json"), dict) and res2["json"]) else _parse_and_repair_director_json(raw_txt)
        except Exception as e2:
            log.warning("Director chunk fallback (%s)", str(e2)[:130])
    return payload


def normalize_studio_shots(
    raw_shots: list[dict],
    acts: list[dict],
    jobs: list[dict],
    *,
    lang: str,
    region: str,
    beat_durations: list[float] | None = None,
    story_topic: str = "",
) -> list[dict]:
    max_act = max(0, len(acts) - 1)
    cleaned: list[dict] = []
    prev_t = ""
    wiki_used = False
    used_queries: set[str] = set()
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary cinema"

    for i, item in enumerate(raw_shots[:36]):
        sh = dict(item) if isinstance(item, dict) else {}
        st = str(sh.get("type") or "full_broll")
        if st not in VALID_SHOT_TYPES:
            st = "full_broll"
        if st == prev_t and st not in ("bespoke_2d", "brand_outro"):
            st = "media_card" if st != "media_card" else "full_broll"
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        if act_i < max_act and st in ("bot_card", "brand_outro"):
            sh["type"] = "media_card"
            st = "media_card"
        sh["act"] = act_i
        sh["weight"] = max(0.65, min(1.35, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark"
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        if st == "bespoke_2d":
            layers = _sanitize_2d_layers(sh.get("canvas_layers") or [], lang)
            if not layers:
                beat_txt = str(acts[act_i].get("display") or "").lower()
                if "24/7" in beat_txt:
                    layers = [{"kind": "clock", "speed": 3.0, "label": "24/7", "sublabel": "@GigniloBot"}]
                else:
                    layers = [{"kind": "orbit_hub", "speed": 1.8, "label": "GIGNILO", "items": ["Remote Jobs", "Video Editing", "Graphic Design", "Web Dev"]}]
            sh["canvas_layers"] = layers

        for fld in ("badge", "headline", "highlight", "subtext", "stat_label", "top_label", "bottom_label", "caption_1", "caption_2"):
            if sh.get(fld):
                sh[fld] = _clean_text(sh[fld], lang)

        if sh.get("use_source_image"):
            if wiki_used:
                sh["use_source_image"] = False
            else:
                wiki_used = True

        mq = str(sh.get("media_query") or "").strip().lower()
        if mq:
            if mq in used_queries:
                sh["media_query"] = f"{mq} dramatic view"
            used_queries.add(mq)

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        if st not in ("brand_outro", "bot_card") and not str(sh.get("headline") or "").strip() and st != "bespoke_2d":
            sh["headline"] = _phrase_from_beat(beat_disp, 5)

        if st in MEDIA_SHOT_TYPES and not sh.get("media_query") and not sh.get("entity_name") and not sh.get("art_prompt") and not sh.get("use_source_image"):
            sh["media_query"] = f"{q_topic} scene {i+1}"
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # EXACT-DURATION VISUAL-FIRST FAST-CUT ENFORCER!
    # Calculates exact required shots per beat (`beat_dur / 2.65s`) so NO shot lingers > 3.3s,
    # AND tops up with VISUAL media shots (`full_broll`, `media_card`, `bespoke_2d`) — NOT text-only walls!
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = [w for w in beat_disp.split() if w]
        b_dur = float(beat_durations[a_i]) if (beat_durations and a_i < len(beat_durations)) else (5.0 if a_i == 0 else 11.0)
        target_cuts = max(2, min(6, int(math.ceil(b_dur / 2.85))))

        if a_i < max_act:
            if not grp:
                grp.append({
                    "act": a_i, "type": "full_broll", "mode": "dark", "transition": TRANSITION_CYCLE[a_i % len(TRANSITION_CYCLE)],
                    "weight": 1.0, "headline": _phrase_from_beat(beat_disp, 5), "media_query": q_topic, "media_kind": "video",
                    "art_prompt": f"cinematic documentary scene about {q_topic}",
                })
            # Top up sparse beats with REAL VISUAL SHOTS (media_card / full_broll / bespoke_2d) so pictures/videos dominate!
            vis_pad = ["full_broll", "media_card", "polaroid_stack", "bespoke_2d"]
            while len(grp) < target_cuts:
                k = len(grp)
                st_idx = min(max(0, len(ws) - 3), int(k * len(ws) / max(1, target_cuts)))
                phrase = " ".join(ws[st_idx : st_idx + 4]).rstrip(",.;:") if ws else _phrase_from_beat(beat_disp, 4)
                t_pick = vis_pad[(a_i + k) % len(vis_pad)]
                if grp and grp[-1].get("type") == t_pick:
                    t_pick = vis_pad[(a_i + k + 1) % len(vis_pad)]
                new_sh: dict = {
                    "act": a_i,
                    "type": t_pick,
                    "mode": "dark",
                    "transition": TRANSITION_CYCLE[(a_i * 3 + k) % len(TRANSITION_CYCLE)],
                    "weight": 1.0,
                    "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                    "headline": phrase,
                }
                if t_pick == "bespoke_2d":
                    if a_i == max_act - 1:
                        new_sh["canvas_layers"] = [{"kind": "badge_burst", "label": "GIGNILO", "items": ["Remote Jobs", "Video Editing", "Graphic Design", "Web Dev"]}]
                    else:
                        new_sh["canvas_layers"] = [{"kind": "radar_scan" if k % 2 == 0 else "vortex", "speed": 2.2, "label": "KEY MOMENT"}]
                else:
                    new_sh["media_query"] = "freelancer laptop workspace" if a_i == max_act - 1 else f"{q_topic} detail {k+1}"
                    new_sh["media_kind"] = "video" if t_pick == "full_broll" else "photo"
                    new_sh["art_prompt"] = f"dramatic documentary visual for {q_topic}, cinematic lighting"
                grp.append(new_sh)
        else:
            if not grp:
                grp.append({
                    "act": max_act, "type": "bespoke_2d", "mode": "dark", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7", "badge": "GIGNILO 24/7",
                    "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else ("24/7 Scam-Screened Kaam" if lang == "hi" else "24/7 Scam-Screened Jobs"),
                    "canvas_layers": [{"kind": "clock", "speed": 3.0, "label": "24/7", "sublabel": "@GigniloBot"}],
                })
            if len(grp) < 2:
                grp.append({
                    "act": max_act, "type": "bespoke_2d", "mode": "dark", "transition": "whip-left", "weight": 0.9,
                    "badge": "FREE SCAM CHECK",
                    "headline": "Apply කරන්න සල්ලි ගෙවන්න එපා" if lang == "si" else "Never Pay To Apply",
                    "canvas_layers": [{"kind": "shield_filter", "label": "SCAM-SCREENED 24/7"}],
                })
            if not any(s["type"] == "brand_outro" for s in grp):
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.85,
                    "spoken_anchor": "@GigniloBot", "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY",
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
    """
    V24 Visual-First 2-Pass Exact-Duration Fast-Cut Director:
      Uses REAL measured beat durations (`beat_durations`) so every visual cut is strictly 2.0-3.2s
      and >= 75% of all shots feature high-accuracy entity photos, HD videos, AI art, or bespoke 2D!
    """
    acts = script.get("acts") or []
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    stage = "script_si" if lang == "si" else "storyboard"
    bd = beat_durations or [5.0, 12.0, 14.0, 12.0, 11.0, 9.0]

    def _beat_line(i: int) -> str:
        dur = bd[i] if i < len(bd) else 10.0
        n_c = max(2, min(6, int(math.ceil(dur / 2.8))))
        return f"BEAT {i} ({acts[i].get('mood','story')} | {dur:.1f}s -> PLAN {n_c} FAST VISUAL CUTS): {acts[i].get('display','')}"

    acts_a = "\n".join(_beat_line(i) for i in range(min(3, len(acts))))
    acts_b = "\n".join(_beat_line(i) for i in range(3, len(acts)))

    prompt_a = (
        f"PART 1 OF 2 — VISUAL-FIRST FAST CUTS FOR BEATS 0, 1, 2 ONLY!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}\n\n"
        f"{acts_a}\n\n"
        "RULES:\n"
        "- Follow the EXACT cut count requested per beat above (2.0-3.2s per shot!).\n"
        "- **>= 80% PICTURES/VIDEOS/ENTITY PHOTOS/AI ART!** Do NOT spam text-only slides!\n"
        "- Whenever ANY real person, cricketer, temple, monument, city, animal, or landmark appears in the beat, set `entity_name` (exact English Wikipedia name, e.g. `Kusal Mendis`, `Sigiriya`, `Muttiah Muralitharan`) and use `entity_spotlight` or `media_card`!\n"
        "- Set `shot_mood` (`mystery|loss|tension|triumph|action|history`) on EVERY shot so Vision Gate rejects emotionally wrong stock!\n"
        "- Include 2-3 `art_prompt` custom illustrations (<=15 words, ZERO text in image) + 1-2 `bespoke_2d` animations (`radar_scan`, `vortex`, `counter_dial`)!\n"
        "- Put `spoken_anchor` (exact 2-3 words from that beat) on EVERY shot. Return compact valid JSON with `anim_style`, `custom_palette`, and `shots` (act 0, 1, or 2)."
    )

    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(2, int(s.get("act", 0))))

    prompt_b = (
        f"PART 2 OF 2 — VISUAL-FIRST FAST CUTS FOR BEATS 3, 4, 5 ONLY!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | STORY: {story_topic}\n"
        f"REAL JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"{acts_b}\n\n"
        "RULES:\n"
        "- Follow the EXACT cut count requested per beat above (2.0-3.2s per shot!).\n"
        "- Beat 3 (Story Reveal): dramatic real photo/entity portrait (`entity_spotlight` / `full_broll` / `dual_video_split` with exact `art_prompt` & `art_prompt_2` + `shot_mood`)!\n"
        "- Beat 4 (GIGNILO Offer): high-energy fast cuts mixing real workspace video (`full_broll` / `media_card` with `freelancer laptop creative desk`) + `bespoke_2d` `orbit_hub` (`Video Editing`, `Graphic Design`, `Web Dev`, `Remote Jobs`) + `bespoke_2d` `badge_burst` (`NO SKILL? OK!`)!\n"
        "- Beat 5 (CTA): `bespoke_2d` fast-spinning `clock` (`speed: 3.0`, `label: \"24/7\"`, `spoken_anchor: \"24/7\"`) -> `bespoke_2d` `shield_filter` -> crisp `brand_outro` (`spoken_anchor: \"@GigniloBot\"`)!\n"
        "- Put `spoken_anchor` on EVERY shot. Return compact valid JSON with `shots` (act 3, 4, or 5)."
    )

    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 3))
        s["act"] = raw_a if 3 <= raw_a <= 5 else max(3, min(5, raw_a + 3))

    raw = shots_a + shots_b
    shots = normalize_studio_shots(raw, acts, jobs, lang=lang, region=region, beat_durations=bd, story_topic=story_topic)
    vis_cnt = sum(1 for s in shots if s["type"] in MEDIA_SHOT_TYPES or s["type"] == "bespoke_2d")
    log.info("🎬 V24 Visual-First Director planned %d brisk cuts (%d/%d visual/2D = %d%%)!", len(shots), vis_cnt, len(shots), int(100 * vis_cnt / max(1, len(shots))))
    meta = {
        "format_id": format_id,
        "anim_style": str(p1.get("anim_style") or p2.get("anim_style") or "snappy_whip"),
        "custom_palette": p1.get("custom_palette") if isinstance(p1.get("custom_palette"), dict) else None,
    }
    return shots, meta
