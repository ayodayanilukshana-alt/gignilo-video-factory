"""
Phase A4/A5 Clean Editorial Director — Zero AI Slop!
Maps the 6 script beats strictly to 12–15 human-editorial shots across Layouts L1–L4:
  - Cuts happen ONLY on meaning boundaries (1-2s in hook, 3-5s in body, holds on proof cards).
  - Hard cuts ~80% of the time; clean slide transition ~20%.
  - NO inline SVG diagrams, NO radar rings, NO cut booster, NO focus ovals!
  - Enforces Phase A5 semantic validator & Phase A4 layout collision validator automatically!
"""
import json
import logging
from pathlib import Path
from factory.director.validator import validate_and_enforce_layouts
from factory.llm import RelayRouter
from factory.qc.semantic import sanitize_scene_semantics

log = logging.getLogger("vf.director")

DIRECTOR_SYSTEM = """You are a Senior Documentary Editor designing a clean, human-made 9:16 vertical short (12 to 14 deliberate shots across 6 beats — NO chaotic AI slop!).

STRICT VISUAL GRAMMAR — CHOOSE ONLY FROM THESE 4 LAYOUTS:
- "L1": Full-bleed high-res archival photo or screened video clip (`media_query`, `media_kind`: "video"|"photo", optional `use_source_image: true` ONCE). ZERO headline (captions carry the line). Optional short `badge` (<=18 chars).
- "L2": Editorial rounded media panel + concise 1–2 line `headline` underneath (<=6 words in target language!). Needs `media_query` + `media_kind`.
- "L3": Clean matte typographic scene (1 huge punchy headline <=5 words + optional short `subtext`). Great for dramatic hooks & pivots!
- "L4": Structured proof/UI card (`card` object) + optional 1-line `headline`. Allowed `card.kind`:
  * `document_highlight`: {"kind":"document_highlight","doc_header":"FEB 2016","doc_excerpt":"short real quote/fact","doc_highlight":"key 2-3 words"} (may also include `use_source_image: true` ONCE!)
  * `myth_reality`: {"kind":"myth_reality","myth":"actual misconception sentence (>=4 words)","reality":"actual truth sentence (>=4 words)"} -> NEVER put country names or stolen money amounts in myth_reality!
  * `number_reveal`: {"kind":"number_reveal","hero_number":"$20M","hero_label":"concise meaning"}
  * `checklist`: {"kind":"checklist","items":["short check 1","short check 2","short check 3"]}
  * `phone_ui`: {"kind":"phone_ui","app_name":"@GigniloBot","msg_title":"...","msg_body":"...","action_pill":"Scam Check • Free"} (Beat 4 or 5 ONLY!)
  * `end_card`: {"kind":"end_card","bot_handle":"@GigniloBot","channels_line":"Telegram + WhatsApp","cta_benefit":"Free Scam Check • Link in Bio"} (MUST be final shot in Beat 5!)

PACING & TRANSITION RULES:
- Beat 0 (Hook): 2 rapid shots (1.5–2.2s each).
- Beats 1–3 (Body): 2 shots per beat (3–5s each, cutting on meaning boundaries!).
- Beat 4 (Bridge): 2 shots (`L4` checklist or `phone_ui`).
- Beat 5 (CTA): 2 shots (`phone_ui` + final `end_card`).
- Transitions: use `"hard-cut"` ~80% of the time, `"slide-left"` or `"slide-up"` ~20% (never twice in a row).
- Target Language Lock: If `lang == "si"`, ALL headlines, subtext, card texts MUST be in natural spoken Colombo Sinhala! Keep `media_query` in simple concrete English (e.g., `"bank vault hallway"`, `"newspaper print press"`, `"person checking phone"`). NEVER use "ACCESS GRANTED", "hacker hood", or "Matrix code".
- NEVER put checkmarks/crosses (✓/✗) in headlines or badges!

RETURN ONLY VALID JSON:
{"scenes": [ {"id":"s01","act":0,"layout":"L3","mode":"dark","transition":"hard-cut","sfx":"boom","weight":1.0,"badge":"...","headline":"..."} ]}
"""


def build_ae_storyboard(
    router: RelayRouter,
    script: dict,
    dna: dict,
    jobs: list[dict],
    *,
    lang: str,
    region: str,
    cache_dir: Path | None = None,
) -> list[dict]:
    acts = script.get("acts") or []
    acts_txt = "\n".join(f"BEAT {i} ({a.get('mood','story')}): {a.get('display','')}" for i, a in enumerate(acts))
    has_wiki = "wikipedia.org/wiki/" in str(script.get("source_url") or "")

    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | STYLE: {dna.get('name')} | HAS_WIKI_PHOTO: {has_wiki}\n"
        f"SOURCE: {script.get('source_title', '')}\n\n"
        f"{acts_txt}\n\n"
        f"REAL JOBS (use ONLY if theme-matched!): {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"Design 12–14 clean, human-editorial shots across ALL {len(acts)} beats using ONLY L1–L4. "
        "Include real photos/videos (L1/L2), 1 archival document_highlight (L4), clean type (L3), and end on phone_ui + end_card (Beat 5)."
    )

    stage = "script_si" if lang == "si" else "storyboard"
    res = router.complete_messages(
        stage,
        [{"role": "system", "content": DIRECTOR_SYSTEM}, {"role": "user", "content": user_prompt}],
        expect_json=True,
        temperature=0.35,
        use_cache=True,
    )
    raw = (res.get("json") or {}).get("scenes") or []
    if len(raw) < 6:
        raise RuntimeError(f"Director returned too few shots ({len(raw)})")

    max_act = max(0, len(acts) - 1)
    wiki_used = False
    cleaned: list[dict] = []
    for i, item in enumerate(raw[:16]):
        sc = dict(item) if isinstance(item, dict) else {}
        sc["act"] = max(0, min(max_act, int(sc.get("act", min(i // 2, max_act)))))
        sc["weight"] = max(0.7, min(2.0, float(sc.get("weight", 1.0))))
        if sc.get("use_source_image"):
            if wiki_used:
                sc["use_source_image"] = False
            else:
                wiki_used = True
        cleaned.append(sc)

    # Guarantee final shot is clean GIGNILO End Card (Telegram + WhatsApp + @GigniloBot)
    if not cleaned or (cleaned[-1].get("card") or {}).get("kind") != "end_card":
        cleaned.append({
            "id": "s_end",
            "act": max_act,
            "layout": "L4",
            "mode": "dark",
            "transition": "slide-up",
            "sfx": "pop",
            "weight": 1.1,
            "card": {
                "kind": "end_card",
                "bot_handle": "@GigniloBot",
                "channels_line": "Telegram + WhatsApp Channels",
                "cta_benefit": "නොමිලේ Scam Check • Bio Link එකෙන්" if lang == "si" else "Free Scam Check • Link in Bio",
            },
        })

    # Phase A5 Semantic Safety Sanitizer -> Phase A4 Layout & Collision Validator
    cleaned = sanitize_scene_semantics(cleaned)
    cleaned, v_notes = validate_and_enforce_layouts(cleaned, lang, cache_dir=cache_dir)
    if v_notes:
        log.info("Phase A4 Validator adjustments: %s", v_notes[:8])
    return cleaned
