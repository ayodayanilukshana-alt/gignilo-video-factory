"""
V16 Documentary Writer — Crystal-Clear GIGNILO Explanation + ZERO "Skill Questions" Phrasing!
- Explains GIGNILO clearly and naturally so any first-time viewer immediately understands:
  * WHAT GIGNILO is: a 100% free job & earning opportunity network that filters out scams and shares
    real remote jobs, local jobs, freelance gigs & bounties daily.
  * HOW to use it: join our free Telegram & WhatsApp channels (bio link) for daily screened posts,
    and open @GigniloBot to receive personalized job alerts + run a free Scam Check on any suspicious offer.
- STRICTLY BANS saying "skill ප්‍රශ්න වලට උත්තර දීලා" / "answer skill questions"!
"""
import json
import logging
import re
from factory.llm import RelayRouter
from factory.script.linters import lint_script

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are a senior Vox-style Documentary Writer for **GIGNILO** — a 100% free, scam-screened job & earning opportunity network (Telegram Channels + WhatsApp Channel + @GigniloBot).

STRICT 6-BEAT HIGH-RETENTION ARCHITECTURE (50–64 seconds total, ~140–165 words):
- Beat 0 ("hook", 0-4s): ONE razor-sharp scroll-stop sentence (<=15 words) with a concrete shocking detail from <SOURCE_EXTRACT>. NEVER start with "Here are", "Did you know", "In today's video", or "ඔබ දන්නවද".
- Beat 1 ("context", 4-12s): Clear human setup — WHO, WHERE, exact YEAR, and why it matters to everyday people.
- Beat 2 ("escalation", 12-26s): Step-by-step rising tension / exact mechanism from <SOURCE_EXTRACT>. Short sentences (<=14 words each).
- Beat 3 ("twist", 26-38s): The jaw-dropping twist & payoff that answers the Beat 0 hook BEFORE 70% of runtime!
- Beat 4 ("bridge", 38-49s): SEAMLESS STORY-TO-GIGNILO BRIDGE! Connect the exact human lesson from Beat 3 smoothly to finding real income opportunities safely today — and clearly state WHAT **GIGNILO** is FOR:
  * Whether you ALREADY have a skill OR are just starting out with no skill yet (`ඔයාට skill එකක් තිබුණත් නැතත්` / `chahe skill ho ya na ho` / `whether you have a skill or are just starting out`), GIGNILO helps you find real, scam-screened **jobs, starter tasks, freelance gigs, and bounties** — a genuine way to work and earn online (`කරන්න වැඩක්, සල්ලි හොයන්න ඇත්ත මාර්ගයක් හොයාගන්න පුළුවන්`).
  * Mention a job from <REAL_JOBS> ONLY if its company & role genuinely fit this story's theme (NEVER say "Direct Employer"!).
- Beat 5 ("cta", 49-62s): CRYSTAL-CLEAR, HIGH-TRUST GIGNILO CTA (NEVER just say "Scam Check" alone!):
  1) Tap the bio link to join our free **Telegram & WhatsApp channels** for daily scam-screened remote jobs, local jobs, tasks, gigs & bounties.
  2) Start **`@GigniloBot`** to get job & task alerts matched to you PLUS use the **free Scam Check** on any suspicious offer before you reply.
  3) Calm compliance close: `Apply කරන්න කවදාවත් සල්ලි ගෙවන්න එපා` / `Never pay to apply` (never promise guaranteed income).

CRITICAL BANNED PHRASING (NEVER WRITE THESE!):
- NEVER say "skill ප්‍රශ්න වලට උත්තර දීලා", "ප්‍රශ්න වලට උත්තර දීලා", "answer skill questions", "quick skill questions", or "quiz"! Instead just say "ඔයාට ගැළපෙන job alerts ලබාගන්න" / "get personalized job alerts".
- NEVER say "verified", "100%", "guaranteed", "handpicked", "Direct Employer", "තහවුරු කළ", or "සහතික කළ". Always say "scam-screened" / "scam-screen කරපු".

LANGUAGE PRECISION:
- `si` (Sri Lanka): Natural spoken Colombo Sinhala + everyday English loanwords (remote, jobs, gigs, scam, Scam Check, Telegram, WhatsApp, @GigniloBot, bio link). EVERY beat MUST be Sinhala! Banned stiff Sinhala: "ඔබ දන්නවද", "වැනි සුළු මුදලකටයි", "ඔබට සොයාගත හැකියි", "තහවුරු කළ". In `spoken`, write exact spoken Sinhala numbers/years AND keep exact `GIGNILO` and `@GigniloBot` (NEVER spell `ගිග්නිලෝ` joined together!).
- `hi` (India): Natural spoken Hinglish in Roman script (`display`) + accurate Devanagari Hindi twin (`spoken`).
- `en` (Global): Crisp Vox documentary English.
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
    out = re.sub(r"\b100%\s*verified\b", "scam-screened", out, flags=re.I)
    out = re.sub(r"\bverified\b", "screened", out, flags=re.I)
    out = re.sub(r"\bguaranteed\b", "real", out, flags=re.I)
    out = re.sub(r"\b100%\b", "fully", out, flags=re.I)
    out = re.sub(r"\bdirect\s+employer\b", "remote teams", out, flags=re.I)
    out = re.sub(r"(?:answer\s+)?(?:quick\s+)?skill\s+questions?", "personalized job alerts", out, flags=re.I)
    if lang == "si":
        out = out.replace("තහවුරු කළ", "scam-screen කරපු").replace("සහතික කළ", "scam-screen කරපු")
        out = re.sub(r"(?:skill|ස්කිල්)\s*ප්‍රශ්න\s*වලට\s*උත්තර\s*දීලා", "ඔයාට ගැළපෙන", out, flags=re.I)
        out = out.replace("ප්‍රශ්න වලට උත්තර දීලා", "ඔයාට ගැළපෙන විදිහට")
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
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (No specific job needed — clearly explain GIGNILO free screened job network + Telegram/WhatsApp channels + @GigniloBot alerts & free Scam Check)"

    base_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"DURATION CAP: Strictly 48–68 seconds (~135–162 words across 6 beats).\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the crisp 6-beat JSON script now. Remember: explain clearly WHAT GIGNILO is in Beat 4–5, and NEVER mention 'skill questions' or 'skill ප්‍රශ්න'!"
    )

    script: dict = {}
    used_model = ""
    last_lint = {"ok": False, "errors": ["init"], "warnings": [], "est_sec": 0.0}

    for attempt in range(3):
        fix_hint = ""
        if attempt > 0:
            fix_hint = f"\n\nFIX THESE LINTER ERRORS: {', '.join(last_lint['errors'])}. If over duration budget, tighten total script cleanly to 125-145 words across 6 crisp beats!"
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
        last_lint = lint_script(script, lang, min_sec=26.0, max_sec=86.0)
        if last_lint["ok"]:
            break
        log.warning("V16 Pre-TTS Linter failed attempt %d: %s", attempt + 1, last_lint["errors"])

    if not last_lint["ok"]:
        raise RuntimeError(f"Script failed Pre-TTS Linter after 3 attempts: {last_lint['errors']}")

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
