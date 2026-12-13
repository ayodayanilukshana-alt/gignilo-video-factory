"""
Phase A Writer — 6 Focused Editorial Beats (48–64s default) with Pre-TTS Automated Linters!
Reflects Boss's REAL GIGNILO Funnel:
  - Sends users to BOTH Telegram Channels + WhatsApp Channel AND `@GigniloBot`
    (where users answer quick skill questions to set up alerts OR tap the free Scam Check button!).
  - Runs Phase A2 `lint_script()` automatically BEFORE returning (retrying cleanly on any violation!).
"""
import json
import logging
import re
from factory.llm import RelayRouter
from factory.script.linters import lint_script

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are a senior Vox-style Documentary Writer for GIGNILO (a free scam-screened job network across Telegram Channels, a WhatsApp Channel, and @GigniloBot).

STRICT 6-BEAT STRUCTURE (Target 48–62 seconds total, max 72 seconds! ~135–160 words total):
- Beat 0 ("hook", 0-4s): ONE punchy scroll-stopping sentence (<=15 words) with a concrete shocking detail from <SOURCE_EXTRACT>. NEVER start with "Here are", "Did you know", "In today's video", or "ඔබ දන්නවද".
- Beat 1 ("context", 4-12s): Clear human setup — WHO, WHERE, YEAR, and why it matters to everyday people.
- Beat 2 ("escalation", 12-26s): Step-by-step rising tension / exact mechanism from <SOURCE_EXTRACT>. Short sentences (<=14 words each).
- Beat 3 ("twist", 26-38s): The surprising twist & payoff that answers the Beat 0 hook BEFORE 70% of runtime!
- Beat 4 ("bridge", 38-50s): Natural lesson -> GIGNILO bridge! Turn the story's exact lesson into a practical check for job seekers. Only mention a job from <REAL_JOBS> if its company & role genuinely fit the story's theme (NEVER say "Direct Employer"!).
- Beat 5 ("cta", 50-60s): Clear, low-friction CTA matching our REAL GIGNILO funnel: invite viewers to tap the bio link to join our free Telegram Channels & WhatsApp Channel, AND open @GigniloBot (answer quick skill questions for matched alerts, or tap the free Scam Check button on any suspicious job offer). Calm reminder: never pay to apply.

LANGUAGE & COMPLIANCE RULES:
- `si` (Sri Lanka): Natural spoken Colombo Sinhala + everyday English loanwords (job, apply, remote, scam, link, Telegram, WhatsApp, @GigniloBot). EVERY beat MUST be Sinhala (never English sentences!). BANNED stiff Sinhala: "ඔබ දන්නවද", "වැනි සුළු මුදලකටයි", "ඔබට සොයාගත හැකියි", "තහවුරු කළ". Write exact spoken Sinhala numbers/years in `spoken`, exact digits in `display`.
- `hi` (India): Natural spoken Hinglish in Roman script (`display`) + accurate Devanagari Hindi twin (`spoken`). NEVER leave English sentences in `display` or `spoken`!
- `en` (Global): Crisp Vox documentary English.
- STRICTLY BANNED WORDS (all languages): "verified", "100%", "guaranteed", "handpicked", "තහවුරු කළ", "සහතික කළ". Always say "scam-screened" / "scam-screen කරපු".
- Avoid exclamation marks (`!`) so voice stays calm and documentary-grade.

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "promise_ledger": "what viewer learns from hook and in which beat it pays off",
  "hook_line": "exact Beat 0 display sentence",
  "acts": [
    {"mood": "hook",       "display": "...", "spoken": "..."},
    {"mood": "context",    "display": "...", "spoken": "..."},
    {"mood": "escalation", "display": "...", "spoken": "..."},
    {"mood": "twist",      "display": "...", "spoken": "..."},
    {"mood": "bridge",     "display": "...", "spoken": "..."},
    {"mood": "cta",        "display": "...", "spoken": "..."}
  ],
  "claims": [{"id": "c1", "text": "verifiable claim"}]
}
"""

FACT_CHECK_SYSTEM = """You are an open-book fact verifier. Compare <CLAIMS> strictly against <SOURCE_EXTRACT>.
Return ONLY JSON: {"results": [{"id": "c1", "verdict": "supported|unsupported|contradicted", "reason": "short"}]}"""


def _clean_banned(text: str, lang: str) -> str:
    out = (text or "").strip()
    out = re.sub(r"(?<!\d)100%\s*verified\b", "scam-screened", out, flags=re.I)
    out = re.sub(r"\bverified\b", "screened", out, flags=re.I)
    out = re.sub(r"\bguaranteed\b", "real", out, flags=re.I)
    out = re.sub(r"\bhandpicked\b", "screened", out, flags=re.I)
    out = re.sub(r"(?<!\d)100%", "fully", out)
    out = re.sub(r"\bdirect\s+employer\b", "remote teams", out, flags=re.I)
    out = re.sub(r"\beasy\s+(?:income|money)\b", "remote work", out, flags=re.I)
    if lang == "si":
        out = out.replace("තහවුරු කළ", "scam-screen කරපු").replace("සහතික කළ", "scam-screen කරපු")
    return out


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
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (No job needed — focus on GIGNILO Telegram/WhatsApp Channels + @GigniloBot Scam Check)"

    base_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"DURATION CAP: Strictly 45–68 seconds (~130–160 words across 6 beats).\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the clean 6-beat JSON script now."
    )

    script: dict = {}
    used_model = ""
    last_lint = {"ok": False, "errors": ["init"], "warnings": [], "est_sec": 0.0}

    for attempt in range(3):
        fix_hint = ""
        if attempt > 0:
            fix_hint = f"\n\nFIX THESE LINTER ERRORS FROM YOUR LAST DRAFT: {', '.join(last_lint['errors'])}. Shorten if over budget, fix language purity, and remove any banned terms."
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": WRITER_SYSTEM}, {"role": "user", "content": base_prompt + fix_hint}],
            expect_json=True,
            temperature=0.40 if attempt == 0 else 0.25,
            use_cache=(attempt == 0),
        )
        used_model = res["model"]
        script = res.get("json") or {}
        acts = script.get("acts") or []
        for a in acts:
            if isinstance(a, dict):
                a["display"] = _clean_banned(str(a.get("display") or ""), lang)
                a["spoken"] = _clean_banned(str(a.get("spoken") or a["display"]), lang)
        last_lint = lint_script(script, lang, min_sec=28.0, max_sec=76.0)
        if last_lint["ok"]:
            break
        log.warning("Phase A2 Pre-TTS Linter failed attempt %d: %s", attempt + 1, last_lint["errors"])

    if not last_lint["ok"]:
        raise RuntimeError(f"Script failed Phase A2 Pre-TTS Linter after 3 attempts: {last_lint['errors']}")

    # Open-book fact-check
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
            log.warning("Fact-check skipped (%s)", str(e)[:120])

    script["linter"] = last_lint
    script["fact_check"] = {"unsupported": unsupported, "details": fc_report}
    script["source_title"] = fact["title"]
    script["source_url"] = fact["url"]
    script["source_host"] = fact.get("host") or ""
    script["source_license"] = fact.get("license_note") or ""
    script["model"] = used_model
    return script
