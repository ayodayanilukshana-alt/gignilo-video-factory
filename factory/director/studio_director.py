"""
V15 Tactile Motion Studio Director + Deterministic Guard.
Zero raw-TSX compilation crashes! Generates a strict, validated 14–16 shot JSON blueprint
for `MotionStudioEpisode.tsx` using all 7 visual styles and 12 tactile components.
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

VALID_SHOT_TYPES = {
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

FORMAT_GUIDES = {
    "cinema_vox": "Full-bleed dark cinema documentary (Vox/Netflix): Open with `full_broll` or `quote_spotlight` (DO NOT use `sticker_hook`!). Use dark frosted visuals, `dual_video_split`, `growth_curve`, `bar_compare`, and end with `phone_notification` + `brand_outro`.",
    "editorial_zine": "Warm tactile paper magazine: Open with `sticker_hook` or `doc_highlight`, use tilted `media_card`, `split_impact`, `balance_scale`, `browser_compare`, and end with `bot_card` + `brand_outro`.",
    "swiss_poster": "Bold Swiss typography & high-contrast kinetic flips: Open with `kinetic_marquee` or `stat_slam` (NO tilted stickers!), alternate pure white & pitch black shots, use `quote_spotlight`, `bar_compare`, `timeline_steps`, and end with `shield_filter` + `brand_outro`.",
    "tech_terminal": "Dark obsidian 3D tech & smartphone UI: Open with `phone_notification` or `stat_slam`, use `full_broll`, `route_map`, `browser_compare`, `timeline_steps`, and end with `phone_notification` + `brand_outro`.",
    "archival_casefile": "Investigative parchment case-file: Open with `polaroid_stack` or `doc_highlight`, use `magnifier_scan`, `quote_spotlight`, `route_map`, `compare_cards`, and end with `shield_filter` + `brand_outro`.",
    "vibrant_creator": "High-energy saturated color-block creator style: Open with `dual_video_split` or `kinetic_marquee`, use `media_mosaic`, `stat_slam`, `split_impact`, `balance_scale`, and end with `bot_card` + `brand_outro`.",
}

TRANSITION_CYCLE = ["whip-left", "flash", "whip-up", "zoom-punch", "whip-right", "hard"]
CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)", re.I)

DIRECTOR_SYSTEM = """You are an elite Senior After Effects / Documentary Editor planning a high-retention 9:16 vertical short (14 to 16 fast tactile cuts across 6 beats = 2 to 3 rapid cuts per beat, ~2.3s–3.4s each — ZERO slow static holds!).

CREATIVE DIRECTION FREEDOM — BREAK THE TEMPLATE!
You are NOT filling out one fixed template! You must design a FRESH, UNIQUE visual structure matching the assigned `FORMAT_ARCHETYPE` and invent a **story-matched `custom_palette`** (`lightBg`, `darkBg`, `accent`, `accent2`, `danger` — vivid 6-digit hex colors with high readability!).
NEVER start every video with `sticker_hook`! Follow the assigned `FORMAT_GUIDE` strictly so consecutive videos look like completely different studios produced them!

CHOOSE FROM THESE 23 RICH MOTION-GRAPHICS, CINEMA & 2D ART COMPONENTS:
- NEW HIGH-VARIETY LAYOUTS (Use these heavily to break repetitive box patterns!):
  * `"dual_video_split"`: Full edge-to-edge Top 50% / Bottom 50% contrasting real video/photo split (`top_label`, `bottom_label`, `center_badge`, `media_query`, `media_query_2`). ZERO boxes!
  * `"polaroid_stack"`: 2 overlapping angled archival polaroid photos dropping in (`headline`, `media_query`, `caption_1`, `media_query_2`, `caption_2`, optional `use_source_image: true`).
  * `"phone_notification"`: Realistic 3D smartphone lockscreen + live notification + chat bubble (`app_name`, `badge`, `headline`, `subtext`, `bubble_text`).
  * `"quote_spotlight"`: Clean magazine pull-quote with animated vertical accent bar (`badge`, `headline`, `highlight`, `subtext`). ZERO boxes!
  * `"kinetic_marquee"`: Full-screen giant kinetic typography slam with diagonal scrolling ticker bands (`bg_word`, `badge`, `headline`, `highlight`, `subtext`).
