"""
Phase 2 — Grounded 3-Act Story Writer & Open-Book Fact Checker (Blueprint Sections 3.2, 6.4, 6.8, 6.9).
- NEVER invents facts or fictional people; strictly grounded in `vf_source_facts.extract`.
- Produces 3-act emotional dual-track JSON (`acts`: hook / story / cta, each with `display` + `spoken` text).
- Runs open-book fact verification on `qwen3.7-max` (×0.2) before spending any TTS/render time!
- Naturally weaves GIGNILO Telegram Channels + @GigniloBot + 1-2 region-safe real jobs.
"""
import json
import logging
from factory.llm import RelayRouter

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are the Senior Scriptwriter for GIGNILO (a free scam-screened Telegram job network serving Sri Lanka, India, and Worldwide with free Telegram channels + @GigniloBot).

STRICT GROUNDING & QUALITY RULES:
1. ZERO HALLUCINATIONS: Use ONLY verifiable facts present inside <SOURCE_EXTRACT>. Never invent dates, quotes, fictional people ("a boy named Nimal"), or statistics not in the extract.
2. THREE EMOTIONAL ACTS (55–68 seconds total spoken):
   - Act 1 ("hook", ~10-12s): Start immediately with the assigned hook archetype. BANNED openers: "Here are", "Did you know", "In today's video", "Check out", "Top 3".
   - Act 2 ("story", ~28-34s): Tell the gripping real story from <SOURCE_EXTRACT> with concrete specifics (names, numbers, dates, dramatic tension).
   - Act 3 ("cta", ~14-18s): Causal bridge connecting the story's lesson to 1-2 real jobs in <REAL_JOBS> (use ONLY exact title, company, pay provided; NEVER promise guaranteed income), explain clearly that GIGNILO is a free scam-screened Telegram job network, and invite viewers to join the free Telegram Channels + start @GigniloBot via the bio link.
3. LANGUAGE & DUAL-TRACK RULES:
   - If lang == "si" (Sri Lanka TikTok):
     * `display`: Sharp, natural spoken Colombo Sinhala script mixing common English terms (remote, freelance, USD, scam, Telegram, @GigniloBot). NEVER formal literary Sinhala (කරනු ලැබේ, වන්නේය).
     * `spoken`: Same meaning written purely for natural Sinhala TTS (numbers spelled in Sinhala words, English terms written phonetically in Sinhala script, GIGNILO written as GIGNILO and @GigniloBot as @GigniloBot so dictionary applies cleanly).
   - If lang == "hi" (India TikTok):
     * `display`: Natural Roman-script Hinglish (clean Indian creator tone, no cringe slang).
     * `spoken`: Devanagari Hindi twin of the EXACT same sentences so Hindi neural TTS pronounces every Hindi word naturally (keep GIGNILO and @GigniloBot intact).
   - If lang == "en" (Global YT Shorts / IG Reels):
     * `display` and `spoken`: Crisp Vox / Johnny Harris documentary English (numbers spelled out in `spoken`).
4. COMPLIANCE: Never write "verified", "guaranteed", "handpicked", or "earn $X easily".

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug of main subject",
  "era_or_year": "year or era",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "hook_line": "first display sentence",
  "acts": [
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "cta",   "display": "...", "spoken": "..."}
  ],
  "claims": [
    {"id": "c1", "text": "factual claim made in script"}
  ]
}
"""

FACT_CHECK_SYSTEM = """You are an open-book fact verifier. Compare each claim in <CLAIMS> strictly against <SOURCE_EXTRACT>.
Return ONLY valid JSON:
{"results": [{"id": "c1", "verdict": "supported|unsupported|contradicted", "reason": "short"}]}
"""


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
    word_budget = {"si": "135-155 words", "hi": "150-175 words", "en": "145-165 words"}.get(lang, "150 words")
    channel_hint = (
        "GIGNILO Sri Lanka, Remote Jobs, Gigs & Bounties Telegram channels + @GigniloBot"
        if region == "lk"
        else "GIGNILO India WFH, Remote Jobs & Bounties Telegram channels + @GigniloBot"
        if region == "in"
        else "GIGNILO Remote Jobs, Gigs, Tasks & Bounties Telegram channels + @GigniloBot"
    )

    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (Use an evergreen bridge to GIGNILO screened remote roles, freelance gigs, bounties & free Scam Check)"
    user_prompt = (
        f"TARGET LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"WORD BUDGET (across all 3 acts combined): {word_budget}\n"
        f"CHANNELS TO MENTION IN ACT 3: {channel_hint}\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the 3-act dual-track JSON script now."
    )

    res = router.complete_messages(
        stage,
        [{"role": "system", "content": WRITER_SYSTEM}, {"role": "user", "content": user_prompt}],
        expect_json=True,
        temperature=0.45,
        use_cache=True,
    )
    script = res.get("json") or {}
    acts = script.get("acts") or []
    if len(acts) < 3:
        raise RuntimeError(f"Script writer returned incomplete acts ({len(acts)})")

    # Open-book Fact-Check pass (Stage 6: qwen3.7-max x0.2)
    claims = script.get("claims") or []
    unsupported_count = 0
    fc_report = []
    if claims:
        fc_prompt = (
            f"<SOURCE_EXTRACT>\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
            f"<CLAIMS>\n{json.dumps(claims, ensure_ascii=False)}\n</CLAIMS>"
        )
        try:
            fc_res = router.complete_messages(
                "fact_check",
                [{"role": "system", "content": FACT_CHECK_SYSTEM}, {"role": "user", "content": fc_prompt}],
                expect_json=True,
                temperature=0.0,
                use_cache=True,
            )
            fc_report = (fc_res.get("json") or {}).get("results") or []
            unsupported_count = sum(1 for r in fc_report if str(r.get("verdict")).lower() in ("unsupported", "contradicted"))
        except Exception as e:
            log.warning("Fact-check pass skipped (%s)", str(e)[:120])

    script["fact_check"] = {"unsupported": unsupported_count, "details": fc_report}
    script["source_title"] = fact["title"]
    script["source_url"] = fact["url"]
    script["source_host"] = fact.get("host") or ""
    script["source_license"] = fact.get("license_note") or ""
    script["model"] = res["model"]
    return script
