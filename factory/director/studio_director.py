"""
V21 Zero-Template Freeform AI Creative Director (`factory/director/studio_director.py`).
NO hardcoded video structure! NO repetitive boxes or forced `browser_compare` / `bot_card` stacks!
The AI reads the actual script word-by-word and freely designs a 100% unique visual storyboard:
  - Invents custom animated 2D motion graphics (`bespoke_2d`) matching exact spoken concepts
    (e.g. fast-spinning 2D analog clock + "24/7" when voice says "24/7", orbiting skill hub for
    "video editing, graphic design, web dev", swirling vortex for black holes/mysteries, radar scan
    for signals/discoveries, animated radial counter dial, staggered badge bursts, custom SVG vectors!)
  - Mixes bespoke AI editorial illustrations (`art_prompt`), real Wikimedia archival photos,
    full-bleed HD videos (`full_broll`, `dual_video_split`, `polaroid_stack`), and clean kinetic text!
  - Outputs `spoken_anchor` on every shot so `align.py` locks each cut to the EXACT spoken word!
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

VALID_SHOT_TYPES = {
    "bespoke_2d",
    "full_broll",
    "dual_video_split",
    "polaroid_stack",
    "media_card",
    "media_mosaic",
    "quote_spotlight",
    "kinetic_marquee",
    "stat_slam",
    "sticker_hook",
    "growth_curve",
    "bar_compare",
    "balance_scale",
    "magnifier_scan",
    "route_map",
    "compare_cards",
    "shield_filter",
    "doc_highlight",
    "split_impact",
    "browser_compare",
    "timeline_steps",
    "phone_notification",
    "bot_card",
    "brand_outro",
}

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
    "ring", "circle", "rect", "line", "wave", "bolt", "path", "text",
}

TRANSITION_CYCLE = ["whip-left", "flash", "whip-up", "zoom-punch", "whip-right", "hard"]
CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)",
    re.I,
)

DIRECTOR_SYSTEM = """You are an award-winning Freeform Motion Graphics & Documentary Director (After Effects + Vox + Kurzgesagt).