- BESPOKE AI EDITORIAL ART (`art_prompt`) + WIKIMEDIA ARCHIVAL PHOTOS:
  * On 2–3 key hero visual shots (`media_card`, `full_broll`, `polaroid_stack`), include an evocative English `art_prompt` (e.g., `"mysterious ancient Sri Lankan cliff temple emerging from golden mist at dawn"`, `"deep-sea bioluminescent anglerfish glowing in pitch-black Mariana trench"`, `"1996 cricket stadium floodlights dramatic winning shot"`) so the media engine generates a **custom editorial illustration** matching THIS exact moment!
  * For real historical places, people, animals, or cricket/sports, set `media_kind: "photo"` with specific English `media_query` (e.g., `"Sigiriya rock fortress Sri Lanka"`, `"Muttiah Muralitharan cricket"`) so Wikimedia Commons pulls the EXACT real photo!
- BESPOKE 2D ANIMATED GRAPHICS (Pick 2–3 tailored to THIS story!):
  * `"growth_curve"`: Animated 2D Bezier curve & shaded chart across 3-4 milestones (`badge`, `headline`, `points`: `[{"label":"START","value":22},{"label":"PEAK","value":88},{"label":"NOW","value":65}]`, values 10..95).
  * `"bar_compare"`: Animated 2D data comparison bars (`badge`, `headline`, `bars`: 2-3 items of `{"label":"...","value":85,"display":"85%","highlight":true}`).
  * `"balance_scale"`: Animated 2D tilting editorial scale (`badge`, `headline`, `left_label`, `right_label`).
  * `"magnifier_scan"`: Animated 2D dossier + gliding magnifying glass scanning a key clue (`doc_header`, `headline`, `clue`).
  * `"route_map"`: Animated 2D multi-node route/flow diagram (`route_title`, `headline`, `nodes`: 3-4 items of `{"label","sub","tone":"neutral|accent|danger"}`).
  * `"compare_cards"`: Animated 2D contrast cards (`headline`, `left_label`, `left_body`, `right_label`, `right_body` — NEVER put country names here!).
  * `"shield_filter"`: Animated 2D GIGNILO Scam-Filter Hub showing scams blocked & real jobs flowing to Telegram + WhatsApp + @GigniloBot (GREAT for Beat 4 or Beat 5!).
