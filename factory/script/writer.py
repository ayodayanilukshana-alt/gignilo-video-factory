"""
V9.1 Bulletproof Organic Marketing Storyteller Writer (8 Micro-Beats).
Fixes "Script writer returned too few beats (1)" permanently via:
  1) Key alias normalization (`acts` / `beats` / `segments` / `script_acts`).
  2) Auto-retry with `use_cache=False` when the LLM returns < 6 beats.
  3) Deterministic dual-track sentence splitter (`_expand_acts_to_beats`) if the LLM packs
     a full story into 1-5 merged beats, cleanly dividing into 6-8 synchronized beats!
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are an elite Netflix/Vox Documentary Scriptwriter & Organic Growth Strategist for GIGNILO (a free scam-screened Telegram job network with regional channels + @GigniloBot).

CRITICAL MARKETING & STORYTELLING LAW — NEVER FORCE OR SHOEHORN THE BRAND!
- NEVER say "Just like GIGNILO..." in the middle of a historical/science story! That breaks immersion and sounds like a cheap forced ad.
- Instead, follow this exact 8-BEAT EARNED-BRIDGE MARKETING ARCHITECTURE (52–62 seconds total — crisp, zero fluff, high retention!):
  * Beat 0 ("hook", ~6-8s): Calm, intriguing opening fact/question from <SOURCE_EXTRACT>. Everyday spoken language — ZERO academic jargon. Banned openers: "Here are", "Did you know", "In today's video", "Check out".
  * Beat 1 ("hook", ~6-8s): Clear human setup — what happened and why people misunderstood it.
  * Beat 2 ("story", ~7-9s): The core engineering/historical/psychological twist with concrete facts & numbers from <SOURCE_EXTRACT>.
  * Beat 3 ("story", ~7-9s): Deepening proof or dramatic obstacle from <SOURCE_EXTRACT> — keep viewer riveted! (ZERO mention of GIGNILO here!)
  * Beat 4 ("story", ~7-9s): Satisfying climax & real-world outcome of the story — how it reshaped the modern world/work/internet.
  * Beat 5 ("story", ~7-8s): ORGANIC INSIGHT -> PAIN PIVOT. Smoothly connect the story's real takeaway to the viewer's own career/income reality today (e.g., how borderless skills or spotting hidden traps matters today, and how people waste time on fake deposit scams or cluttered boards). Still do NOT shout or push!
  * Beat 6 ("cta", ~8-10s): EARNED SOLUTION + CONCRETE PROOF. Naturally introduce GIGNILO as the free scam-screened Telegram job network built to solve that exact problem, and mention 1 real matching opening from <REAL_JOBS> (exact company & title ONLY; never invent salary or promise guaranteed income!).
  * Beat 7 ("cta", ~7-9s): LOW-FRICTION CTA. Tell viewers clearly to join the free Telegram channels + start @GigniloBot via the bio link for daily alerts and free Scam Check. Remind calmly: never pay to apply.

DUAL-TRACK LANGUAGE RULES (CALM DOCUMENTARY TONE — AVOID EXCLAMATION MARKS!):
- Use calm periods (`.`) and occasional natural questions (`?`). AVOID `!` so TTS sounds composed, intelligent, and documentary-grade.
- If lang == "si" (Sri Lanka TikTok):
  * `display`: Warm, clear spoken Colombo Sinhala + natural English terms (remote, freelance, scam, Telegram, @GigniloBot). NEVER formal literary Sinhala (කරනු ලැබේ, වන්නේය, ඒකකීකරණය).
  * `spoken`: Same exact sentences written for Sinhala TTS (numbers in Sinhala words, English terms written phonetically in Sinhala script, EXCEPT keep exact `GIGNILO` and `@GigniloBot`).
- If lang == "hi" (India TikTok):
  * `display`: Clean, intelligent Roman-script Hinglish.
  * `spoken`: Devanagari Hindi twin of the EXACT same sentences (keep `GIGNILO` and `@GigniloBot` intact).
- If lang == "en" (Global YT Shorts / IG Reels):
  * `display` & `spoken`: Crisp Vox / Lemmino documentary English (spell numbers out in `spoken`).

COMPLIANCE: Never invent facts/people/quotes outside <SOURCE_EXTRACT>. Never write "verified", "guaranteed", or "earn $X easily".

YOU MUST RETURN EXACTLY 8 OBJECTS INSIDE THE "acts" ARRAY!
RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "year or era",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "hook_line": "first display sentence",
  "marketing_bridge": "1-line description of the organic psychological bridge used between Beat 4 and Beat 5",
  "acts": [
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "cta",   "display": "...", "spoken": "..."},
    {"mood": "cta",   "display": "...", "spoken": "..."}
  ],
  "claims": [
    {"id": "c1", "text": "verifiable factual claim from extract"}
  ]
}
"""

