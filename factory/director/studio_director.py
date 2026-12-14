"""
V25 Zero-Template Ad-Agency Creative Director (`factory/director/studio_director.py`).
  - Invents a fresh per-video `visual_identity` (`bg_style`, `frame_style`, `caption_style`, `outro_style`,
    `custom_palette`) so NO two videos share the same template!
  - ZERO hardcoded `hardcoded orbit`, ZERO `hardcoded radar`, ZERO repetitive `clock` templates!
  - For every `ai_animation` shot (2-4 per video), calls an AI Motion Coder in parallel to write a
    100% UNIQUE Python `draw_scene(draw, W, H, p, t, theme, draw_text)` animation tailored specifically
    to THAT exact spoken phrase (dry-run verified before rendering!).
  - Visual-First Ratio: >= 80% real entity portraits, HD b-roll videos, bespoke AI art, and custom AI 2D animations!
"""
from concurrent.futures import ThreadPoolExecutor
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
    "ai_animation",
    "quote_spotlight",
    "kinetic_marquee",
    "stat_slam",
    "brand_outro",
}

MEDIA_SHOT_TYPES = {"entity_spotlight", "full_broll", "dual_video_split", "polaroid_stack", "media_card", "media_mosaic"}
FORMAT_ARCHETYPES = ["cinema_vox", "editorial_zine", "swiss_poster", "tech_terminal", "archival_casefile", "vibrant_creator"]
TRANSITION_CYCLE = ["whip-left", "flash", "zoom-punch", "whip-right", "hard"]
CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)",
    re.I,
)

DIRECTOR_SYSTEM = """You are an elite Ad-Agency Film & Motion Director designing a 100% UNIQUE vertical video storyboard.

STRICT ANTI-TEMPLATE RULES:
1. **DESIGN A FRESH `visual_identity` FOR THIS SPECIFIC STORY:**
   Pick a cohesive look matching THIS story's topic & mood:
   - `bg_style`: `"cinema_noir"` | `"paper_editorial"` | `"bold_colorblock"` | `"gradient_aurora"` | `"newspaper_archive"` | `"minimal_studio"`
   - `frame_style`: `"full_bleed"` | `"editorial_shadow"` | `"sharp_swiss"` | `"film_strip"`
   - `caption_style`: `"clean_stroke"` | `"highlight_bar"` | `"tiktok_pop"` | `"cinema_sub"`
   - `outro_style`: `"kinetic_poster"` | `"minimal_banner"` | `"split_card"` | `"cinema_end"`
   - `custom_palette`: 5 vivid story-matched hex colors (`lightBg`, `darkBg`, `accent`, `accent2`, `danger`).
2. **80%+ REAL PICTURES, HD VIDEOS, BESPOKE AI ART & CUSTOM AI 2D ANIMATIONS (MAX 2 TEXT-ONLY SLIDES!):**
   - Use `"entity_spotlight"` + exact English `"entity_name"` whenever a real person, cricketer, monument, temple, city, or landmark is named!
   - Use `"full_broll"`, `"media_card"`, `"dual_video_split"` (MUST have TWO different subjects in `art_prompt`+`media_query` AND `art_prompt_2`+`media_query_2`!), `"polaroid_stack"` (two different subjects!), `"media_mosaic"` (3 different subjects!).
   - Provide a vivid, specific English `"art_prompt"` (<=16 words, ZERO text in image) whenever stock footage won't accurately depict the scene!
   - Set `"shot_mood"` (`"mystery"|"loss"|"tension"|"triumph"|"action"|"history"|"opportunity"|"urgent"`) on EVERY visual shot so Vision Gate rejects mismatched emotions!
3. **CUSTOM ON-THE-FLY `"ai_animation"` (2 TO 4 PER VIDEO — ZERO REPEATED TEMPLATES!):**
   - For moments where a custom bespoke 2D motion graphic beats a photo (e.g., animated trajectory, boiling volcano cross-section, spinning 24/7 clock or day-night cycle, editing timeline + design wheel + code brackets for freelance skills, radar sweep, scoreboard flip), set `"type": "ai_animation"` AND write a concrete `"animation_brief"` describing EXACTLY what 2D vector animation to draw for THAT spoken phrase!
   - NEVER request the same animation twice in one video!
4. **FAST CUTS (2.2–3.5s EACH!) + EXACT `"spoken_anchor"` (2–3 exact words from that beat) ON EVERY SHOT!**
5. **NATURAL LANGUAGE LOCK:** For `si`, keep headlines concise (3–6 words) in everyday Colombo Sinhala (keep `Remote Jobs`, `Video Editing`, `Graphic Design`, `Web Dev`, `Telegram`, `@GigniloBot`, `24/7`, `Bio Link` in English!).

RETURN ONLY COMPACT VALID JSON:
{
  "visual_identity": {"bg_style":"gradient_aurora","frame_style":"editorial_shadow","caption_style":"clean_stroke","outro_style":"kinetic_poster"},
  "custom_palette": {"lightBg":"#F5EFE6","darkBg":"#0B1320","accent":"#F59E0B","accent2":"#38BDF8","danger":"#E11D48"},
  "shots": [
    {"act":0,"type":"full_broll","mode":"dark","transition":"hard","shot_mood":"mystery","spoken_anchor":"exact words","art_prompt":"...","media_query":"...","media_kind":"video","badge":"...","headline":"..."}
  ]
}
"""