- MEDIA & TACTILE COMPONENTS:
1. `"sticker_hook"`: Tilted impact sticker slam + subtag (GREAT for Beat 0 shot #1!). Fields: `badge`, `headline` (3-5 punchy words), `subtext`, `bg_word`.
2. `"stat_slam"`: Giant 164px tabular number + kinetic subtitle. Fields: `badge`, `stat_value` (e.g. "$20M", "98%", "1971"), `stat_label`, `highlight`, `bg_word`.
3. `"media_card"`: Framed real HD video/photo inside tactile offset/glass card + headline. Fields: `badge`, `media_query` (2-4 concrete English words!), `media_kind` ("video"|"photo"), optional `use_source_image: true` (AT MOST ONCE!), `headline`, `highlight`, `subtext`, `bg_word`.
4. `"full_broll"`: Full-bleed moving HD cinema video clip + bold lower-third kinetic headline! Fields: `badge`, `media_query`, `media_kind` ("video"), `headline`, `highlight`, `subtext`.
5. `"media_mosaic"`: 3-panel visual photo/video collage! Fields: `badge`, `headline`, `highlight`, `media_query`, `media_query_2`, `media_query_3`, `bg_word`.
6. `"route_map"`: Clean animated 2D vector route/flow map (3-4 custom nodes for THIS story!). Fields: `headline`, `route_title`, `nodes` (3-4 items of `{"label":"SHORT","sub":"detail","tone":"neutral|accent|danger"}`), `bg_word`.
7. `"doc_highlight"`: Tilted archival document card with sweeping highlight! Fields: `doc_header`, `doc_excerpt` (short crisp quote/fact), `doc_highlight` (2-3 word substring), `subtext`, optional `use_source_image: true`, `bg_word`.
8. `"split_impact"`: High-energy 50/50 split-color slam! Fields: `headline` (2-4 words), `subtext`.
9. `"browser_compare"`: Fake scam URL vs Official employer URL stacked cards (Beat 4!). Fields: `bad_url`, `bad_title`, `bad_body`, `good_url`, `good_title`, `good_body`, `bg_word`.
10. `"timeline_steps"`: 3-step glowing vertical progression. Fields: `headline`, `steps` (3 items of `{"title","sub"}`), `bg_word`.
11. `"bot_card"`: Crystal-clear GIGNILO Ecosystem card (Beat 5!). NEVER write "skill questions" or "skill ප්‍රශ්න"! Clearly show: `f1_title: "TELEGRAM + WHATSAPP CHANNELS"` (daily screened remote jobs, local openings & gigs) and `f2_title: "@GIGNILOBOT • ALERTS & FREE SCAM CHECK"` (personalized job alerts + free Scam Check).
12. `"brand_outro"`: Clean dark GIGNILO closing card (MUST be the final shot of Beat 5!). Fields: `outro_pill`, `outro_handle`, `outro_sub`, `bg_word`.

CRITICAL RULES:
- Include 5–7 real media cuts (`full_broll`, `media_card`, `media_mosaic`, `doc_highlight` with `use_source_image: true` once) + 2–3 custom structured graphics (`route_map`, `stat_slam`, `timeline_steps`) + tactile transitions (`split_impact`, `sticker_hook`)!
- NEVER repeat the same `type` back-to-back. Alternate `"mode": "light"` and `"mode": "dark"` rhythmically.
- Beats 0–3 = 100% pure story visuals (ZERO `bot_card` or `brand_outro`!). Beat 4 = bridge (`browser_compare` or `split_impact` + `media_card`). Beat 5 = `bot_card` + `brand_outro`!
- TARGET LANGUAGE LOCK: If `lang == "si"`, ALL visible text MUST be natural spoken Colombo Sinhala. If `lang == "hi"`, write ALL visible headlines, cards & badges in crisp Roman-script **Hinglish** (matching Indian Reels/Shorts style — e.g. `"Ek Galat Letter"`, `"Scam-Screened WFH Jobs"`). NEVER write `"BEAT 00"`, `"BEAT 2"`, `"BEAT 5"`, or `"බීට් 0"` inside ANY badge or header! Keep `media_query` and `bg_word` in clean English.
- SEMANTIC & COMPLIANCE LOCK: NEVER put `✓`/`✕` symbols in headlines/nodes; NEVER write `"verified"`, `"guaranteed"`, `"100%"`, `"Direct Employer"`, or `"තහවුරු කළ"`.

RETURN ONLY VALID JSON (include your story-matched `custom_palette` AND `anim_style`: "snappy_whip"|"cinema_drift"|"editorial_slide"|"kinetic_punch"):
{
  "anim_style": "snappy_whip",
  "custom_palette": {"lightBg":"#F4EFE6","darkBg":"#0B1320","accent":"#F59E0B","accent2":"#38BDF8","danger":"#E11D48","preferDark":true},
  "shots": [ {"id":"s01","act":0,"type":"full_broll","mode":"dark","transition":"hard","sfx":"boom","weight":0.9,"bg_word":"...","badge":"...","headline":"...","subtext":"..."} ]
}
"""


def _si_ratio(text: str) -> float:
    si = sum(1 for c in (text or "") if 0x0D80 <= ord(c) <= 0x0DFF)
    lat = sum(1 for c in (text or "") if ("a" <= c.lower() <= "z"))
    return (si / (si + lat)) if (si + lat) > 0 else 0.0


def _clean_text(val: str, lang: str) -> str:
    txt = BEAT_LEAK_RE.sub("", CHECK_SYM_RE.sub("", str(val or ""))).strip()
    txt = BANNED_TXT_RE.sub("scam-screen කරපු" if lang == "si" else "scam-screened", txt)
    return txt


def _phrase_from_beat(beat_text: str, max_w: int = 5) -> str:
    ws = [w for w in re.split(r"\s+", (beat_text or "").strip()) if w]
    return " ".join(ws[:max_w]).rstrip(",.;:") if ws else "GIGNILO"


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

    for i, item in enumerate(raw_shots[:20]):
        sh = dict(item) if isinstance(item, dict) else {}
        st = str(sh.get("type") or "media_card")
        if st not in VALID_SHOT_TYPES:
            st = "media_card"
        if st == prev_t and st not in ("bot_card", "brand_outro"):
            st = "split_impact" if st != "split_impact" else "stat_slam"
        prev_t = st
        sh["type"] = st

        act_i = max(0, min(max_act, int(sh.get("act", min(int(i * len(acts) / max(1, len(raw_shots))), max_act)))))
        # Never allow bot_card / brand_outro in Beats 0..max_act-1!
        if act_i < max_act and st in ("bot_card", "brand_outro"):
            sh["type"] = "media_card"
            st = "media_card"
        sh["act"] = act_i
        sh["weight"] = max(0.7, min(1.8, float(sh.get("weight", 1.0))))
        if sh.get("mode") not in ("light", "dark", "alert"):
            sh["mode"] = "dark" if i % 2 == 1 else "light"
        sh["transition"] = sh.get("transition") if sh.get("transition") in ("hard", "whip-left", "whip-right", "whip-up", "zoom-punch", "flash") else TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]

        # Clamp numeric 2D chart payloads cleanly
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
        # Clean banned words & freeform check symbols from ALL string fields
        for fld in ("badge", "headline", "highlight", "subtext", "stat_label", "doc_excerpt", "bad_title", "bad_body", "good_title", "good_body", "f1_body", "f2_body", "left_body", "right_body", "clue", "top_label", "bottom_label", "caption_1", "caption_2", "bubble_text"):
            if sh.get(fld):
                sh[fld] = _clean_text(sh[fld], lang)

        # Single Wikipedia archival lead photo cap
        if sh.get("use_source_image"):
            if wiki_used:
                sh["use_source_image"] = False
            else:
                wiki_used = True

        beat_disp = str(acts[act_i].get("display") or "") if act_i < len(acts) else ""
        # Enforce non-empty target-language headline!
        if st not in ("browser_compare", "bot_card", "brand_outro"):
            hl = str(sh.get("headline") or "").strip()
            if not hl:
                sh["headline"] = _phrase_from_beat(beat_disp, 5)
            if st == "stat_slam" and not str(sh.get("stat_value") or "").strip():
                sh["stat_value"] = _phrase_from_beat(beat_disp, 2)
                sh["stat_label"] = sh.get("stat_label") or sh["headline"]
            elif lang == "si" and st not in ("sticker_hook", "stat_slam") and _si_ratio(hl) < 0.25 and _si_ratio(beat_disp) >= 0.35:
                sh["headline"] = _phrase_from_beat(beat_disp, 5)
                sh["highlight"] = ""

        # Ensure media-bearing shots have a safe concrete fallback query
        if st in ("full_broll", "media_card", "media_mosaic", "dual_video_split", "polaroid_stack") and not sh.get("media_query") and not sh.get("use_source_image"):
            sh["media_query"] = "city architecture documentary"
            sh["media_kind"] = "video" if st == "full_broll" else "photo"

        cleaned.append(sh)

    # Guarantee every beat 0..max_act-1 has >= 2 fast cuts (~2.4-3.4s each — ZERO boring 6s static holds!)
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        if a_i < max_act:
            if not grp:
                grp.append({"act": a_i, "type": "sticker_hook" if a_i == 0 else "media_card", "mode": "light" if a_i % 2 == 0 else "dark", "transition": TRANSITION_CYCLE[a_i % len(TRANSITION_CYCLE)], "weight": 1.0, "headline": _phrase_from_beat(beat_disp, 5), "media_query": "office desk laptop"})
            if len(grp) < 2:
                ws = beat_disp.split()
                tail_p = " ".join(ws[len(ws)//2 : len(ws)//2 + 4]).rstrip(",.;:") if len(ws) >= 6 else _phrase_from_beat(beat_disp, 4)
                grp.append({
                    "act": a_i,
                    "type": "split_impact" if a_i % 2 == 1 else "stat_slam",
                    "mode": "dark" if grp[-1].get("mode") != "dark" else "light",
                    "transition": TRANSITION_CYCLE[(a_i * 2 + 1) % len(TRANSITION_CYCLE)],
                    "weight": 0.85,
                    "bg_word": "FOCUS",
                    "stat_value": "KEY" if a_i % 2 == 0 else "",
                    "stat_label": tail_p,
                    "headline": tail_p,
                })
        else:
            # Final beat MUST have clean `bot_card` + `brand_outro`!
            has_bot = any(s["type"] == "bot_card" for s in grp)
            has_outro = any(s["type"] == "brand_outro" for s in grp)
            if not has_bot:
                grp.insert(0, {
                    "act": max_act, "type": "bot_card", "mode": "dark", "transition": "flash", "weight": 1.05,
                    "bg_word": "@GIGNILOBOT", "bot_handle": "@GigniloBot",
                    "bot_sub": "Telegram + WhatsApp Channels + Bot" if region == "lk" else "Telegram Channels + @GigniloBot",
                    "f1_title": "REMOTE JOBS • FREELANCE • TASKS • BOUNTIES",
                    "f1_body": "Skill/Qualification තිබුණත් නැතත් — Remote Jobs, Video Editing, Design, Web Dev & Tasks 24/7" if lang == "si" else ("Skill/Qualification ho ya na ho — Remote Jobs, Video Editing, Design, Web Dev & Bounties 24/7" if lang == "hi" else "Skill or no skill — Remote Jobs, Video Editing, Design, Web Dev, Tasks & Bounties 24/7"),
                    "f2_title": "SEARCH @GIGNILOBOT ON TELEGRAM • BIO LINK",
                    "f2_body": "Telegram Bot + Channels වලින් 24/7 scam-screen කරපු වැඩ + Free Scam Check" if lang == "si" else ("Telegram Bot + Channels par 24/7 scam-screened kaam + Free Scam Check" if lang == "hi" else "24/7 Telegram Bot & Channels + Free Scam Check on any offer"),
                })
            if not has_outro:
                grp.append({
                    "act": max_act, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "weight": 0.95,
                    "bg_word": "GIGNILO", "outro_pill": "NEVER PAY TO APPLY", "outro_handle": "@GigniloBot • Link in Bio",
                    "outro_sub": "Telegram Channels • WhatsApp Channel • Free Scam Check" if region == "lk" else "Free Telegram Channels • @GigniloBot Scam Check",
                })
            # Ensure brand_outro is strictly last
            grp.sort(key=lambda x: 99 if x["type"] == "brand_outro" else (50 if x["type"] == "bot_card" else 10))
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
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    acts_txt = "\n".join(f"BEAT {i} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts))
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")
    fmt_guide = FORMAT_GUIDES.get(format_id, FORMAT_GUIDES["cinema_vox"])

    prompt = (
        f"ASSIGNED VIDEO FORMAT: `{format_id}`\n"
        f"FORMAT CREATIVE DIRECTION: {fmt_guide}\n"
        f"BASE STYLE SEED: `{style_id}` | LANGUAGE: `{lang}` | REGION: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki}\n"
        f"SOURCE STORY: {script.get('source_title', '')}\n\n"
        f"{acts_txt}\n\n"
        f"REAL REGION-SAFE JOBS (use ONLY if logically matching this story): {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"Think like a fresh Creative Director! Choose a unique story-matched `custom_palette`, pick an `anim_style`, and plan 15–17 brisk, visually diverse cuts across ALL {len(acts)} beats (2–3 cuts per beat — keep Beat 5 brisk with 3 fast cuts so the outro never drags!). "
        "Follow the FORMAT CREATIVE DIRECTION strictly so this video looks completely different from previous templates. NEVER mention skill questions / skill ප්‍රශ්න!"
    )

    stage = "script_si" if lang == "si" else "storyboard"
    res = router.complete_messages(
        stage,
        [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt}],
        expect_json=True,
        temperature=0.52,
        use_cache=False,
    )
    payload = res.get("json") or {}
    raw = payload.get("shots") or payload.get("scenes") or []
    if len(raw) < 6:
        raise RuntimeError(f"Studio director returned too few shots ({len(raw)})")

    shots = normalize_studio_shots(raw, acts, jobs, lang=lang, region=region)
    # Give brand_outro brisk weight (0.65) so it stays crisp ~3.5s instead of dragging 7s!
    for sh in shots:
        if sh.get("type") == "brand_outro":
            sh["weight"] = 0.65
    meta = {
        "format_id": format_id,
        "anim_style": str(payload.get("anim_style") or "snappy_whip"),
        "custom_palette": payload.get("custom_palette") if isinstance(payload.get("custom_palette"), dict) else None,
    }
    return shots, meta
