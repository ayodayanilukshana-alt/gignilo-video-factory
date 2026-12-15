"""
V32 Visual-First Google-Image Motion-Frame Director (`factory/director/studio_director.py`).
  - Plans 18–24 fast visual cuts (2.2–3.2s each!) synced to exact spoken sentences.
  - ZERO text-only filler slides! Every shot displays a REAL Google-scraped photograph or HD video
    inside a dynamic After-Effects motion frame (`motion_photo_zoom`, `motion_frame_3d`,
    `motion_split_vs`, `motion_polaroid_drop`, `motion_filmstrip`), finishing on `clean_brand_outro`.
  - Strict Beat Isolation: Beats 0-3 = 100% Story visuals; Beats 4-5 = Real creative workspace/freelance + Outro.
"""
import json
import logging
import math
import random
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.director.studio")

FRAME_TYPES = ["motion_photo_zoom", "motion_frame_3d", "motion_polaroid_drop", "motion_filmstrip", "motion_split_vs"]
MEDIA_SHOT_TYPES = set(FRAME_TYPES)
FORMAT_ARCHETYPES = ["cinema_vox", "editorial_zine", "swiss_poster", "tech_terminal", "archival_casefile", "vibrant_creator"]
TRANSITION_CYCLE = ["zoom-punch", "whip-left", "flash", "whip-up", "whip-right", "hard"]

WORK_QUERIES = [
    ("video editor timeline monitor dark studio", "video"),
    ("graphic designer working laptop tablet desk", "video"),
    ("web developer coding laptop night desk", "video"),
    ("young freelancer working laptop coffee shop", "video"),
    ("hands typing smartphone telegram message", "video"),
    ("creative workspace dual monitor setup", "photo"),
]

DIRECTOR_SYSTEM = """You are a Viral Documentary Video Editor planning fast-cut visual shots for a 9:16 vertical video (MrLokaya / Wishma Lokaya / Vox style).

CORE RULE — REAL GOOGLE IMAGES & VIDEOS ONLY (NO TEXT WALLS!):
- Subtitles are ALREADY at the bottom of the screen. DO NOT plan text-only slides!
- Every single shot in Beats 0–4 MUST have a crisp, concrete English `"media_query"` (3–6 specific words) that will return the EXACT real photograph on Google Images for what the narrator is saying RIGHT THEN!
  * Example: If voice mentions Kusal Mendis rejecting IPL for PSL -> `entity_name: "Kusal Mendis"`, `media_query: "Kusal Mendis Sri Lanka cricket batting"`, `type: "motion_frame_3d"`, `label: "Kusal Mendis"`.
  * Example: If voice mentions BCCI / IPL auction -> `media_query: "IPL cricket auction stage India"`, `type: "motion_photo_zoom"`, `label: "IPL Auction"`.
  * Example: If voice compares two things -> `type: "motion_split_vs"`, `media_query: "IPL cricket trophy"`, `media_query_2: "PSL cricket trophy"`, `badge: "VS"`.
- Rotate visual motion frames naturally: `"motion_photo_zoom"`, `"motion_frame_3d"`, `"motion_polaroid_drop"`, `"motion_filmstrip"`, `"motion_split_vs"`. NEVER repeat the same frame type back-to-back!
- Keep `"label"` SHORT (2-3 words max) or EMPTY `""` so the real photo shines!
- Put `"spoken_anchor"` (exact 2-3 consecutive words from that beat) on EVERY shot for exact sync.
- STRICT BEAT ISOLATION: Beats 0–3 MUST ONLY show story photos! Beat 4–5 shows modern remote work / freelance / smartphone visuals + final `"clean_brand_outro"`.

RETURN ONLY COMPACT VALID JSON:
{
  "custom_palette": {"lightBg":"#F5EFE6","darkBg":"#08101A","accent":"#FACC15","accent2":"#38BDF8","danger":"#F43F5E","preferDark":true},
  "shots": [
    {"act":0,"type":"motion_frame_3d","media_kind":"photo","entity_name":"Kusal Mendis","media_query":"Kusal Mendis Sri Lanka cricket","label":"Kusal Mendis","spoken_anchor":"exact words"}
  ]
}
"""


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