MOTION_CODER_SYSTEM = """You are an elite Python Pillow 2D Motion Graphics Artist writing a single self-contained animated scene function for a 1080x1920 vertical video!

WRITE EXACTLY ONE PYTHON FUNCTION with this EXACT signature:
```python
def draw_scene(draw, W, H, p, t, theme, draw_text):
```

AVAILABLE VARIABLES & HELPERS (NO IMPORTS ALLOWED — these are pre-injected!):
- `draw`: PIL `ImageDraw.Draw` on an RGBA overlay (`1080 x 1920`). Safe visual zone: `x in 80..1000`, `y in 220..1360` (keep `y > 1420` EMPTY for subtitles!).
- `W` = `1080`, `H` = `1920`.
- `p`: float `0.0 -> 1.0` (normalized shot progress).
- `t`: float seconds elapsed in this shot (`0.0 -> ~3.2s`).
- `theme`: dict with RGB tuples `theme["accent"]`, `theme["accent2"]`, `theme["danger"]`, `theme["darkBg"]`, `theme["lightBg"]`, `theme["inkDark"]`, `theme["inkLight"]`.
- Helpers: `sin`, `cos`, `pi`, `radians`, `sqrt`, `ease_out(x)`, `ease_in_out(x)`, `lerp(a, b, t)`, `clamp(v, lo, hi)`, `rgba(rgb_tuple, alpha_0_to_255)`.
- `draw_text(x, y, text, size=44, color=theme["inkDark"], align="center", max_w=860, stroke=0)` — renders mixed Sinhala/Hindi/English cleanly with ZERO tofu boxes!

DESIGN RULES:
1. Build a **RICH, BOLD, ANIMATED 2D VECTOR ILLUSTRATION** matching the `ANIMATION BRIEF` (draw real recognizable vector shapes using `ellipse`, `rounded_rectangle`, `polygon`, `line`, `arc`, `pieslice` with glowing layered alpha fills `rgba(col, 45)` + crisp outlines + smooth motion driven by `p` and `t`!).
2. Keep code concise (22–48 lines), clean, bug-free, with `int(...)` coordinates and safe bounds (`x1 > x0`, `y1 > y0` for every rectangle/ellipse!).
3. Return ONLY raw Python code starting with `def draw_scene(...)` — NO markdown explanations!"""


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
    for k in ("visual_identity", "custom_palette"):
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