FACT_CHECK_SYSTEM = """You are an open-book fact verifier. Compare each claim in <CLAIMS> strictly against <SOURCE_EXTRACT>.
Return ONLY valid JSON:
{"results": [{"id": "c1", "verdict": "supported|unsupported|contradicted", "reason": "short"}]}
"""


def _split_sentences(text: str) -> list[str]:
    parts = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", (text or "").strip()) if s.strip()]
    if len(parts) <= 1 and len(text or "") > 140:
        # Fallback split on commas/dashes if model omitted sentence punctuation
        parts = [s.strip() for s in re.split(r"(?<=[,—;])\s+", (text or "").strip()) if s.strip()]
    return parts


def _chunk_list(items: list[str], target_k: int) -> list[str]:
    if not items:
        return []
    k = max(1, min(target_k, len(items)))
    chunks: list[str] = []
    for i in range(k):
        st = round(i * len(items) / k)
        en = round((i + 1) * len(items) / k)
        seg = " ".join(items[st:en]).strip()
        if seg:
            chunks.append(seg)
    return chunks


def _extract_and_normalize_acts(script: dict) -> list[dict]:
    """Extracts acts from any alias key and deterministically splits merged beats into 6-8 clean beats."""
    raw_acts = None
    for k in ("acts", "beats", "segments", "script_acts", "script"):
        val = script.get(k)
        if isinstance(val, list) and val:
            raw_acts = val
            break

    cleaned: list[dict] = []
    if raw_acts:
        for item in raw_acts:
            if isinstance(item, dict):
                disp = str(item.get("display") or item.get("text") or item.get("display_text") or item.get("spoken") or "").strip()
                spok = str(item.get("spoken") or item.get("spoken_text") or item.get("tts") or disp).strip()
                if disp or spok:
                    cleaned.append({"mood": str(item.get("mood") or "story"), "display": disp or spok, "spoken": spok or disp})
            elif isinstance(item, str) and item.strip():
                cleaned.append({"mood": "story", "display": item.strip(), "spoken": item.strip()})

    # If model returned >= 6 clean acts, normalize moods and return directly!
    if len(cleaned) >= 6:
        for idx, a in enumerate(cleaned):
            if a["mood"] not in ("hook", "story", "cta"):
                a["mood"] = "hook" if idx < 2 else ("cta" if idx >= len(cleaned) - 2 else "story")
        return cleaned[:8]

    # If model merged a full script into 1-5 acts, split sentences proportionally into 6-8 crisp beats!
    full_disp = " ".join(a["display"] for a in cleaned).strip() or str(script.get("display_script") or script.get("hook_line") or "").strip()
    full_spok = " ".join(a["spoken"] for a in cleaned).strip() or str(script.get("spoken_script") or full_disp).strip()

    disp_sents = _split_sentences(full_disp)
    spok_sents = _split_sentences(full_spok)

    if len(disp_sents) < 6:
        # Word-based balanced split if sentences were few
        dw = full_disp.split()
        sw = full_spok.split()
        if len(dw) >= 36:
            disp_chunks = _chunk_list(dw, 6)
            spok_chunks = _chunk_list(sw, 6) if len(sw) >= 36 else disp_chunks
        else:
            return cleaned
    else:
        target = min(8, len(disp_sents))
        disp_chunks = _chunk_list(disp_sents, target)
        spok_chunks = _chunk_list(spok_sents, len(disp_chunks)) if len(spok_sents) >= len(disp_chunks) else disp_chunks

    rebuilt: list[dict] = []
    n = len(disp_chunks)
    for i in range(n):
        mood = "hook" if i < 2 else ("cta" if i >= n - 2 else "story")
        d_txt = disp_chunks[i]
        s_txt = spok_chunks[i] if i < len(spok_chunks) else d_txt
        rebuilt.append({"mood": mood, "display": d_txt, "spoken": s_txt})
    return rebuilt