def _call_chunk(router: RelayRouter, stage: str, prompt: str) -> dict:
    payload: dict = {}
    try:
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt}],
            expect_json=True,
            temperature=0.40,
            use_cache=False,
        )
        payload = res["json"] if isinstance(res.get("json"), dict) else _parse_and_repair_json(str(res.get("text") or res.get("content") or ""))
    except Exception:
        pass
    if len(payload.get("shots") or []) < 3:
        try:
            res2 = router.complete_messages(
                stage,
                [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": prompt + "\nReturn compact valid JSON only."}],
                expect_json=False,
                temperature=0.25,
                use_cache=False,
            )
            payload = _parse_and_repair_json(str(res2.get("text") or res2.get("content") or ""))
        except Exception:
            pass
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
    beat_durations: list[float] | None = None,
    avoid_recent_blueprints: list[str] | None = None,
) -> tuple[list[dict], dict]:
    acts = script.get("acts") or []
    story_topic = str(script.get("source_title") or script.get("primary_entity") or "")
    q_topic = " ".join(re.findall(r"[A-Za-z0-9]+", re.sub(r"^\[TREND[^\]]*\]\s*", "", story_topic))[:5]) or "viral news"
    stage = "script_si" if lang == "si" else "storyboard"
    bd = beat_durations or [4.5, 10.0, 11.0, 10.0, 9.0, 7.5]

    def _bline(i: int) -> str:
        dur = bd[i] if i < len(bd) else 9.0
        n_c = max(2, min(4, int(math.ceil(dur / 3.0))))
        return f"BEAT {i} ({dur:.1f}s -> PLAN {n_c} REAL-PHOTO/VIDEO SHOTS): {acts[i].get('display','')}"

    acts_story = "\n".join(_bline(i) for i in range(min(4, len(acts))))
    acts_cta = "\n".join(_bline(i) for i in range(4, len(acts)))

    p1 = _call_chunk(
        router, stage,
        f"PLAN GOOGLE-IMAGE MOTION-FRAME SHOTS FOR STORY BEATS 0, 1, 2, 3 ONLY!\nSTORY: {story_topic} | COUNTRY: {region.upper()}\n\n{acts_story}\n\n"
        "Every shot MUST have a concrete English `media_query` for Google Images matching that exact sentence! Rotate `motion_photo_zoom`, `motion_frame_3d`, `motion_polaroid_drop`, `motion_filmstrip`, `motion_split_vs`. STRICT: `act` 0..3 only! Return compact JSON."
    )
    shots_a = [s for s in (p1.get("shots") or []) if isinstance(s, dict)]
    for s in shots_a:
        s["act"] = max(0, min(3, int(s.get("act", 0))))

    p2 = _call_chunk(
        router, stage,
        f"PLAN REAL WORKSPACE / FREELANCE / SMARTPHONE MOTION SHOTS + FINAL OUTRO FOR BEATS 4 AND 5 ONLY!\n\n{acts_cta}\n\n"
        "Beat 4 (`act: 4`): 3 fast real-video/photo shots (`video editor monitor studio`, `graphic designer tablet laptop`, `web developer coding desk`) inside `motion_photo_zoom` / `motion_frame_3d`.\n"
        "Beat 5 (`act: 5`): 1 `motion_frame_3d` (`person typing smartphone Telegram`) + 1 final `clean_brand_outro` (`spoken_anchor: \"@GigniloBot\"`, `outro_handle: \"@GigniloBot • Link in Bio\"`, `outro_sub: \"Telegram Bot & Channels • 24/7 Free\"`). Return compact JSON."
    )
    shots_b = [s for s in (p2.get("shots") or []) if isinstance(s, dict)]
    for s in shots_b:
        raw_a = int(s.get("act", 4))
        s["act"] = 5 if raw_a >= 5 or str(s.get("type") or "") in ("clean_brand_outro", "brand_outro") else 4

    # Normalize & top-up every beat to 2.4-3.2s fast visual cuts
    by_act: dict[int, list[dict]] = {}
    prev_t = ""
    work_shuf = list(WORK_QUERIES)
    random.shuffle(work_shuf)
    w_i = 0

    for i, item in enumerate(shots_a + shots_b):
        sh = dict(item)
        a_i = max(0, min(len(acts) - 1, int(sh.get("act", 0))))
        st = str(sh.get("type") or FRAME_TYPES[i % len(FRAME_TYPES)])
        if st in ("clean_brand_outro", "brand_outro") and a_i == len(acts) - 1:
            st = "clean_brand_outro"
        elif st not in FRAME_TYPES:
            st = FRAME_TYPES[i % len(FRAME_TYPES)]
        if st == prev_t and st != "clean_brand_outro":
            st = FRAME_TYPES[(i + 1) % len(FRAME_TYPES)]
        prev_t = st
        sh["type"] = st
        sh["act"] = a_i
        sh["transition"] = TRANSITION_CYCLE[i % len(TRANSITION_CYCLE)]
        sh["weight"] = max(0.75, min(1.25, float(sh.get("weight", 1.0))))
        sh["spoken_line"] = str(acts[a_i].get("display") or "")[:190]
        if st != "clean_brand_outro":
            if a_i >= 4:
                wq, wk = work_shuf[w_i % len(work_shuf)]
                w_i += 1
                sh["media_query"] = str(sh.get("media_query") or wq)
                sh["media_kind"] = wk
            else:
                if not sh.get("media_query"):
                    sh["media_query"] = f"{q_topic} photo {i+1}"
                if not sh.get("media_kind"):
                    sh["media_kind"] = "photo"
        by_act.setdefault(a_i, []).append(sh)

    final_shots: list[dict] = []
    max_act = max(0, len(acts) - 1)
    for a_i in range(len(acts)):
        grp = by_act.get(a_i, [])
        beat_disp = str(acts[a_i].get("display") or "")
        ws = beat_disp.split()
        b_dur = float(bd[a_i]) if a_i < len(bd) else 9.0
        target = max(2, min(4, int(math.ceil(b_dur / 3.1))))
        if a_i < max_act:
            while len(grp) < target:
                k = len(grp)
                st_i = min(max(0, len(ws) - 2), int(k * len(ws) / max(1, target)))
                ft = FRAME_TYPES[(a_i * 2 + k) % len(FRAME_TYPES)]
                if a_i >= 4:
                    wq, wk = work_shuf[w_i % len(work_shuf)]
                    w_i += 1
                else:
                    wq, wk = f"{q_topic} scene {a_i}_{k}", "photo"
                grp.append({
                    "act": a_i, "type": ft, "media_query": wq, "media_kind": wk,
                    "transition": TRANSITION_CYCLE[(a_i + k) % len(TRANSITION_CYCLE)],
                    "spoken_anchor": " ".join(ws[st_i : st_i + 2]) if ws else "",
                    "spoken_line": beat_disp[:190], "weight": 1.0,
                })
        else:
            non_o = [s for s in grp if s["type"] != "clean_brand_outro"]
            if not non_o:
                non_o = [{"act": max_act, "type": "motion_frame_3d", "media_query": "smartphone telegram app hands", "media_kind": "video", "transition": "zoom-punch", "spoken_line": beat_disp[:190], "weight": 1.1}]
            outro = next((s for s in grp if s["type"] == "clean_brand_outro"), None) or {
                "act": max_act, "type": "clean_brand_outro", "transition": "flash", "weight": 0.85,
                "spoken_anchor": "@GigniloBot", "spoken_line": beat_disp[:190],
                "outro_handle": "@GigniloBot • Link in Bio",
                "outro_sub": "Telegram Bot & Channels • 24/7 Free",
                "outro_pill": "NEVER PAY TO APPLY",
            }
            grp = non_o[:2] + [outro]
        final_shots.extend(grp)

    for idx_f, s in enumerate(final_shots):
        s["id"] = f"s{idx_f+1:02d}"
    log.info("🎬 V32 Google-Image Motion-Frame Director planned %d visual-first cuts!", len(final_shots))
    return final_shots, {
        "blueprint_id": f"v32_visual_{random.randint(1,8)}",
        "format_id": format_id,
        "show_chrome": False,
        "anim_style": "snappy_whip",
        "custom_palette": p1.get("custom_palette") if isinstance(p1.get("custom_palette"), dict) else None,
    }