def _generate_motion_code_for_shot(router: RelayRouter, shot: dict, story_topic: str, lang: str) -> str:
    """Asks LLM to write bespoke Python `draw_scene(...)` 2D motion code for THIS exact shot!"""
    brief = str(shot.get("animation_brief") or shot.get("headline") or story_topic).strip()
    hl = str(shot.get("headline") or "").strip()
    sub = str(shot.get("subtext") or "").strip()
    user_p = (
        f"STORY: {story_topic} | LANGUAGE: {lang}\n"
        f"HEADLINE TO DISPLAY: {hl}\n"
        f"SUBTEXT: {sub}\n"
        f"ANIMATION BRIEF (draw this exact custom 2D motion graphic!): {brief}\n\n"
        "Write clean, creative, animated `def draw_scene(draw, W, H, p, t, theme, draw_text):` code now. "
        "Make it look like a real After Effects / Kurzgesagt 2D motion graphic! Keep y in 220..1360. Return ONLY Python code."
    )
    try:
        res = router.complete_messages(
            "storyboard",
            [{"role": "system", "content": MOTION_CODER_SYSTEM}, {"role": "user", "content": user_p}],
            expect_json=False,
            temperature=0.45,
            use_cache=False,
        )
        code = str(res.get("text") or res.get("content") or "").strip()
        m = re.search(r"```(?:python)?\s*([\s\S]*?)```", code, re.I)
        if m:
            code = m.group(1).strip()
        if "def draw_scene" in code:
            return code
    except Exception as e:
        log.debug("AI motion code gen skipped for %s: %s", shot.get("id"), str(e)[:80])
    return ""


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
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "cinematic documentary"

    for i, item in enumerate(raw_shots[:32]):
        sh = dict(item) if isinstance(item, dict) else {}
        st = str(sh.get("type") or "full_broll")
        if st not in VALID_SHOT_TYPES:
            st = "full_broll"
        if st == prev_t and st not in ("full_broll", "brand_outro"):
            st = "media_card" if st != "media_card" else "full_broll"
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        if act_i < max_act and st == "brand_outro":
            sh["type"] = "media_card"
            st = "media_card"
        sh["act"] = act_i
        sh["weight"] = max(0.75, min(1.25, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark"
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        for fld in ("badge", "headline", "highlight", "subtext", "stat_label", "top_label", "bottom_label"):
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
                sh["media_query"] = f"{mq} cinematic angle {i+1}"
            used_queries.add(mq)

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        if st != "brand_outro" and not str(sh.get("headline") or "").strip():
            sh["headline"] = _phrase_from_beat(beat_disp, 5)

        if st in MEDIA_SHOT_TYPES and not sh.get("media_query") and not sh.get("entity_name") and not sh.get("art_prompt") and not sh.get("use_source_image"):
            sh["media_query"] = f"{q_topic} scene {i+1}"
            sh["art_prompt"] = f"cinematic documentary scene depicting {sh.get('headline') or q_topic}"
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # Top up any long beat so every cut stays ~2.4-3.4s (with REAL bespoke art / video — NEVER hardcoded GIGNILO orbit!)
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = [w for w in beat_disp.split() if w]
        b_dur = float(beat_durations[a_i]) if (beat_durations and a_i < len(beat_durations)) else (5.0 if a_i == 0 else 11.0)
        target_cuts = max(2, min(5, int(math.ceil(b_dur / 3.2))))

        if a_i < max_act:
            while len(grp) < target_cuts:
                k = len(grp)
                st_idx = min(max(0, len(ws) - 3), int(k * len(ws) / max(1, target_cuts)))
                phrase = " ".join(ws[st_idx : st_idx + 4]).rstrip(",.;:") if ws else _phrase_from_beat(beat_disp, 4)
                t_pick = "full_broll" if k % 2 == 0 else "media_card"
                grp.append({
                    "act": a_i,
                    "type": t_pick,
                    "mode": "dark",
                    "transition": TRANSITION_CYCLE[(a_i * 3 + k) % len(TRANSITION_CYCLE)],
                    "weight": 1.0,
                    "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                    "headline": phrase,
                    "media_query": "remote freelancer creative studio laptop" if a_i == max_act - 1 else f"{q_topic} atmospheric detail {k+1}",
                    "art_prompt": f"cinematic editorial visual illustrating '{phrase}' in context of {q_topic}" if a_i < max_act - 1 else "modern young creative freelancer working on sleek laptop in moody warm studio lighting",
                    "media_kind": "video" if t_pick == "full_broll" else "photo",
                })
        else:
            if not grp:
                grp.append({
                    "act": max_act, "type": "ai_animation", "mode": "dark", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7", "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else "24/7 Scam-Screened Work",
                    "animation_brief": "Animated 24/7 neon clock dial with smoothly sweeping luminous hands and glowing 24/7 badge pulsing cleanly at center",
                })
            if not any(s["type"] == "brand_outro" for s in grp):
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.9,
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
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    stage = "script_si" if lang == "si" else "storyboard"
    bd = beat_durations or [5.0, 11.0, 13.0, 11.0, 10.0, 8.0]

    def _beat_line(i: int) -> str:
        dur = bd[i] if i < len(bd) else 10.0
        n_c = max(2, min(5, int(math.ceil(dur / 3.2))))
        return f"BEAT {i} ({acts[i].get('mood','story')} | {dur:.1f}s -> PLAN {n_c} FAST CUTS): {acts[i].get('display','')}"

    acts_a = "\n".join(_beat_line(i) for i in range(min(3, len(acts))))
    acts_b = "\n".join(_beat_line(i) for i in range(3, len(acts)))

    prompt_a = (
        f"PART 1 OF 2 — DESIGN A UNIQUE VISUAL IDENTITY + FAST VISUAL CUTS FOR BEATS 0, 1, 2!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}\n\n"
        f"{acts_a}\n\n"
        "RULES:\n"
        "- Invent a FRESH `visual_identity` (`bg_style`, `frame_style`, `caption_style`, `outro_style`) & `custom_palette` suited ONLY to THIS story!\n"
        "- >= 85% real photos (`entity_spotlight` with exact `entity_name`), HD videos (`full_broll`, `media_card`), bespoke AI art (`art_prompt`), and 1-2 custom `" + "ai_animation" + "` shots (with a specific `animation_brief` describing a bespoke 2D motion graphic for THAT sentence!).\n"
        "- ZERO generic GIGNILO logos/orbits during the story (Beats 0-2)! Set `shot_mood` and `spoken_anchor` on every shot.\n"
        "- Return compact valid JSON with `visual_identity`, `custom_palette`, and `shots` (act 0, 1, or 2)."
    )
    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(2, int(s.get("act", 0))))

    prompt_b = (
        f"PART 2 OF 2 — FAST VISUAL CUTS FOR BEATS 3, 4, 5!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | STORY: {story_topic}\n"
        f"REAL JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"{acts_b}\n\n"
        "RULES:\n"
        "- Beat 3 (Story Payoff): dramatic real photo / bespoke AI art (`art_prompt`) / `dual_video_split` (MUST have two distinct subjects `art_prompt` & `art_prompt_2`!).\n"
        "- Beat 4 (GIGNILO Offer): mix cinematic workspace HD video (`full_broll` / `media_card` with `freelancer creative studio desk`) + 1 custom `ai_animation` with a fresh `animation_brief` visualizing remote jobs, video editing, graphic design, web dev!\n"
        "- Beat 5 (CTA): 1 unique `ai_animation` anchored to `24/7` (fresh `animation_brief`, e.g., fast-spinning clock or luminous 24/7 dial) -> crisp `brand_outro` anchored to `@GigniloBot`! NEVER repeat the same animation twice!\n"
        "- Put `spoken_anchor` and `shot_mood` on every shot. Return compact valid JSON with `shots` (act 3, 4, or 5)."
    )
    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 3))
        s["act"] = raw_a if 3 <= raw_a <= 5 else max(3, min(5, raw_a + 3))

    shots = normalize_studio_shots(shots_a + shots_b, acts, lang=lang, beat_durations=bd, story_topic=story_topic)

    # PARALLEL AI MOTION CODER: generate custom on-the-fly Python `draw_scene` code for every `ai_animation` shot!
    anim_shots = [s for s in shots if s.get("type") == "ai_animation"][:4]
    if anim_shots:
        def _code_one(sh: dict):
            code = _generate_motion_code_for_shot(router, sh, story_topic, lang)
            if code:
                sh["motion_code"] = code
            else:
                # If AI coder fails, convert cleanly to bespoke AI editorial art `full_broll` (NEVER a hardcoded orbit!)
                sh["type"] = "full_broll"
                sh["art_prompt"] = str(sh.get("animation_brief") or sh.get("headline") or story_topic)[:120]
        with ThreadPoolExecutor(max_workers=4) as ex:
            list(ex.map(_code_one, anim_shots))

    coded_cnt = sum(1 for s in shots if s.get("type") == "ai_animation" and s.get("motion_code"))
    log.info("🎬 V25 Zero-Template Director: %d shots (%d custom AI-coded 2D animations, identity=%s)", len(shots), coded_cnt, p1.get("visual_identity"))
    meta = {
        "format_id": format_id,
        "anim_style": "bespoke_ai",
        "custom_palette": p1.get("custom_palette") if isinstance(p1.get("custom_palette"), dict) else None,
        "visual_identity": p1.get("visual_identity") if isinstance(p1.get("visual_identity"), dict) else None,
    }
    return shots, meta
