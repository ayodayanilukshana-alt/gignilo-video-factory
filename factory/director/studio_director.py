"""
V28 Simple Human-Edited Cinema Director (`factory/director/studio_director.py`).
ZERO goofy coded widgets! ZERO cartoon TVs, clothespins, Figma boxes, globes, eyes, or neon bubbles!
Plans a clean, natural CapCut/Premiere-style documentary edit using ONLY 3 authentic visual types:
  - `cinema_clip`: Full-screen edge-to-edge real HD video or real photo with gentle zoom/pan.
  - `photo_focus`: Uncropped real portrait/archival photo over a softly blurred dark backdrop.
  - `clean_outro`: Minimal 3.5-second closing screen ONLY at the very end when `@GigniloBot` is spoken.
Also enforces STRICT Beat Isolation so Beat 4/5 GIGNILO shots NEVER leak into Beats 0-3!
"""
import json
import logging
import math
import random
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

VALID_SHOT_TYPES = {"cinema_clip", "photo_focus", "clean_outro"}
MEDIA_SHOT_TYPES = {"cinema_clip", "photo_focus"}
FORMAT_ARCHETYPES = ["cinema_vox"]

CHECK_SYM_RE = re.compile(r"[✓✔✕✖✗✅❌]")
BEAT_LEAK_RE = re.compile(r"(?:බීට්|beat|act|scene)\s*\d+\s*[-–—:•|]*\s*", re.I)
BANNED_TXT_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|direct\s+employer|skill\s+questions?)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|skill\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර)",
    re.I,
)
GIGNILO_LEAK_RE = re.compile(r"\b(gignilo|freelance|remote\s+job|24/7|bio\s+link|telegram\s+bot|bounties)\b", re.I)

DIRECTOR_SYSTEM = """You are a senior human documentary video editor cutting a clean, natural, viral 9:16 video in Premiere Pro / CapCut.

KEEP IT SIMPLE, REAL, AND HUMAN-EDITED:
- Use ONLY real moving HD videos (`"cinema_clip"`, `media_kind: "video"`) and real uncropped photos (`"photo_focus"`, `media_kind: "photo"`), ending with ONE minimal `"clean_outro"` ONLY at the very end of Beat 5!
- DO NOT design gimmicky UI boxes, fake tweets, cartoon props, or giant text slides! Let the real video/photo tell the story while subtitles carry the narration.
- Put `"label"` ONLY on shots where a short 2-3 word documentary caption genuinely helps (e.g. `"Virat Kohli"`, `"Visakhapatnam, 2026"`, `"1932 • Australia"`). Leave `"label": ""` on most shots so the screen stays clean and uncluttered!
- Whenever ANY real person, cricketer, historical figure, monument, temple, ship, city, or animal is mentioned in a beat, set exact English `"entity_name"` (e.g. `"Virat Kohli"`, `"Sachin Tendulkar"`, `"Sigiriya"`, `"Emu"`) and use `"photo_focus"` (`media_kind: "photo"`) so their face/subject is shown clearly without cropping!
- For scenic/action/mood shots, use `"cinema_clip"` with `media_kind: "video"` and a simple, concrete 2-4 word English `media_query` that actually exists on stock video libraries (e.g. `"ocean underwater diver"`, `"cricket stadium night"`, `"creative person laptop desk"`, `"video editor monitor studio"`, `"smartphone typing night"`).
- Set `"shot_mood"` (`"action"|"mystery"|"triumph"|"tension"|"calm"|"history"|"work"`) on EVERY shot so our Vision Gate blocks off-topic or watermarked photos!
- Put `"spoken_anchor"` (exact 2-3 consecutive words from that beat's `display` text) on EVERY shot for tight sync.
- STRICT BEAT ISOLATION: Beats 0, 1, 2, 3 MUST ONLY show visuals for the STORY! NEVER put laptop/work/GIGNILO visuals in Beats 0-3!

RETURN ONLY COMPACT VALID JSON:
{
  "shots": [
    {"act":0,"type":"cinema_clip","media_kind":"video","media_query":"ocean diver deep blue","entity_name":"","shot_mood":"mystery","spoken_anchor":"exact words","label":""}
  ]
}
"""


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
    return txt[:48]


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
                if isinstance(item, dict):
                    shots_rec.append(item)
                pos = end_pos
            except Exception:
                nxt = repaired.find("},{", pos + 1)
                if nxt == -1:
                    break
                pos = nxt + 2
    return {"shots": shots_rec} if shots_rec else {}


