"""
V8 Organic Marketing Storyteller Writer (8 Micro-Beats).
Applies high-retention documentary + organic marketing psychology (ZERO forced mid-video ads!):
  - Beats 0-4 (0:00-0:38): 100% pure, gripping, crystal-clear real story from <SOURCE_EXTRACT>.
    Zero brand interruption! Earn 100% viewer attention & trust first.
  - Beat 5 (0:38-0:46): Earned "Insight -> Relatable Pain" Pivot. Connect the real-world principle
    of the story naturally to modern remote work, skills, or online scams (still NO pushy pitch!).
  - Beat 6 (0:46-0:56): Earned Solution + Proof. Reveal GIGNILO cleanly as the free tool built to
    solve that exact problem, citing 1 region-safe live job from <REAL_JOBS> as concrete proof.
  - Beat 7 (0:56-1:04): Calm, Frictionless CTA to Free Telegram Channels + @GigniloBot via bio link.
"""
import json
import logging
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
    }.get(lang, "155 words")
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
        "Write the calm, gripping 8-beat documentary script with an ORGANIC, non-forced marketing pivot at Beat 5->6."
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
    if len(acts) < 6:
        raise RuntimeError(f"Script writer returned too few beats ({len(acts)})")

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
    script["model"] = res["model"]
    return script