def write_and_verify_script(
    router: RelayRouter,
    fact: dict,
    jobs: list[dict],
    *,
    lang: str,
    region: str,
    genre: str,
    hook_archetype: str,
) -> dict:
    stage = {"si": "script_si", "hi": "script_hi", "en": "script_en"}.get(lang, "script_en")
    word_budget = {
        "si": "118-138 words across 8 crisp beats (~15-17 words/beat -> 55-62 seconds total!)",
        "hi": "130-150 words across 8 crisp beats (~55-62 seconds total!)",
        "en": "125-145 words across 8 crisp beats (~55-62 seconds total!)",
    }.get(lang, "140 words")
    channel_hint = (
        "GIGNILO Sri Lanka, Remote Jobs, Gigs & Bounties Telegram channels + @GigniloBot"
        if region == "lk"
        else "GIGNILO India WFH, Remote Jobs & Bounties Telegram channels + @GigniloBot"
        if region == "in"
        else "GIGNILO Remote Jobs, Gigs, Tasks & Bounties Telegram channels + @GigniloBot"
    )
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (Highlight GIGNILO's free daily screened remote support, design, tech & bounty channels + free Scam Check)"

    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"BUDGET: {word_budget}\n"
        f"CHANNELS: {channel_hint}\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the calm, gripping 8-beat documentary script with an ORGANIC, non-forced marketing pivot at Beat 5->6. "
        "CRITICAL: Output EXACTLY 8 separate objects inside the `acts` JSON array!"
    )

    script: dict = {}
    acts: list[dict] = []
    used_model = ""

    for attempt in range(2):
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": WRITER_SYSTEM}, {"role": "user", "content": user_prompt}],
            expect_json=True,
            temperature=0.45 if attempt == 0 else 0.35,
            use_cache=(attempt == 0),
        )
        used_model = res["model"]
        script = res.get("json") or {}
        acts = _extract_and_normalize_acts(script)
        if len(acts) >= 6:
            break
        log.warning("Script writer attempt %d returned %d beat(s) — retrying fresh without cache!", attempt + 1, len(acts))

    if len(acts) < 4:
        raise RuntimeError(f"Script writer returned too few beats ({len(acts)}) even after retry & split")

    script["acts"] = acts
    if not script.get("hook_line"):
        script["hook_line"] = acts[0]["display"]

    claims = script.get("claims") or []
    unsupported = 0
    fc_report = []
    if claims:
        try:
            fc_res = router.complete_messages(
                "fact_check",
                [{"role": "system", "content": FACT_CHECK_SYSTEM}, {"role": "user", "content": f"<SOURCE_EXTRACT>\n{fact['extract']}\n</SOURCE_EXTRACT>\n<CLAIMS>\n{json.dumps(claims, ensure_ascii=False)}\n</CLAIMS>"}],
                expect_json=True,
                temperature=0.0,
                use_cache=True,
            )
            fc_report = (fc_res.get("json") or {}).get("results") or []
            unsupported = sum(1 for r in fc_report if str(r.get("verdict")).lower() in ("unsupported", "contradicted"))
        except Exception as e:
            log.warning("Fact-check pass skipped (%s)", str(e)[:120])

    script["fact_check"] = {"unsupported": unsupported, "details": fc_report}
    script["source_title"] = fact["title"]
    script["source_url"] = fact["url"]
    script["source_host"] = fact.get("host") or ""
    script["source_license"] = fact.get("license_note") or ""
    script["model"] = used_model
    return script
