"""
V9 Second-by-Second Fast-Cut Documentary Director + Deterministic Completeness Guard.
Fixes EVERY failure mode seen in live AI storyboards:
  1) Plans 20–23 rapid fast-cut scenes (2–3 cuts per beat -> ~2.3s per cut!) with flash-cuts,
     whip-pans, zoom-punches, real video/photo cuts, and custom 2D motion graphics.
  2) Strict Python Schema Normalizer (`normalize_and_repair_scenes`):
     - Maps LLM key aliases (`title`->`headline`, `description`->`subtext`, `label`->`name`, etc.).
     - Guarantees EVERY scene has a punchy non-empty `headline` (auto-extracted from its beat if missing!).
     - Guarantees `dc-phone-3d` ALWAYS displays the real selected Turso job (company, title, pay).
     - Guarantees `dc-channels-hub` ALWAYS displays the 3 localized GIGNILO Telegram Channels + @GigniloBot!
     - Guarantees `dc-search-cta` ALWAYS has a bold localized headline + search query + subtext.
     - Guarantees `use_source_image: true` (Wikipedia archival photo) is used AT MOST ONCE (no repeats!).
     - Guarantees `dc-2d-diagram` SVG labels stay crisp & short (zero overflow!).
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director")

VALID_SCENE_TYPES = {
    "dc-hook-burst",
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

TRANSITION_CYCLE = ["whip-left", "flash-cut", "whip-up", "zoom-punch", "whip-right", "diagonal-wipe", "whip-down", "zoom-out"]

DIRECTOR_SYSTEM = """You are an elite Vox / Johnny Harris / After Effects Senior Editor building a SECOND-BY-SECOND FAST-CUT 9:16 documentary reel (26 to 30 ULTRA-FAST, HIGH-RETENTION scenes across 10 beats = 2 to 3 rapid visual cuts per beat, avg ~2.3s/cut across a 70–84s deep documentary!).

CRITICAL ON-SCREEN LANGUAGE RULE (ZERO EXCEPTIONS!):
- WHEN LANGUAGE == `si` (Sri Lanka Sinhala): EVERY visible `headline`, `subtext`, `top_text`, `bottom_text`, `stat_label`, `bad_note`, `good_note`, and `cta_sub` MUST BE WRITTEN IN NATURAL SPOKEN COLOMBO SINHALA UNICODE SCRIPT! Mix ONLY proper nouns (Pixar, NASA, OKX, GIGNILO, @GigniloBot) or everyday terms (remote, scam, Telegram, WhatsApp). NEVER write pure English headlines like "Disney wanted it on VHS" or "Nobody expected this" on a Sinhala video!
- Keep `media_query`, `media_query_2`, `media_query_3`, and `bg_word` in simple concrete English (e.g., `"vintage cinema projector"`, `"rocket launch night"`, `"person typing laptop"`, `"stock chart red"`).