def _call_director_chunk(router: RelayRouter, stage: str, prompt: str) -> dict:
    payload: dict = {}
    try:
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt}],
            expect_json=True,
            temperature=0.35,
            use_cache=False,
        )
        payload = res["json"] if isinstance(res.get("json"), dict) else _parse_and_repair_json(str(res.get("text") or res.get("content") or ""))
    except Exception as e1:
        log.warning("Director chunk retry (%s)", str(e1)[:110])

    if len(payload.get("shots") or payload.get("scenes") or []) < 3:
        try:
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\nReturn compact valid JSON only."}],
                expect_json=False,
                temperature=0.25,
                use_cache=False,
            )
            raw_txt = str(res2.get("text") or res2.get("content") or "")
            payload = res2["json"] if (isinstance(res2.get("json"), dict) and res2["json"]) else _parse_and_repair_json(raw_txt)
        except Exception as e2:
            log.warning("Director chunk fallback (%s)", str(e2)[:110])
    return payload


WORK_BROLL_POOL = [
    ("video editor timeline monitor studio", "work"),
    ("graphic designer tablet stylus desk", "work"),
    ("web developer coding laptop night", "work"),
    ("freelancer working laptop cafe window", "work"),
    ("hands texting smartphone message dark", "work"),
    ("creative desk dual monitor workspace", "work"),
    ("person working laptop home office sunrise", "work"),
    ("designer color palette computer monitor", "work"),
    ("typing keyboard close up neon desk", "work"),
    ("remote worker coffee laptop notebook", "work"),
]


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
    wiki_used = False
    used_queries: set[str] = set()
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", story_topic)[:4]) or "documentary world"

    for i, item in enumerate(raw_shots[:28]):
        if not isinstance(item, dict):
            continue
        sh = dict(item)
        act_i = max(0, min(max_act, int(sh.get("act", 0))))
        sh["act"] = act_i

        # Enforce strict 3-type clean cinema vocabulary
        raw_t = str(sh.get("type") or "cinema_clip").strip().lower()
        if raw_t in ("clean_outro", "brand_outro") and act_i == max_act:
            st = "clean_outro"
        elif raw_t == "photo_focus" or (sh.get("entity_name") and str(sh.get("media_kind") or "") == "photo"):
            st = "photo_focus"
        else:
            st = "cinema_clip"
        sh["type"] = st

        # STRICT BEAT ISOLATION: Never allow GIGNILO/work text or queries inside Story Beats 0..3!
        if act_i <= 3:
            for k_chk in ("label", "headline", "media_query"):
                if GIGNILO_LEAK_RE.search(str(sh.get(k_chk) or "")):
                    sh[k_chk] = q_topic if k_chk == "media_query" else ""

        sh["label"] = _clean_text(sh.get("label") or "", lang)
        sh["headline"] = _clean_text(sh.get("headline") or "", lang)
        sh["entity_name"] = _clean_text(sh.get("entity_name") or "", "en")
        sh["shot_mood"] = str(sh.get("shot_mood") or ("work" if act_i >= 4 else "history")).strip().lower()
        sh["weight"] = max(0.7, min(1.3, float(sh.get("weight", 1.0))))
        sh["sfx"] = "none"  # Clean natural documentary audio without spammy whoosh/pop noise!

        if sh.get("use_source_image"):
            if wiki_used or act_i >= 4:
                sh["use_source_image"] = False
            else:
                wiki_used = True

        mq = str(sh.get("media_query") or "").strip()
        if st != "clean_outro":
            if not mq and not sh.get("entity_name") and not sh.get("use_source_image"):
                if act_i >= 4:
                    mq = WORK_BROLL_POOL[i % len(WORK_BROLL_POOL)][0]
                else:
                    mq = q_topic
            if mq.lower() in used_queries:
                mq = f"{mq} view" if act_i < 4 else WORK_BROLL_POOL[(i + 1) % len(WORK_BROLL_POOL)][0]
            used_queries.add(mq.lower())
            sh["media_query"] = mq
            if not sh.get("media_kind"):
                sh["media_kind"] = "photo" if (st == "photo_focus" or sh.get("entity_name")) else "video"

        cleaned.append(sh)

    # Group strictly by beat and ensure clean 2.8-3.8s pacing
    by_act: dict[int, list[dict]] = {}
    for s in cleaned:
        by_act.setdefault(int(s["act"]), []).append(s)

    final_shots: list[dict] = []
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = [w for w in beat_disp.split() if w]
        b_dur = float(beat_durations[a_i]) if (beat_durations and a_i < len(beat_durations)) else (4.5 if a_i == 0 else 10.0)
        target_cuts = max(2, min(4, int(math.ceil(b_dur / 3.4))))

        if a_i < max_act:
            while len(grp) < target_cuts:
                k = len(grp)
                st_idx = min(max(0, len(ws) - 2), int(k * len(ws) / max(1, target_cuts)))
                if a_i == 4:
                    q_w, m_w = WORK_BROLL_POOL[(k + 1) % len(WORK_BROLL_POOL)]
                    grp.append({
                        "act": a_i, "type": "cinema_clip", "media_kind": "video",
                        "media_query": q_w, "shot_mood": m_w, "label": "",
                        "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                        "weight": 1.0, "sfx": "none",
                    })
                else:
                    grp.append({
                        "act": a_i,
                        "type": "photo_focus" if (k == 0 and a_i == 0) else "cinema_clip",
                        "media_kind": "photo" if (k == 0 and a_i == 0) else "video",
                        "use_source_image": (a_i == 0 and k == 0 and not wiki_used),
                        "media_query": q_topic, "shot_mood": "history", "label": "",
                        "spoken_anchor": " ".join(ws[st_idx : st_idx + 2]) if ws else "",
                        "weight": 1.0, "sfx": "none",
                    })
                    if a_i == 0 and k == 0:
                        wiki_used = True
        else:
            # Beat 5: 1 clean real smartphone/work video clip + 1 minimal clean_outro right at @GigniloBot!
            non_outro = [s for s in grp if s["type"] != "clean_outro"]
            if not non_outro:
                non_outro = [{
                    "act": max_act, "type": "cinema_clip", "media_kind": "video",
                    "media_query": "person typing smartphone message cozy room",
                    "shot_mood": "work", "label": "", "weight": 1.15, "sfx": "none",
                }]
            outro = next((s for s in grp if s["type"] == "clean_outro"), None) or {
                "act": max_act, "type": "clean_outro", "weight": 0.85, "sfx": "none",
                "spoken_anchor": "@GigniloBot",
                "outro_handle": "@GigniloBot • Link in Bio",
                "outro_sub": "Telegram Bot & Channels • 24/7 Free",
                "outro_pill": "Apply කරන්න සල්ලි ගෙවන්න එපා" if lang == "si" else "Never pay to apply",
            }
            grp = non_outro[:2] + [outro]
        final_shots.extend(grp)

    # Shuffle Beat 4 work queries so consecutive videos NEVER reuse the same laptop person!
    work_shuf = list(WORK_BROLL_POOL)
    random.shuffle(work_shuf)
    w_i = 0
    for idx_f, s in enumerate(final_shots):
        s["id"] = f"s{idx_f+1:02d}"
        a_num = int(s.get("act", 0))
        # Attach exact beat spoken sentence so Vision Gate verifies exact visual-to-voice match!
        if 0 <= a_num < len(acts) and not s.get("spoken_line"):
            s["spoken_line"] = str(acts[a_num].get("display") or "")[:180]
        if a_num == 4 and s.get("type") != "clean_outro":
            s["media_query"] = work_shuf[w_i % len(work_shuf)][0]
            w_i += 1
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
    bd = beat_durations or [4.5, 10.5, 11.5, 10.0, 9.0, 7.5]

    def _beat_line(i: int) -> str:
        dur = bd[i] if i < len(bd) else 9.0
        n_c = max(2, min(4, int(math.ceil(dur / 3.4))))
        return f"BEAT {i} ({acts[i].get('mood','story')} | {dur:.1f}s -> {n_c} CLEAN CUTS): {acts[i].get('display','')}"

    acts_story = "\n".join(_beat_line(i) for i in range(min(4, len(acts))))
    acts_outro = "\n".join(_beat_line(i) for i in range(4, len(acts)))

    # Pass 1: STRICTLY Story Beats 0, 1, 2, 3 ONLY (Zero GIGNILO bleed!)
    prompt_a = (
        f"PLAN CLEAN HUMAN-EDITED REAL FOOTAGE & PHOTOS FOR STORY BEATS 0, 1, 2, 3 ONLY!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}` | HAS_WIKI_PHOTO: {has_wiki} | STORY: {story_topic}\n\n"
        f"{acts_story}\n\n"
        "RULES:\n"
        "- Use ONLY `cinema_clip` (real HD video/photo) and `photo_focus` (uncropped real portrait/archival photo).\n"
        "- Whenever ANY real person, cricketer, historical figure, monument, animal, or landmark is mentioned, set `type: \"photo_focus\"`, `media_kind: \"photo\"`, and exact English `entity_name`!\n"
        "- For action/atmosphere shots, set `type: \"cinema_clip\"`, `media_kind: \"video\"`, and a concrete simple English `media_query` (2-4 words).\n"
        "- Keep `label` EMPTY on most shots — use a short 2-3 word label ONLY when introducing a key person/place/year!\n"
        "- STRICT: `act` MUST be 0, 1, 2, or 3 ONLY! Return compact valid JSON with `shots`."
    )
    p1 = _call_director_chunk(router, stage, prompt_a)
    shots_a = [s for s in (p1.get("shots") or p1.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(3, int(s.get("act", 0))))

    # Pass 2: STRICTLY GIGNILO Bridge & CTA Beats 4, 5 ONLY!
    prompt_b = (
        f"PLAN CLEAN REAL-WORLD WORKSPACE VIDEOS + MINIMAL OUTRO FOR BEATS 4 AND 5 ONLY!\n"
        f"LANGUAGE: `{lang}` | COUNTRY: `{region.upper()}`\n\n"
        f"{acts_outro}\n\n"
        "RULES:\n"
        "- Beat 4 (`act: 4`): Plan 2-3 clean `cinema_clip` (`media_kind: \"video\"`) shots showing real modern creative remote work (e.g. `young person working laptop modern desk`, `video editing monitor studio`, `graphic designer laptop coffee shop`). Keep `label: \"\"`!\n"
        "- Beat 5 (`act: 5`): Plan 1 clean `cinema_clip` (`media_kind: \"video\"`, `media_query: \"person typing smartphone cozy room\"`) followed by 1 `clean_outro` anchored to `@GigniloBot` (`outro_handle: \"@GigniloBot • Link in Bio\"`, `outro_sub: \"Telegram Bot & Channels • 24/7 Free\"`).\n"
        "- STRICT: `act` MUST be 4 or 5 ONLY! Return compact valid JSON with `shots`."
    )
    p2 = _call_director_chunk(router, stage, prompt_b)
    shots_b = [s for s in (p2.get("shots") or p2.get("scenes") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 4))
        s["act"] = 5 if raw_a >= 5 or str(s.get("type") or "") in ("clean_outro", "brand_outro") else 4

    shots = normalize_studio_shots(shots_a + shots_b, acts, lang=lang, beat_durations=bd, story_topic=story_topic)
    log.info("🎬 V28 Clean Cinema Director planned %d natural cuts (100%% real video/photo + minimal outro)!", len(shots))
    return shots, {"format_id": "cinema_vox", "anim_style": "clean_cinema", "custom_palette": None, "design_system": None}