CRITICAL ANTI-TEMPLATE RULE — ZERO REPEATED STRUCTURES!
- DO NOT follow any fixed template! DO NOT put an iPhone lockscreen on a history/space/nature story! DO NOT reuse `browser_compare` unless the script literally talks about fake websites! DO NOT stack the same `phone_notification` + `bot_card` + `brand_outro` at the end of every video!
- Read EVERY SINGLE SENTENCE of the script and ask: **"What bespoke visual, real footage, custom AI artwork, or custom 2D animation will make THIS EXACT SPOKEN PHRASE come alive?"**
- Include a `"spoken_anchor"` (exact 2–4 word phrase from that beat's `display` text!) on EVERY shot so the video engine locks that shot to the EXACT moment the narrator speaks those words!
- Invent a fresh, story-matched **`custom_palette`** (`lightBg`, `darkBg`, `accent`, `accent2`, `danger`, `preferDark`) fitting THIS story's emotional mood (e.g. deep ocean teal/cyan, golden temple ochre/crimson, cosmic indigo/amber, cricket emerald/gold, mystery charcoal/violet, warm archival cream/terracotta).

YOUR SIGNATURE SUPERPOWER — `"bespoke_2d"` (CUSTOM AI-DESIGNED 2D MOTION GRAPHICS!):
Use `"bespoke_2d"` on **3 to 5 key moments per video** where a custom 2D animation beats static stock footage!
You design `canvas_layers` (array of 1–5 animated vector layers on a 900x660 stage):
  * `{"kind":"clock", "x":450, "y":300, "r":170, "speed":2.8, "color":"accent", "label":"24/7", "sublabel":"Always Live"}` -> **Fast-spinning 2D analog clock with whirling hands + giant "24/7" readout underneath!** (ALWAYS use this when the voice mentions `24/7`, waiting months, time passing, or deadlines!)
  * `{"kind":"orbit_hub", "x":450, "y":320, "r":205, "speed":1.6, "color":"accent", "label":"GIGNILO", "items":["Video Editing","Graphic Design","Web Dev","Remote Jobs"]}` -> **Central glowing core with orbiting animated skill/concept badges!** (Amazing for Beat 4 skills/freelance tasks OR solar/system stories!)
  * `{"kind":"radar_scan", "x":450, "y":310, "r":200, "speed":2.0, "color":"accent", "label":"SIGNAL LOCKED", "items":["ALERT","MATCH"]}` -> **Sweeping 360-degree 2D radar beam + pulsing target blips!** (Great for discoveries, mysteries, job scanning, deep sea, space!)
  * `{"kind":"vortex", "x":450, "y":310, "r":200, "speed":2.2, "color":"accent", "label":"4 MILLION SUNS"}` -> **Swirling animated vortex/spiral rings!** (Great for black holes, mysteries, whirlpools, mind illusions!)
  * `{"kind":"counter_dial", "x":450, "y":320, "r":175, "targetPct":92, "color":"accent", "label":"1996", "sublabel":"Historic Turning Point"}` -> **Sweeping circular radial gauge with bold readout!**
  * `{"kind":"badge_burst", "x":450, "y":320, "color":"accent", "label":"NO SKILL? OK!", "items":["Remote Jobs","Tasks","Gigs","Bounties","Free Scam Check"]}` -> **Staggered popping 2D cards bursting around a hero core!**
  * Plus combinable SVG layers: `wave` (animated sine/audio signal), `bolt` (lightning flash), `ring`, `circle`, `rect`, `line`, `path` (custom SVG `d`), `text`!

FULL TOOLKIT OF 24 VISUAL COMPONENTS (Mix freely — NEVER repeat the same type back-to-back!):
1. `"bespoke_2d"`: Custom AI-designed 2D animation (`badge`, `headline`, `highlight`, `subtext`, `canvas_layers`, `spoken_anchor`).
2. `"full_broll"`: Full-bleed edge-to-edge HD video or bespoke AI artwork (`badge`, `media_query`, `art_prompt`, `media_kind`, `headline`, `highlight`, `subtext`, `spoken_anchor`).
3. `"dual_video_split"`: Full edge-to-edge Top 50% / Bottom 50% contrasting scenes (`top_label`, `bottom_label`, `center_badge`, `media_query`, `media_query_2`, `spoken_anchor`).
4. `"polaroid_stack"`: Two dropping archival polaroid photos (`headline`, `media_query`, `caption_1`, `media_query_2`, `caption_2`, optional `use_source_image: true`, `spoken_anchor`).
5. `"media_card"`: Framed real photo/video or bespoke AI illustration (`badge`, `media_query`, `art_prompt`, `media_kind`, optional `use_source_image: true`, `headline`, `highlight`, `subtext`, `spoken_anchor`).
6. `"media_mosaic"`: 3-panel visual collage (`badge`, `headline`, `media_query`, `media_query_2`, `media_query_3`, `spoken_anchor`).
7. `"quote_spotlight"`: Box-free magazine pull-quote with animated vertical accent bar (`badge`, `headline`, `highlight`, `subtext`, `spoken_anchor`).
8. `"kinetic_marquee"`: Full-screen giant kinetic typography with diagonal scrolling ribbons (`bg_word`, `badge`, `headline`, `highlight`, `subtext`, `spoken_anchor`).
9. `"stat_slam"`: Giant 164px impact number/year + subtitle (`badge`, `stat_value`, `stat_label`, `highlight`, `bg_word`, `spoken_anchor`).
10. `"sticker_hook"`: Bold tilted sticker slam (`badge`, `headline`, `subtext`, `bg_word`, `spoken_anchor`).
11. `"growth_curve"`, `"bar_compare"`, `"balance_scale"`, `"magnifier_scan"`, `"route_map"`, `"compare_cards"`, `"shield_filter"`: Editorial 2D data/concept diagrams (use ONLY when the sentence truly compares data, tracks a route, scans a clue, or filters scams!).
12. `"doc_highlight"`, `"split_impact"`, `"timeline_steps"`, `"phone_notification"`, `"browser_compare"`, `"bot_card"`, `"brand_outro"`: Use selectively ONLY when they fit the exact spoken sentence! (In Beat 5, finish cleanly with a crisp `brand_outro` as the final 3-4s closing card!)

BESPOKE AI EDITORIAL ART (`art_prompt`) + REAL PHOTOS:
- On **2 to 3 iconic story scenes** (`full_broll`, `media_card`, `polaroid_stack`), include an evocative English `art_prompt` describing the exact cinematic scene (ZERO text in image!) so our AI image generator creates bespoke art matching THIS exact story!
- For real places, historical people, cricket, or temples, set `media_kind: "photo"` with a specific English `media_query` so Wikimedia Commons pulls the real photo.

LANGUAGE LOCK:
- If `lang == "si"`, ALL visible headlines, labels, subtexts, and badge texts MUST be natural Colombo Sinhala (keep `media_query`, `art_prompt`, `bg_word` in English, and short punchy labels like `24/7`, `@GigniloBot`, `GIGNILO` clean).
- If `lang == "hi"`, write visible text in crisp Roman-script Hinglish.
- NEVER leak `"BEAT 00"` or `"BEAT 2"` or `"skill ප්‍රශ්න"` anywhere!

RETURN ONLY VALID JSON:
{
  "anim_style": "snappy_whip|cinema_drift|editorial_slide|kinetic_punch",
  "custom_palette": {"lightBg":"#F4EFE6","darkBg":"#0B1320","accent":"#F59E0B","accent2":"#38BDF8","danger":"#E11D48","preferDark":true},
  "shots": [
    {"id":"s01","act":0,"type":"full_broll","mode":"dark","transition":"hard","weight":1.0,"spoken_anchor":"exact 2-4 words from Beat 0","art_prompt":"...","media_query":"...","media_kind":"photo","badge":"...","headline":"...","subtext":"..."}
  ]
}
"""


def _si_ratio(text: str) -> float:
    letters = [c for c in (text or "") if c.isalpha()]
    if not letters:
        return 1.0
    si = sum(1 for c in letters if 0x0D80 <= ord(c) <= 0x0DFF)
    return si / len(letters)


def _clean_text(val: str, lang: str) -> str:
    txt = BEAT_LEAK_RE.sub("", CHECK_SYM_RE.sub("", str(val or ""))).strip()
    txt = BANNED_TXT_RE.sub("scam-screened" if lang != "si" else "scam-screen කරපු", txt)
    return txt


def _phrase_from_beat(display: str, max_words: int = 5) -> str:
    ws = [w for w in (display or "").split() if w]
    return " ".join(ws[:max_words]).rstrip(",.;:") if ws else ""


def _sanitize_2d_layers(raw_layers: list, lang: str) -> list[dict]:
    out: list[dict] = []
    if not isinstance(raw_layers, list):
        return out
    for item in raw_layers[:10]:
        if not isinstance(item, dict):
            continue
        k = str(item.get("kind") or "").strip().lower()
        if k not in VALID_2D_KINDS:
            continue
        clean = dict(item)
        clean["kind"] = k
        if clean.get("label"):
            clean["label"] = _clean_text(str(clean["label"]), lang)[:36]
        if clean.get("sublabel"):
            clean["sublabel"] = _clean_text(str(clean["sublabel"]), lang)[:48]
        if isinstance(clean.get("items"), list):
            clean["items"] = [_clean_text(str(x), lang)[:22] for x in clean["items"][:6] if str(x).strip()]
        out.append(clean)
    return out


def normalize_studio_shots(
    raw_shots: list[dict],
    acts: list[dict],
    jobs: list[dict],
    *,
    lang: str,
    region: str,
) -> list[dict]:
    max_act = max(0, len(acts) - 1)
    cleaned: list[dict] = []
    prev_t = ""
    wiki_used = False

    for i, item in enumerate(raw_shots[:22]):
        sh = dict(item) if isinstance(item, dict) else {}
        st = str(sh.get("type") or "media_card")
        if st not in VALID_SHOT_TYPES:
            st = "media_card"
        if st == prev_t and st not in ("bespoke_2d", "brand_outro"):
            st = "quote_spotlight" if st != "quote_spotlight" else "stat_slam"
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        if act_i < max_act and st in ("bot_card", "brand_outro"):
            sh["type"] = "media_card"
            st = "media_card"
        sh["act"] = act_i
        sh["weight"] = max(0.6, min(1.9, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark" if i % 2 == 1 else "light"
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        # Sanitize custom 2D motion graphics layers
        if st == "bespoke_2d":
            layers = _sanitize_2d_layers(sh.get("canvas_layers") or [], lang)
            if not layers:
                # Smart semantic fallback if AI forgot canvas_layers!
                beat_txt = str(acts[act_i].get("display") or "").lower()
                if "24/7" in beat_txt or "clock" in str(sh.get("headline") or "").lower():
                    layers = [{"kind": "clock", "x": 450, "y": 300, "r": 170, "speed": 2.8, "color": "accent", "label": "24/7"}]
                else:
                    layers = [{"kind": "orbit_hub", "x": 450, "y": 320, "r": 200, "speed": 1.6, "color": "accent", "label": "GIGNILO", "items": ["Remote Jobs", "Video Edit", "Design", "Web Dev"]}]
            sh["canvas_layers"] = layers

        if isinstance(sh.get("bars"), list):
            for b in sh["bars"]:
                if isinstance(b, dict):
                    b["value"] = max(6, min(100, int(float(b.get("value") or 50))))
        if isinstance(sh.get("points"), list):
            for pt in sh["points"]:
                if isinstance(pt, dict):
                    pt["value"] = max(10, min(95, int(float(pt.get("value") or 50))))
        if isinstance(sh.get("steps"), list):
            for st_item in sh["steps"]:
                if isinstance(st_item, dict):
                    for sk in ("title", "sub"):
                        if st_item.get(sk):
                            st_item[sk] = _clean_text(st_item[sk], lang)

        for fld in (
            "badge", "headline", "highlight", "subtext", "stat_label", "doc_excerpt",
            "bad_title", "bad_body", "good_title", "good_body", "f1_body", "f2_body",
            "left_body", "right_body", "clue", "top_label", "bottom_label",
            "caption_1", "caption_2", "bubble_text",
        ):
            if sh.get(fld):
                sh[fld] = _clean_text(sh[fld], lang)

        if sh.get("use_source_image"):
            if wiki_used:
                sh["use_source_image"] = False
            else:
                wiki_used = True

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        if st not in ("browser_compare", "bot_card", "brand_outro"):
            hl = str(sh.get("headline") or "").strip()
            if not hl and st != "bespoke_2d":
                sh["headline"] = _phrase_from_beat(beat_disp, 5)
            if st == "stat_slam" and not str(sh.get("stat_value") or "").strip():
                sh["stat_value"] = _phrase_from_beat(beat_disp, 2)
                sh["stat_label"] = sh.get("stat_label") or sh["headline"]
            elif lang == "si" and hl and st not in ("sticker_hook", "stat_slam", "bespoke_2d") and _si_ratio(hl) < 0.22 and _si_ratio(beat_disp) >= 0.35:
                sh["headline"] = _phrase_from_beat(beat_disp, 5)
                sh["highlight"] = ""

        if st in ("full_broll", "media_card", "media_mosaic", "dual_video_split", "polaroid_stack") and not sh.get("media_query") and not sh.get("art_prompt") and not sh.get("use_source_image"):
            sh["media_query"] = "documentary cinema light"
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # Group by beat; ensure dynamic pacing (>=2 cuts on long story beats) WITHOUT forcing fixed bot_card templates!
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        if a_i < max_act:
            if not grp:
                grp.append({
                    "act": a_i, "type": "full_broll" if a_i == 0 else "quote_spotlight",
                    "mode": "dark", "transition": TRANSITION_CYCLE[a_i % len(TRANSITION_CYCLE)],
                    "weight": 1.0, "headline": _phrase_from_beat(beat_disp, 5), "media_query": "cinematic landscape",
                })
            if len(grp) < 2 and a_i >= 1:
                ws = beat_disp.split()
                tail_p = " ".join(ws[len(ws)//2 : len(ws)//2 + 4]).rstrip(",.;:") if len(ws) >= 6 else _phrase_from_beat(beat_disp, 4)
                grp.append({
                    "act": a_i, "type": "quote_spotlight" if a_i % 2 == 1 else "kinetic_marquee",
                    "mode": "dark" if grp[-1].get("mode") != "dark" else "light",
                    "transition": TRANSITION_CYCLE[(a_i * 2 + 1) % len(TRANSITION_CYCLE)],
                    "weight": 0.9, "bg_word": "STORY", "headline": tail_p,
                })
        else:
            # Beat 5: respect AI's bespoke CTA shots (e.g. spinning 24/7 clock!) and ONLY append crisp 3s brand_outro if missing!
            if not grp:
                grp.append({
                    "act": max_act, "type": "bespoke_2d", "mode": "dark", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7",
                    "badge": "GIGNILO 24/7",
                    "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else ("24/7 Scam-Screened Kaam" if lang == "hi" else "24/7 Scam-Screened Opportunities"),
                    "canvas_layers": [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 2.8, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}],
                })
            has_outro = any(s["type"] == "brand_outro" for s in grp)
            if not has_outro:
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.65,
                    "spoken_anchor": "@GigniloBot",
                    "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY", "outro_handle": "@GigniloBot • Link in Bio",
                    "outro_sub": "Telegram Bot & Channels • 24/7 Jobs, Freelance & Bounties",
                })
            grp.sort(key=lambda x: 99 if x["type"] == "brand_outro" else 10)
        final_shots.extend(grp)

    for idx_f, s in enumerate(final_shots):
        s["id"] = f"s{idx_f+1:02d}"
        if s.get("type") == "brand_outro":
            s["weight"] = 0.65
        if idx_f > 0 and s.get("transition") == final_shots[idx_f - 1].get("transition"):
            s["transition"] = TRANSITION_CYCLE[idx_f % len(TRANSITION_CYCLE)]
    return final_shots


def _parse_and_repair_director_json(raw_text: str) -> dict:
    """
    Resilient JSON parser for large LLM storyboards:
      1) Strips markdown fences & extracts JSON envelope.
      2) Repairs trailing commas and bare control newlines.
      3) If truncated mid-array (e.g. char 8715), recovers EVERY complete `{...}` shot object
         plus `anim_style` and `custom_palette` via incremental `raw_decode`!
    """
    txt = (raw_text or "").strip()
    if not txt:
        return {}
    # Strip markdown ```json ... ```
    m_fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", txt, re.I)
    if m_fence:
        txt = m_fence.group(1).strip()
    first_brace = txt.find("{")
    if first_brace > 0:
        txt = txt[first_brace:]

    # Attempt 1: direct strict parse
    try:
        obj = json.loads(txt)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    # Attempt 2: repair trailing commas & stray unescaped newlines inside strings
    repaired = re.sub(r",\s*([}\]])", r"\1", txt)
    try:
        obj = json.loads(repaired)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    # Attempt 3: incremental recovery of valid top-level fields + every complete shot object!
    dec = json.JSONDecoder()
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
                # Skip past broken object start and continue scanning
                nxt = repaired.find("},{", pos + 1)
                if nxt == -1:
                    break
                pos = nxt + 2
    if shots_recovered:
        result["shots"] = shots_recovered
    return result


def _fallback_bespoke_storyboard(acts: list[dict], *, lang: str, region: str, story_topic: str) -> list[dict]:
    """High-craft deterministic fallback with bespoke 2D animations (clock 24/7 + orbit_hub) if every LLM call fails."""
    shots: list[dict] = []
    max_act = max(0, len(acts) - 1)
    q_base = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary world"
    for i, a in enumerate(acts):
        disp = str(a.get("display") or "")
        hl = _phrase_from_beat(disp, 5)
        ws = disp.split()
        mid_hl = " ".join(ws[len(ws)//2 : len(ws)//2 + 4]).rstrip(",.;:") if len(ws) >= 6 else hl
        if i == 0:
            shots.append({"act": 0, "type": "full_broll", "mode": "dark", "transition": "hard", "weight": 1.0, "use_source_image": True, "media_query": q_base, "media_kind": "photo", "headline": hl})
        elif i < max_act - 1:
            shots.append({"act": i, "type": "media_card" if i % 2 == 1 else "full_broll", "mode": "dark" if i % 2 == 1 else "light", "media_query": q_base, "media_kind": "video", "headline": hl})
            shots.append({"act": i, "type": "bespoke_2d" if i == 2 else "quote_spotlight", "mode": "dark", "headline": mid_hl, "canvas_layers": [{"kind": "radar_scan", "x": 450, "y": 310, "r": 195, "speed": 2.0, "color": "accent", "label": "KEY FACT"}]})
        elif i == max_act - 1:
            shots.append({
                "act": i, "type": "bespoke_2d", "mode": "dark", "transition": "whip-up", "weight": 1.1,
                "badge": "GIGNILO NETWORK", "headline": hl,
                "canvas_layers": [{"kind": "orbit_hub", "x": 450, "y": 320, "r": 205, "speed": 1.7, "color": "accent", "label": "GIGNILO", "items": ["Remote Jobs", "Video Editing", "Graphic Design", "Web Dev"]}],
            })
            shots.append({"act": i, "type": "quote_spotlight", "mode": "light", "transition": "whip-left", "weight": 0.9, "headline": mid_hl})
        else:
            shots.append({
                "act": i, "type": "bespoke_2d", "mode": "dark", "transition": "flash", "weight": 1.05,
                "spoken_anchor": "24/7", "badge": "GIGNILO 24/7",
                "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else ("24/7 Scam-Screened Kaam" if lang == "hi" else "24/7 Scam-Screened Jobs & Tasks"),
                "canvas_layers": [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 2.8, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}],
            })
            shots.append({
                "act": i, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.65,
                "spoken_anchor": "@GigniloBot", "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY",
                "outro_handle": "@GigniloBot • Link in Bio",
                "outro_sub": "Telegram Bot & Channels • 24/7 Jobs, Freelance & Bounties",
            })
    return shots


def plan_studio_shots(
    router: RelayRouter,
    script: dict,
    style_id: str,
    jobs: list[dict],
    *,
    lang: str,
    region: str,
    format_id: str = "cinema_vox",
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    acts_txt = "\n".join(f"BEAT {i} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts))
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")

    prompt = (
        f"VISUAL MOOD SEED: `{format_id}` / `{style_id}` (subtle inspiration only — invent a UNIQUE shot sequence & custom color palette!)\n"
        f"LANGUAGE: `{lang}` | REGION: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki}\n"
        f"SOURCE STORY: {story_topic}\n\n"
        f"{acts_txt}\n\n"
        f"REAL REGION-SAFE JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"Design a fresh, 100% custom visual storyboard (**13 to 15 crisp cuts** across all {len(acts)} beats — keep JSON compact and strictly valid!):\n"
        "1) Include 3–4 custom `bespoke_2d` animated scenes (1–2 layers each!) matching the exact spoken words: e.g. `orbit_hub` or `badge_burst` when Beat 4 lists skills (`Video Editing`, `Graphic Design`, `Web Dev`, `Remote Jobs`), and fast-spinning `clock` (`speed: 2.8`, `label: \"24/7\"`) anchored to `\"24/7\"` in Beat 5, plus 1–2 story-specific `bespoke_2d` animations in Beats 0–3 (`vortex`, `radar_scan`, `counter_dial`, `wave`, `bolt`)!\n"
        "2) Include 2 bespoke AI art scenes (`art_prompt`, concise <=16 words) + real Wikimedia photos/HD videos!\n"
        "3) Put exact `spoken_anchor` (2–3 exact words from that beat) on EVERY shot.\n"
        "4) Keep every string concise (no double quotes inside strings, no trailing commas!). End Beat 5 with a crisp `brand_outro`."
    )

    stage = "script_si" if lang == "si" else "storyboard"
    payload: dict = {}

    # Attempt 1: Structured JSON mode (compact 13-15 shots, clean temperature 0.42)
    try:
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt}],
            expect_json=True,
            temperature=0.42,
            use_cache=False,
        )
        if isinstance(res.get("json"), dict):
            payload = res["json"]
        else:
            payload = _parse_and_repair_director_json(str(res.get("text") or res.get("content") or ""))
    except Exception as e1:
        log.warning("Director attempt 1 (strict JSON) hit parse/API error (%s) — retrying with tolerant JSON repair!", str(e1)[:160])

    # Attempt 2: Tolerant raw-text mode + JSON repair / truncated-shot recovery!
    if len(payload.get("shots") or payload.get("scenes") or []) < 6:
        try:
            compact_hint = "\n\nIMPORTANT: Return COMPACT single-line JSON with 12 to 14 shots ONLY. Do NOT include any markdown or unescaped quotes inside strings."
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + compact_hint}],
                expect_json=False,
                temperature=0.28,
                use_cache=False,
            )
            raw_txt = str(res2.get("text") or res2.get("content") or "")
            if isinstance(res2.get("json"), dict) and res2["json"]:
                payload = res2["json"]
            else:
                payload = _parse_and_repair_director_json(raw_txt)
            log.info("Director attempt 2 recovered %d shots cleanly!", len(payload.get("shots") or payload.get("scenes") or []))
        except Exception as e2:
            log.warning("Director attempt 2 failed (%s) — using bespoke deterministic fallback!", str(e2)[:160])

    raw = payload.get("shots") or payload.get("scenes") or []
    if len(raw) < 6:
        log.warning("Using bespoke 2D fallback storyboard (recovered only %d shots)", len(raw))
        raw = _fallback_bespoke_storyboard(acts, lang=lang, region=region, story_topic=story_topic)

    shots = normalize_studio_shots(raw, acts, jobs, lang=lang, region=region)
    meta = {
        "format_id": format_id,
        "anim_style": str(payload.get("anim_style") or "snappy_whip"),
        "custom_palette": payload.get("custom_palette") if isinstance(payload.get("custom_palette"), dict) else None,
    }
    return shots, meta