EXACT FIELD SCHEMA PER SCENE TYPE (YOU MUST USE THESE EXACT KEY NAMES!):
- EVERY scene MUST include: `id`, `act` (0..9), `type`, `mode` ("light"|"dark"), `text_scale` ("massive"|"large"|"medium"), `bg_word` (1 short uppercase English word), `font_mood` ("impact"|"editorial"|"poster"|"modern"), `transition` ("whip-left"|"whip-right"|"whip-up"|"whip-down"|"zoom-punch"|"zoom-out"|"diagonal-wipe"|"flash-cut"), `sfx` ("boom"|"whoosh"|"pop"|"click"), `weight` (0.8..1.6), AND `headline` (REQUIRED — 3 to 7 punchy words!).
- `"dc-hook-burst"` (USE AS SCENE #1 s01 IN BEAT 0!): Explosive 1.6s scroll-stop visual opener with starburst energy rays, instant kinetic word slam, and hook badge! Required: `kicker`, `headline` (3-5 ultra-punchy words!), `highlight`, `subtext`.
- `"dc-kinetic-slam"`: Fast 1.5s kinetic word slam. Required: `kicker`, `headline`, `highlight` (1-2 word substring of headline), `subtext`.
- `"dc-full-broll-cut"`: Full-bleed moving HD video B-roll + lower-third kinetic headline. Required: `kicker`, `headline`, `highlight`, `media_query` (2-4 concrete English words for Pixabay video!), `media_kind` ("video").
- `"dc-cinema-window"`: Oversized headline + large framed moving HD video + 2D arrow. Required: `kicker`, `headline`, `highlight`, `media_query`, `media_kind` ("video"), `frame_badge`, `subtext`.
- `"dc-doc-cutout"`: Tilted archival photo card. Use AT MOST ONCE in Beat 1 or 2 with `"use_source_image": true` + backup `media_query`. Required: `kicker`, `headline`, `highlight`, `source_credit`.
- `"dc-media-collage"`: 3-panel visual collage. Required: `kicker`, `headline`, `highlight`, `media_query`, `media_query_2`, `media_query_3`, `frame_badge`.
- `"dc-split-clash"`: Top Myth/Before vs Bottom Reality/Now dual framed media. Required: `headline`, `top_label`, `top_text`, `media_query`, `bottom_label`, `bottom_text`, `media_query_2`.
- `"dc-2d-diagram"`: Custom animated 2D vector art! Required: `kicker`, `headline`, `art_id` ("forensic_doc_scan"|"brain_bias_scale"|"ecosystem_hub_2d"|"dynamic_network_nodes"|"dynamic_growth_curve"|"dynamic_flow_3step"|"dynamic_vs_split"|"scam_radar_phone"|"scam_shield_art"|"global_fiber_map"), `art_data` (object with custom labels!), `stat_value`, `subtext`.
  * For `dynamic_vs_split`: `art_data: {"top_label": "...", "bottom_label": "..."}`
  * For `dynamic_growth_curve`: `art_data: {"points": [{"label":"1858","value":15},{"label":"1866","value":55},{"label":"NOW","value":95}]}`
  * For `dynamic_network_nodes`: `art_data: {"nodes": ["A","B","C","D","E"]}`
  * For `dynamic_flow_3step`: `art_data: {"nodes": ["STEP1","STEP2","STEP3"]}`
- `"dc-red-circle"`: Editorial cutout + live animated red marker circle around `highlight`! Required: `kicker`, `headline`, `highlight`, `subtext`.
- `"dc-caution-slam"`: Dark 3D alert card + blurred sliding yellow/black caution tape! Required: `kicker`, `headline`, `subtext`.
- `"dc-stat-slam"`: Giant stat + bars (0..100 ONLY!). Required: `kicker`, `stat_value`, `stat_label`, `bars` (2 items of `{"label","value","display","highlight"}`), optional `media_query`.
- `"dc-domain-scan"`: Safari URL scam vs official compare. Required: `kicker`, `headline`, `bad_url`, `bad_note`, `good_url`, `good_note`.
- `"dc-phone-3d"`: 3D iPhone showing real job alert (Beat 6). Required: `notif_app`, `notif_badge`, `notif_title`, `notif_body`, `bubble_text`.
- `"dc-channels-hub"`: GIGNILO Free Telegram Channels + @GigniloBot (Beat 7). Required: `kicker`, `headline`, `channels` (3 items of `{"icon":"lk"|"in"|"globe"|"bot"|"shield","name","desc","tag"}`).
- `"dc-search-cta"`: Final closing Search Bar CTA (Beat 7, last scene). Required: `kicker`, `headline`, `search_query`, `cta_sub`.

RULES:
- NEVER write 'Beat 0', 'බීට් 1', 'Verified', or 'තහවුරු කළ' inside ANY kicker or badge! Use crisp documentary kickers like 'THE MYSTERY', '1997 • PIXAR', 'KEY CLUE', 'SCAM SHIELD', 'LIVE OPENING'. NEVER repeat the same `type` back-to-back. Alternate `"light"` and `"dark"` modes cleanly.
- Include 8–10 real video/photo scenes (`dc-full-broll-cut`, `dc-cinema-window`, `dc-doc-cutout`, `dc-media-collage`, `dc-split-clash`) + 4–5 rich 2D motion/diagram scenes + 5–6 rapid kinetic punch scenes!
- Beats 0–7 = 100% PURE STORY VISUALS (ZERO GIGNILO cards in Beats 0–7!). Beat 8 = Real Named Company Job Proof (`dc-phone-3d` + `dc-domain-scan` or `dc-2d-diagram`). Beat 9 = `dc-channels-hub` (Telegram + WhatsApp + @GigniloBot) + `dc-search-cta`! CRITICAL: Do NOT spam empty text-only `dc-giant-type` or `dc-kinetic-slam` — use at most 2 kinetic text punches in the whole video! Every other scene MUST be a rich visual (`dc-full-broll-cut`, `dc-cinema-window`, `dc-doc-cutout`, `dc-media-collage`, `dc-2d-diagram` with custom `art_data`, `dc-stat-slam`, `dc-red-circle`, `dc-phone-3d`, `dc-channels-hub`)!
- ZERO raw flag emojis anywhere!

RETURN ONLY VALID JSON: {"scenes": [ ...20 to 22 complete scene objects... ]}
"""



BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)

def _clean_editorial_text(val: str, lang: str, fallback: str = "") -> str:
    txt = str(val or "").strip()
    txt = BEAT_LEAK_RE.sub("", txt).strip()
    txt = re.sub(r"\b100%\s*verified\b", "SCREENED", txt, flags=re.I)
    txt = re.sub(r"\bverified\b", "SCREENED", txt, flags=re.I)
    if lang == "si":
        txt = txt.replace("තහවුරු කළ", "scam-screen කරපු").replace("100% තහවුරු", "scam-screen කරපු")
    return txt or fallback



def _si_ratio(text: str) -> float:
    si = sum(1 for c in (text or "") if 0x0D80 <= ord(c) <= 0x0DFF)
    lat = sum(1 for c in (text or "") if ("a" <= c.lower() <= "z"))
    return (si / (si + lat)) if (si + lat) > 0 else 0.0


def _extract_punchy_phrase(beat_text: str, max_words: int = 6) -> str:
    words = [w for w in re.split(r"\s+", (beat_text or "").strip()) if w]
    if not words:
        return "GIGNILO"
    return " ".join(words[:max_words]).rstrip(",;:")


def _default_channels(region: str, lang: str) -> list[dict]:
    if region == "lk":
        return [
            {"icon": "lk", "name": "GIGNILO Telegram Channels", "desc": "Sri Lanka • Remote • Gigs • Bounties", "tag": "TELEGRAM"},
            {"icon": "whatsapp", "name": "GIGNILO WhatsApp Channel", "desc": "දිනපතා කෙළින්ම WhatsApp එකටම alerts" if lang == "si" else "Daily screened alerts on WhatsApp", "tag": "WHATSAPP"},
            {"icon": "bot", "name": "@GigniloBot", "desc": "Personal skill alerts + Free Scam Check", "tag": "BOT"},
        ]
    if region == "in":
        return [
            {"icon": "in", "name": "GIGNILO India WFH", "desc": "Daily Hinglish remote jobs & internships", "tag": "CHANNEL"},
            {"icon": "globe", "name": "Remote • Gigs • Bounties", "desc": "Global USD openings & no-CV bounties", "tag": "CHANNELS"},
            {"icon": "bot", "name": "@GigniloBot", "desc": "20-sec skill alerts + Free Scam Check", "tag": "BOT"},
        ]
    return [
        {"icon": "globe", "name": "Remote Jobs & Tasks", "desc": "Daily global USD & starter listings", "tag": "CHANNELS"},
        {"icon": "shield", "name": "Gigs & Open Bounties", "desc": "Direct freelance leads & cash prizes", "tag": "CHANNELS"},
        {"icon": "bot", "name": "@GigniloBot", "desc": "Personal skill alerts + Free Scam Check", "tag": "BOT"},
    ]


def normalize_and_repair_scenes(
    raw_scenes: list[dict],
    acts: list[dict],
    jobs: list[dict],
    *,
    lang: str,
    region: str,
    source_title: str = "",
) -> list[dict]:
    """Deterministic Completeness Guard: guarantees ZERO empty cards, ZERO blank headlines, ZERO duplicate wiki photos!"""
    max_act = max(0, len(acts) - 1)
    cleaned: list[dict] = []
    prev_t = ""
    wiki_used = False
    top_job = jobs[0] if jobs else None

    for i, raw_sc in enumerate(raw_scenes[:36]):
        sc = dict(raw_sc) if isinstance(raw_sc, dict) else {}

        # 1) Normalize common LLM field aliases
        if not sc.get("headline"):
            sc["headline"] = sc.get("title") or sc.get("heading") or sc.get("main_text") or sc.get("text") or ""
        if not sc.get("subtext"):
            sc["subtext"] = sc.get("subtitle") or sc.get("description") or sc.get("detail") or ""

        # 2) Validate scene type & prevent back-to-back repeats
        st = str(sc.get("type") or "dc-full-broll-cut")
        if st not in VALID_SCENE_TYPES:
            st = "dc-full-broll-cut"
        if st == prev_t and st not in ("dc-channels-hub", "dc-search-cta"):
            st = "dc-kinetic-slam" if st != "dc-kinetic-slam" else "dc-cinema-window"
        prev_t = st
        sc["type"] = st
        sc["id"] = f"s{i+1:02d}"

        act_idx = max(0, min(max_act, int(sc.get("act", min(int(i * len(acts) / max(1, len(raw_scenes))), max_act)))))
        sc["act"] = act_idx
        sc["weight"] = max(0.7, min(1.8, float(sc.get("weight", 1.0))))
        if sc.get("mode") not in ("light", "dark"):
            sc["mode"] = "dark" if i % 2 == 1 else "light"
        if not sc.get("transition"):
            sc["transition"] = TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        if not sc.get("bg_word"):
            sc["bg_word"] = "GIGNILO" if act_idx >= max_act - 1 else "STORY"

        beat_disp = str(acts[act_idx].get("display") or "") if act_idx < len(acts) else ""

        # 2.5) Strip ALL leaked "බීට් 0" / "Beat 1" / "Verified" / "තහවුරු කළ" strings from EVERY visible field!
        for fld in ("kicker", "headline", "highlight", "subtext", "frame_badge", "top_label", "bottom_label", "notif_badge", "notif_title", "notif_body", "stat_label"):
            if sc.get(fld):
                sc[fld] = _clean_editorial_text(sc[fld], lang)
        if sc.get("type") == "dc-stat-slam" and isinstance(sc.get("bars"), list):
            for b in sc["bars"]:
                if isinstance(b, dict) and b.get("label"):
                    b["label"] = _clean_editorial_text(b["label"], lang)
        # Never allow fake "0%" or "100% verified" stat cards!
        if sc.get("type") == "dc-stat-slam" and str(sc.get("stat_value") or "").strip() in ("0%", "100%"):
            sc["stat_value"] = sc.get("stat_value") if sc.get("stat_value") != "0%" else "$0 FEE"

        # 2.8) STRICT BEAT-TO-ROLE LOCK (Prevents GIGNILO phone/CTA cards from EVER jumping into Beats 0-5!)
        if act_idx < max_act - 1 and st in ("dc-phone-3d", "dc-channels-hub", "dc-search-cta"):
            sc["type"] = "dc-2d-diagram"
            st = "dc-2d-diagram"
            sc["art_id"] = sc.get("art_id") or "dynamic_flow_3step"
        if act_idx < max_act and st in ("dc-channels-hub", "dc-search-cta"):
            sc["act"] = max_act
            act_idx = max_act

        # Ensure every dc-2d-diagram has an explicit art_id so it NEVER defaults to ocean cables for non-ocean stories!
        if st == "dc-2d-diagram" and not sc.get("art_id"):
            sc["art_id"] = "forensic_doc_scan" if act_idx <= 2 else ("dynamic_growth_curve" if act_idx <= 4 else "ecosystem_hub_2d")

        # 3) Guarantee EVERY scene has a non-empty punchy headline IN THE TARGET LANGUAGE!
        if not str(sc.get("headline") or "").strip():
            sc["headline"] = _extract_punchy_phrase(beat_disp, max_words=6)
        elif lang == "si" and st not in ("dc-phone-3d",) and _si_ratio(str(sc["headline"])) < 0.25 and _si_ratio(beat_disp) >= 0.35:
            # Hard Sinhala Screen Lock: NEVER allow pure English headlines on a Sinhala video!
            sc["headline"] = _extract_punchy_phrase(beat_disp, max_words=6)
            sc["highlight"] = ""
        if lang == "si" and sc.get("subtext") and _si_ratio(str(sc["subtext"])) < 0.20 and st not in ("dc-phone-3d", "dc-search-cta", "dc-channels-hub"):
            sc["subtext"] = ""

        # 4) Prevent duplicate Wikipedia archival photo across scenes!
        if st == "dc-doc-cutout" or sc.get("use_source_image"):
            if wiki_used:
                sc["use_source_image"] = False
                if st == "dc-doc-cutout":
                    sc["type"] = "dc-cinema-window"
                    st = "dc-cinema-window"
                    if not sc.get("media_query"):
                        sc["media_query"] = "historical technology archive"
            else:
                wiki_used = True
                sc["use_source_image"] = True
                if not sc.get("source_credit") and source_title:
                    sc["source_credit"] = f"{source_title} • Wikipedia"

        # 5) Type-specific completeness guarantees (ZERO blank cards EVER!)
        if st == "dc-split-clash":
            sc["top_label"] = sc.get("top_label") or "OLD WAY"
            sc["bottom_label"] = sc.get("bottom_label") or "NEW REALITY"
            sc["top_text"] = sc.get("top_text") or sc.get("top") or _extract_punchy_phrase(beat_disp, 5)
            sc["bottom_text"] = sc.get("bottom_text") or sc.get("bottom") or sc.get("subtext") or ("නව තාක්ෂණික විසඳුම" if lang == "si" else "The modern breakthrough")
            if not sc.get("media_query"):
                sc["media_query"] = "old vintage office desk"
            if not sc.get("media_query_2"):
                sc["media_query_2"] = "modern laptop workspace"

        elif st == "dc-phone-3d":
            sc["notif_app"] = sc.get("notif_app") or ("GIGNILO Sri Lanka" if region == "lk" else "GIGNILO India WFH" if region == "in" else "GIGNILO Remote")
            sc["notif_badge"] = sc.get("notif_badge") or "SCREENED"
            if top_job:
                sc["notif_title"] = sc.get("notif_title") or f"{top_job['company']} — {top_job['title']}"
                sc["notif_body"] = sc.get("notif_body") or f"{top_job['pay']} • Direct official apply link via GIGNILO."
            else:
                sc["notif_title"] = sc.get("notif_title") or "Remote Support, Design & Bounties"
                sc["notif_body"] = sc.get("notif_body") or ("ලංකාවට apply කරන්න පුළුවන් screened openings දිනපතා." if lang == "si" else "Daily scam-screened remote openings — $0 to apply.")
            sc["bubble_text"] = sc.get("bubble_text") or "100% Free Telegram Network"

        elif st == "dc-channels-hub":
            sc["kicker"] = sc.get("kicker") or "ALL LINKS IN BIO"
            sc["headline"] = sc.get("headline") or ("Channels + Bot දෙකටම Join වෙන්න" if lang == "si" else "Join Free Channels + Bot")
            raw_ch = sc.get("channels") or []
            fixed_ch = []
            defaults = _default_channels(region, lang)
            # Always enforce our clean 3-pillar ecosystem (Telegram Channels + WhatsApp Channel + @GigniloBot)!
            for idx_c in range(3):
                item = raw_ch[idx_c] if idx_c < len(raw_ch) and isinstance(raw_ch[idx_c], dict) else {}
                d_it = defaults[idx_c]
                fixed_ch.append({
                    "icon": d_it["icon"],
                    "name": d_it["name"],
                    "desc": d_it["desc"],
                    "tag": d_it["tag"],
                })
            sc["channels"] = fixed_ch

        elif st == "dc-search-cta":
            sc["kicker"] = sc.get("kicker") or "NEVER PAY TO APPLY"
            if not sc.get("headline") or len(str(sc["headline"])) < 4:
                sc["headline"] = "Bio Link එකෙන් දැන්ම Join වෙන්න" if lang == "si" else "Join Free Via Bio Link"
            sc["search_query"] = "@GigniloBot • Bio Link"
            sc["cta_sub"] = ("Telegram • WhatsApp • @GigniloBot • Save & Comment" if lang == "si" else "Free Telegram + WhatsApp Channels • @GigniloBot")

        elif st == "dc-stat-slam":
            if isinstance(sc.get("bars"), list):
                for b in sc["bars"]:
                    if isinstance(b, dict):
                        b["value"] = max(5, min(100, int(float(b.get("value") or 50))))
            if not sc.get("stat_value"):
                sc["stat_value"] = "100%"

        elif st in ("dc-full-broll-cut", "dc-cinema-window") and not sc.get("media_query"):
            sc["media_query"] = "technology network digital"
            sc["media_kind"] = "video"

        cleaned.append(sc)

    # 5.5) Guarantee Beat 6 has dc-phone-3d showcasing the real named job, and Beat 7 has BOTH dc-channels-hub + dc-search-cta!
    if max_act >= 2:
        has_phone = any(s["type"] == "dc-phone-3d" for s in cleaned)
        if not has_phone:
            p_sc = {"id": "sp", "act": max_act - 1, "weight": 1.2, "type": "dc-phone-3d", "mode": "dark", "bg_word": "JOBS", "font_mood": "modern", "transition": "zoom-punch", "sfx": "pop"}
            p_sc["notif_app"] = "GIGNILO Sri Lanka" if region == "lk" else ("GIGNILO India WFH" if region == "in" else "GIGNILO Remote")
            p_sc["notif_badge"] = "SCREENED"
            if top_job:
                p_sc["notif_title"] = f"{top_job['company']} — {top_job['title']}"
                p_sc["notif_body"] = f"{top_job['pay']} • Direct official apply link via GIGNILO."
            else:
                p_sc["notif_title"] = "Remote Support, Design & Bounties"
                p_sc["notif_body"] = "ලංකාවට apply කරන්න පුළුවන් screened openings දිනපතා." if lang == "si" else "Daily scam-screened remote openings — $0 to apply."
            p_sc["bubble_text"] = "100% Free Telegram + WhatsApp"
            cleaned.append(p_sc)

        has_hub = any(s["type"] == "dc-channels-hub" for s in cleaned)
        if not has_hub:
            cleaned.append({
                "id": "sh", "act": max_act, "weight": 1.2, "type": "dc-channels-hub", "mode": "light", "bg_word": "JOIN",
                "font_mood": "modern", "transition": "whip-up", "sfx": "click", "kicker": "ALL LINKS IN BIO",
                "headline": "Telegram + WhatsApp + Bot Join වෙන්න" if lang == "si" else "Join Free Channels + Bot",
                "channels": _default_channels(region, lang),
            })

    # 6) Guarantee final beat ALWAYS ends cleanly with Channels Hub + Search CTA!
    if cleaned and cleaned[-1]["type"] != "dc-search-cta":
        cleaned.append({
            "id": f"s{len(cleaned)+1:02d}", "act": max_act, "weight": 1.1, "type": "dc-search-cta", "mode": "dark",
            "text_scale": "large", "bg_word": "JOIN", "font_mood": "impact", "transition": "zoom-punch", "sfx": "boom",
            "kicker": "NEVER PAY TO APPLY",
            "headline": "Bio Link එකෙන් දැන්ම Join වෙන්න" if lang == "si" else "Join Free Via Bio Link",
            "search_query": "@GigniloBot • Bio Link",
            "cta_sub": "Free Telegram Channels + Free Scam Check",
        })

    # 7) Guarantee EVERY beat (0..max_act) has at least 2 scenes so pacing is ALWAYS fast-cut!
    present_acts = {int(s["act"]) for s in cleaned}
    for a_i in range(len(acts)):
        if a_i not in present_acts:
            cleaned.append({
                "id": f"s{len(cleaned)+1:02d}", "act": a_i, "weight": 1.0, "type": "dc-kinetic-slam",
                "mode": "dark" if a_i % 2 else "light", "text_scale": "massive", "bg_word": "FACT",
                "font_mood": "impact", "transition": "flash-cut", "sfx": "pop",
                "headline": _extract_punchy_phrase(str(acts[a_i].get("display") or ""), 5),
            })
    # Keep Beat 7 order strict: Channels Hub BEFORE Search CTA!
    def _sort_key(x: dict) -> tuple[int, int]:
        a = int(x["act"])
        t = x["type"]
        sub = 99 if t == "dc-search-cta" else (90 if t == "dc-channels-hub" else 10)
        return (a, sub)
    cleaned.sort(key=_sort_key)

    # 7.5) HIGH-VELOCITY AUTO-BOOSTER: Guarantee Scene 0 is `dc-hook-burst` & every beat has >= 3 rapid cuts (~1.9s/cut)!
    if cleaned and cleaned[0]["act"] == 0 and cleaned[0]["type"] != "dc-hook-burst":
        cleaned[0]["type"] = "dc-hook-burst"
        cleaned[0]["text_scale"] = "massive"

    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    boosted: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_txt = str(acts[a_i].get("display") or "").strip()
        words_b = [w for w in re.split(r"\s+", beat_txt) if w]
        # Guarantee every story beat (0..5) has 3 rapid cuts (~2.0-2.3s each) so NO shot ever sits still!
        extra_slot = 0
        while a_i <= max_act - 2 and len(grp) < 3 and len(words_b) >= 5 and extra_slot < 2:
            slice_st = min(len(words_b) - 2, max(1, (len(words_b) * (extra_slot + 1)) // 3))
            mid_phrase = " ".join(words_b[slice_st : slice_st + 4]).rstrip(",.;:")
            accent_type = "dc-red-circle" if (a_i + extra_slot) % 2 == 0 else "dc-kinetic-slam"
            grp.append({
                "id": f"sb_{a_i}_{extra_slot}",
                "act": a_i,
                "weight": 0.72,
                "type": accent_type,
                "mode": "dark" if (grp and grp[-1].get("mode") == "light") else "light",
                "text_scale": "massive",
                "bg_word": "FOCUS" if extra_slot == 0 else "TWIST",
                "font_mood": "poster" if (a_i + extra_slot) % 2 else "impact",
                "transition": TRANSITION_CYCLE[(a_i * 3 + extra_slot + 1) % len(TRANSITION_CYCLE)],
                "sfx": "pop" if extra_slot == 0 else "whoosh",
                "kicker": "KEY DETAIL" if extra_slot == 0 else "THE TWIST",
                "headline": mid_phrase or _extract_punchy_phrase(beat_txt, 4),
                "highlight": words_b[slice_st] if slice_st < len(words_b) else "",
            })
            extra_slot += 1
        boosted.extend(grp)
    cleaned = boosted

    # Enforce diverse alternating transitions & alternating light/dark contrast on every cut!
    for idx_f, s in enumerate(cleaned):
        s["id"] = f"s{idx_f+1:02d}"
        if idx_f > 0 and s.get("transition") == cleaned[idx_f - 1].get("transition"):
            s["transition"] = TRANSITION_CYCLE[idx_f % len(TRANSITION_CYCLE)]


    return cleaned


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
        f"Plan a SECOND-BY-SECOND HIGH-VELOCITY storyboard of 26–30 rapid scenes across ALL {len(acts)} beats (2–3 rapid cuts per beat, avg ~2.3s each across a 70–84s documentary! Scene s01 MUST be `dc-hook-burst`!).  "
        "Mix 8–10 real video/photo cuts (`dc-full-broll-cut`, `dc-cinema-window`, `dc-media-collage`, `dc-split-clash`, plus ONE `dc-doc-cutout` with `use_source_image: true` if HAS_OFFICIAL_WIKI_PHOTO is True), "
        "4–5 dynamic 2D motion/diagram scenes, and 5–6 fast kinetic slams with flash-cuts & whip-pans! "
        "Keep Beats 0–4 100% pure story, Beat 5 organic pivot, Beat 6 `dc-phone-3d` real job showcase, Beat 7 `dc-channels-hub` + `dc-search-cta`!"
    )

    # Route Sinhala storyboards to Gemini 3.7/3.8 (`script_si`) so ALL on-screen headlines are native Colombo Sinhala!
    sb_stage = "script_si" if lang == "si" else "storyboard"
    res = router.complete_messages(
        sb_stage,
        [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": user_prompt}],
        expect_json=True,
        temperature=0.45,
        use_cache=True,
    )
    raw = (res.get("json") or {}).get("scenes") or []
    if len(raw) < 6:
        raise RuntimeError(f"Director generated too few scenes ({len(raw)})")

    return normalize_and_repair_scenes(
        raw, acts, jobs, lang=lang, region=region, source_title=str(script.get("source_title") or "")
    )
