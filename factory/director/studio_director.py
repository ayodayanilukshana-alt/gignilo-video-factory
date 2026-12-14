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
    used_queries: set[str] = set()

    for i, item in enumerate(raw_shots[:32]):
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
        sh["weight"] = max(0.6, min(1.5, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark" if i % 2 == 1 else "light"
        sh["transition"] = (
            sh.get("transition")
            if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash")
            else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        )

        if st == "bespoke_2d":
            layers = _sanitize_2d_layers(sh.get("canvas_layers") or [], lang)
            if not layers:
                beat_txt = str(acts[act_i].get("display") or "").lower()
                if "24/7" in beat_txt or "clock" in str(sh.get("headline") or "").lower():
                    layers = [{"kind": "clock", "x": 450, "y": 300, "r": 170, "speed": 3.0, "color": "accent", "label": "24/7"}]
                else:
                    layers = [{"kind": "orbit_hub", "x": 450, "y": 320, "r": 200, "speed": 1.8, "color": "accent", "label": "GIGNILO", "items": ["Remote Jobs", "Video Edit", "Design", "Web Dev"]}]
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

        # Deduplicate repeated media_query strings so two shots never pull the same visual!
        mq = str(sh.get("media_query") or "").strip().lower()
        if mq:
            if mq in used_queries:
                sh["media_query"] = f"{mq} close up cinematic"
            used_queries.add(mq)

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        if st not in ("browser_compare", "bot_card", "brand_outro"):
            hl = str(sh.get("headline") or "").strip()
            if not hl and st != "bespoke_2d":
                sh["headline"] = _phrase_from_beat(beat_disp, 5)
            if st == "stat_slam" and not str(sh.get("stat_value") or "").strip():
                sh["stat_value"] = _phrase_from_beat(beat_disp, 2)
                sh["stat_label"] = sh.get("stat_label") or sh["headline"]
            elif lang == "si" and hl and act_i < 4 and st not in ("sticker_hook", "stat_slam", "bespoke_2d", "kinetic_marquee") and _si_ratio(hl) < 0.05 and _si_ratio(beat_disp) >= 0.35:
                sh["headline"] = _phrase_from_beat(beat_disp, 5)
                sh["highlight"] = ""

        if st in ("full_broll", "media_card", "media_mosaic", "dual_video_split", "polaroid_stack") and not sh.get("media_query") and not sh.get("art_prompt") and not sh.get("use_source_image"):
            sh["media_query"] = f"cinematic documentary scene {i+1}"
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # FAST-CUT DENSITY ENFORCER: Ensure EVERY beat has brisk cuts (2 cuts on Beat 0, 3-4 cuts on Beats 1-4, 3 cuts on Beat 5!)
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = [w for w in beat_disp.split() if w]
        min_cuts = 2 if a_i == 0 else (3 if a_i in (1, 2, 3, 4) else 3)

        if a_i < max_act:
            if not grp:
                grp.append({
                    "act": a_i, "type": "full_broll" if a_i == 0 else "media_card",
                    "mode": "dark", "transition": TRANSITION_CYCLE[a_i % len(TRANSITION_CYCLE)],
                    "weight": 1.0, "headline": _phrase_from_beat(beat_disp, 5), "media_query": "dramatic cinema light",
                })
            # Top up sparse beats so NO single beat ever stalls on 1-2 long shots!
            pad_cycle = ["kinetic_marquee", "quote_spotlight", "stat_slam", "split_impact"]
            while len(grp) < min_cuts and len(ws) >= 8:
                k = len(grp)
                chunk_sz = max(3, len(ws) // min_cuts)
                st_idx = min(len(ws) - 3, k * chunk_sz)
                phrase = " ".join(ws[st_idx : st_idx + 4]).rstrip(",.;:")
                t_pick = pad_cycle[(a_i + k) % len(pad_cycle)]
                if grp and grp[-1].get("type") == t_pick:
                    t_pick = pad_cycle[(a_i + k + 1) % len(pad_cycle)]
                grp.append({
                    "act": a_i,
                    "type": t_pick,
                    "mode": "light" if grp[-1].get("mode") == "dark" else "dark",
                    "transition": TRANSITION_CYCLE[(a_i * 3 + k) % len(TRANSITION_CYCLE)],
                    "weight": 0.9,
                    "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]),
                    "bg_word": "LIVE" if a_i >= 4 else "WATCH",
                    "stat_value": "KEY" if t_pick == "stat_slam" else "",
                    "stat_label": phrase,
                    "headline": phrase,
                })
        else:
            if not grp:
                grp.append({
                    "act": max_act, "type": "bespoke_2d", "mode": "dark", "transition": "flash", "weight": 1.0,
                    "spoken_anchor": "24/7", "badge": "GIGNILO 24/7",
                    "headline": "24/7ම Scam-Screen කරපු වැඩ" if lang == "si" else ("24/7 Scam-Screened Kaam" if lang == "hi" else "24/7 Scam-Screened Jobs"),
                    "canvas_layers": [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 3.0, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}],
                })
            has_outro = any(s["type"] == "brand_outro" for s in grp)
            if not has_outro:
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.75,
                    "spoken_anchor": "@GigniloBot", "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY",
                    "outro_handle": "@GigniloBot • Link in Bio",
                    "outro_sub": "Telegram Bot & Channels • 24/7 Jobs, Freelance & Bounties",
                })
            grp.sort(key=lambda x: 99 if x["type"] == "brand_outro" else 10)
        final_shots.extend(grp)

    for idx_f, s in enumerate(final_shots):
        s["id"] = f"s{idx_f+1:02d}"
        if s.get("type") == "brand_outro":
            s["weight"] = 0.75
        if idx_f > 0 and s.get("transition") == final_shots[idx_f - 1].get("transition"):
            s["transition"] = TRANSITION_CYCLE[idx_f % len(TRANSITION_CYCLE)]
    return final_shots


