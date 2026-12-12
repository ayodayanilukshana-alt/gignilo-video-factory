"""
V6 Storyteller Writer — 6 Micro-Beats, Crystal-Clear Human Narrative + Mid-Video GIGNILO Weave!
Fixes:
  - No dry Wikipedia textbook summaries! Every viewer instantly understands the story, why it matters, and the plot twist.
  - Naturally weaves a quick 1-line GIGNILO tease in the MIDDLE (Beat 3) so the brand doesn't pop out of nowhere at the last second,
    then gives the complete clear explanation (Free Telegram Channels + @GigniloBot + real job) in the finale (Beat 5)!
  - Outputs 6 short beats (each ~7-10s) so TTS + caption + scene sync stays within <0.2s!
"""
import json
import logging
from factory.llm import RelayRouter

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are an elite viral short-form Documentary Storyteller for GIGNILO (a free scam-screened Telegram job network with regional channels + @GigniloBot).

YOUR #1 GOAL: The viewer must IMMEDIATELY understand the story from second 1, feel hooked by a clear cause-and-effect twist, and never feel confused by textbook jargon!

STRICT 6-BEAT NARRATIVE ARCHITECTURE (50–62 seconds total spoken):
- Beat 0 ("hook", ~7-9s): Shocking real question or mystery from <SOURCE_EXTRACT>. Plain everyday language — ZERO academic jargon (NEVER say "unitization", "standardized dimensions", "paradigm"). BANNED openers: "Here are", "Did you know", "In today's video", "Check out".
- Beat 1 ("hook", ~7-9s): Clear, vivid setup explaining WHAT actually happened and WHY people assumed the wrong thing — so ANY 16-year-old viewer gets the full picture immediately.
- Beat 2 ("story", ~9-11s): The jaw-dropping twist or real engineering/historical breakthrough with 1-2 concrete numbers/dates from <SOURCE_EXTRACT>.
- Beat 3 ("story", ~8-10s): MID-VIDEO NATURAL GIGNILO TEASE! Connect the story's clever system/breakthrough naturally to how people today find real remote work safely (e.g., "Just like that breakthrough cut out middlemen, GIGNILO cuts out fake job scams — I'll show you how in 10 seconds..."). Keep it smooth, conversational, 1–2 sentences max!
- Beat 4 ("story", ~8-10s): Satisfying story payoff & real-world impact today — how that discovery/event changed global work, money, or internet for people in Asia/worldwide.
- Beat 5 ("cta", ~11-14s): FULL CLEAR GIGNILO BREAKDOWN! Clearly explain what GIGNILO is ("a free scam-screened Telegram job network"), briefly highlight 1 genuine opening from <REAL_JOBS> (ONLY if truly relevant — use exact title & company, never invent pay or promise guaranteed income!), and invite viewers to join the Free Telegram Channels + start @GigniloBot via the bio link for personal alerts & free Scam Check!

LANGUAGE RULES (DUAL-TRACK — 100% NATURAL SPOKEN STYLE):
- If lang == "si" (Sri Lanka TikTok):
  * `display`: Warm, super-clear spoken Colombo Sinhala + familiar English words (remote, jobs, scam, Telegram, @GigniloBot). NEVER stiff literary Sinhala (කරනු ලැබේ, වන්නේය, භාණ්ඩ හුවමාරු ඒකකීකරණය). Explain every concept like talking to a close friend!
  * `spoken`: Same exact sentences written for Sinhala TTS (numbers written in Sinhala words, English words written phonetically in Sinhala script, EXCEPT keep exact `GIGNILO` and `@GigniloBot` so our pronunciation dictionary locks them).
- If lang == "hi" (India TikTok):
  * `display`: Clear, punchy Roman-script Hinglish.
  * `spoken`: Devanagari Hindi twin of the EXACT same sentences (keep `GIGNILO` and `@GigniloBot` intact).
- If lang == "en" (Global YT Shorts / IG Reels):
  * `display` & `spoken`: Crisp Vox / Johnny Harris everyday storytelling English (spell numbers out in `spoken`).

COMPLIANCE: Never invent facts/people/quotes outside <SOURCE_EXTRACT>. Never write "verified", "guaranteed", or "earn $X easily".

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "year or era",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "hook_line": "first display sentence",
  "acts": [
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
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
    word_budget = {"si": "130-150 words across 6 beats (~22 words/beat)", "hi": "145-165 words across 6 beats", "en": "140-160 words across 6 beats"}.get(lang, "145 words")
    channel_hint = (
        "GIGNILO Sri Lanka, Remote Jobs, Gigs & Bounties Telegram channels + @GigniloBot"
        if region == "lk"
        else "GIGNILO India WFH, Remote Jobs & Bounties Telegram channels + @GigniloBot"
        if region == "in"
        else "GIGNILO Remote Jobs, Gigs, Tasks & Bounties Telegram channels + @GigniloBot"
    )
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (Highlight GIGNILO's daily screened remote support, design, tech & bounty channels + free Scam Check)"

    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"BUDGET: {word_budget}\n"
        f"CHANNELS: {channel_hint}\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the crystal-clear 6-beat JSON story now (including the natural mid-video GIGNILO tease in Beat 3 and full clear breakdown in Beat 5)."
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
    if len(acts) < 4:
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