def _parse_and_repair_director_json(raw_text: str) -> dict:
    txt = (raw_text or "").strip()
    if not txt:
        return {}
    m_fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", txt, re.I)
    if m_fence:
        txt = m_fence.group(1).strip()
    first_brace = txt.find("{")
    if first_brace > 0:
        txt = txt[first_brace:]

    try:
        obj = json.loads(txt)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    repaired = re.sub(r",\s*([}\]])", r"\1", txt)
    try:
        obj = json.loads(repaired)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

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
                nxt = repaired.find("},{", pos + 1)
                if nxt == -1:
                    break
                pos = nxt + 2
    if shots_recovered:
        result["shots"] = shots_recovered
    return result


def _fallback_bespoke_storyboard(acts: list[dict], *, lang: str, region: str, story_topic: str) -> list[dict]:
    shots: list[dict] = []
    max_act = max(0, len(acts) - 1)
    q_base = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary world"
    for i, a in enumerate(acts):
        disp = str(a.get("display") or "")
        ws = disp.split()
        p1 = " ".join(ws[:4]).rstrip(",.;:")
        p2 = " ".join(ws[len(ws)//3 : len(ws)//3 + 4]).rstrip(",.;:") if len(ws) >= 6 else p1
        p3 = " ".join(ws[2*len(ws)//3 : 2*len(ws)//3 + 4]).rstrip(",.;:") if len(ws) >= 9 else p2
        if i == 0:
            shots.append({"act": 0, "type": "full_broll", "mode": "dark", "transition": "hard", "use_source_image": True, "media_query": q_base, "media_kind": "photo", "headline": p1})
            shots.append({"act": 0, "type": "kinetic_marquee", "mode": "light", "transition": "whip-left", "bg_word": "REAL", "headline": p2})
        elif i < max_act - 1:
            shots.append({"act": i, "type": "media_card", "mode": "dark", "media_query": f"{q_base} action", "media_kind": "video", "headline": p1})
            shots.append({"act": i, "type": "bespoke_2d", "mode": "dark", "headline": p2, "canvas_layers": [{"kind": "radar_scan" if i == 1 else "vortex", "x": 450, "y": 310, "r": 195, "speed": 2.2, "color": "accent", "label": "TWIST" if i == 2 else "LIVE"}]})
            shots.append({"act": i, "type": "quote_spotlight", "mode": "light", "headline": p3})
        elif i == max_act - 1:
            shots.append({"act": i, "type": "quote_spotlight", "mode": "light", "headline": p1})
            shots.append({"act": i, "type": "bespoke_2d", "mode": "dark", "badge": "GIGNILO", "headline": p2, "canvas_layers": [{"kind": "orbit_hub", "x": 450, "y": 320, "r": 205, "speed": 2.0, "color": "accent", "label": "GIGNILO", "items": ["Remote Jobs", "Video Editing", "Graphic Design", "Web Dev"]}]})
            shots.append({"act": i, "type": "bespoke_2d", "mode": "dark", "headline": p3, "canvas_layers": [{"kind": "badge_burst", "x": 450, "y": 320, "color": "accent", "label": "NO SKILL? OK!", "items": ["Remote Jobs", "Freelance", "Tasks", "Bounties"]}]})
        else:
            shots.append({"act": i, "type": "bespoke_2d", "mode": "dark", "spoken_anchor": "24/7", "badge": "24/7 LIVE", "headline": p1, "canvas_layers": [{"kind": "clock", "x": 450, "y": 295, "r": 168, "speed": 3.0, "color": "accent", "label": "24/7", "sublabel": "@GigniloBot"}]})
            shots.append({"act": i, "type": "shield_filter", "mode": "dark", "headline": p2})
            shots.append({"act": i, "type": "brand_outro", "mode": "dark", "spoken_anchor": "@GigniloBot", "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY", "outro_handle": "@GigniloBot • Link in Bio", "outro_sub": "Telegram Bot & Channels • 24/7 Jobs, Freelance & Bounties"})
    return shots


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
        if isinstance(res.get("json"), dict):
            payload = res["json"]
        else:
            payload = _parse_and_repair_director_json(str(res.get("text") or res.get("content") or ""))
    except Exception as e1:
        log.warning("Director chunk strict JSON retry (%s)", str(e1)[:140])

    if len(payload.get("shots") or payload.get("scenes") or []) < 4:
        try:
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\n\nReturn COMPACT single-line valid JSON only. Zero unescaped quotes."}],
                expect_json=False,
                temperature=0.28,
                use_cache=False,
            )
            raw_txt = str(res2.get("text") or res2.get("content") or "")
            payload = res2["json"] if (isinstance(res2.get("json"), dict) and res2["json"]) else _parse_and_repair_director_json(raw_txt)
        except Exception as e2:
            log.warning("Director chunk fallback (%s)", str(e2)[:140])
    return payload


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
    """
    V22 2-Pass Fast-Cut Director:
      Pass A plans Beats 0-2 (10-12 rapid cuts, ~2.2-3.0s each — ZERO 14s static holds!)
      Pass B plans Beats 3-5 (10-12 rapid cuts, ~2.2-3.0s each — including bespoke 2D clock/orbit_hub/badge_burst!)
    Each JSON payload stays small (<4KB) so JSON truncation NEVER happens while achieving 20-24 brisk viral cuts!
    """
    acts = script.get("acts") or []
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    stage = "script_si" if lang == "si" else "storyboard"

    acts_a = "\n".join(f"BEAT {i} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts[:3]))
    acts_b = "\n".join(f"BEAT {i+3} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts[3:]))

    prompt_a = (
        f"PART 1 OF 2 — PLAN FAST VIRAL CUTS FOR BEATS 0, 1, 2 ONLY!\n"
        f"LANGUAGE: `{lang}` | REGION: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}\n\n"
        f"{acts_a}\n\n"
        "FAST-CUT ENTERTAINMENT RULES (NO BORING LONG HOLDS!):\n"
        "- Output **10 to 12 rapid, visually distinct cuts** across Beat 0 (2 cuts), Beat 1 (4 cuts), and Beat 2 (4-5 cuts) — every cut lasts ONLY 2.0–3.2 seconds!\n"
        "- EVERY shot MUST use a DIFFERENT visual (`full_broll`, `dual_video_split`, `media_card`, `bespoke_2d`, `polaroid_stack`, `stat_slam`, `quote_spotlight`, `kinetic_marquee`, `media_mosaic`) with UNIQUE `media_query` or `art_prompt` (2 bespoke AI art scenes in Part 1!).\n"
        "- Include 1–2 story-specific `bespoke_2d` animations (`radar_scan`, `vortex`, `counter_dial`, `wave`, `bolt`).\n"
        "- Invent a vivid, story-matched `custom_palette` and put exact `spoken_anchor` (2-3 words from that beat) on every shot!\n"
        "- Return compact valid JSON with `anim_style`, `custom_palette`, and `shots` (with `act` strictly 0, 1, or 2)."
    )

    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(2, int(s.get("act", 0))))

    prompt_b = (
        f"PART 2 OF 2 — PLAN FAST VIRAL CUTS FOR BEATS 3, 4, 5 ONLY!\n"
        f"LANGUAGE: `{lang}` | REGION: `{region.upper()}` | STORY: {story_topic}\n"
        f"REAL JOBS: {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"{acts_b}\n\n"
        "FAST-CUT ENTERTAINMENT RULES (NO BORING 10s HOLDS!):\n"
        "- Output **10 to 12 rapid, visually distinct cuts** across Beat 3 (3-4 cuts), Beat 4 (3-4 cuts), and Beat 5 (3 cuts) — every cut lasts ONLY 2.0–3.2 seconds!\n"
        "- Beat 3 (Story Twist/Payoff): dramatic visual reveal (`full_broll` with `art_prompt`, `stat_slam`, `bespoke_2d`, `quote_spotlight`).\n"
        "- Beat 4 (GIGNILO Bridge): Cut rapidly across 3-4 crisp shots using ONLY purposeful visuals (NEVER random living-room or TV-remote stock!): e.g. `quote_spotlight` -> `bespoke_2d` (`orbit_hub` with `Video Editing`, `Graphic Design`, `Web Dev`, `Remote Jobs`) -> `bespoke_2d` (`badge_burst` for `NO SKILL? OK!`) -> `media_card` with `media_query: 'freelancer laptop coffee desk workspace'`! Keep ALL Sinhala headlines in natural everyday Colombo Sinhala (NEVER translate Remote Jobs, Video Editing, Telegram, Bio Link into bookish Sinhala!).\n"
        "- Beat 5 (CTA): Cut cleanly from `bespoke_2d` fast-spinning `clock` (`speed: 3.0`, `label: \"24/7\"`, `spoken_anchor: \"24/7\"`) -> `shield_filter` or `kinetic_marquee` -> crisp `brand_outro` (`spoken_anchor: \"@GigniloBot\"`)!\n"
        "- Put exact `spoken_anchor` on every shot. Return compact valid JSON with `shots` (with `act` strictly 3, 4, or 5)."
    )

    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 3))
        s["act"] = raw_a if 3 <= raw_a <= 5 else max(3, min(5, raw_a + 3))

    raw = shots_a + shots_b
    if len(raw) < 10:
        log.warning("2-Pass Director recovered only %d shots — blending with fast-cut bespoke fallback!", len(raw))
        raw = _fallback_bespoke_storyboard(acts, lang=lang, region=region, story_topic=story_topic)

    shots = normalize_studio_shots(raw, acts, jobs, lang=lang, region=region)
    log.info("V22 2-Pass Fast-Cut Director planned %d brisk shots (Part1=%d, Part2=%d)!", len(shots), len(shots_a), len(shots_b))
    meta = {
        "format_id": format_id,
        "anim_style": str(p1.get("anim_style") or p2.get("anim_style") or "snappy_whip"),
        "custom_palette": p1.get("custom_palette") if isinstance(p1.get("custom_palette"), dict) else None,
    }
    return shots, meta
