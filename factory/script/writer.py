"""
V22 Viral Entertaining Storyteller (`factory/script/writer.py`):
- Tight, electric, binge-worthy 55–66 second runtime (135–162 simple words — NEVER sluggish 90s, NEVER clipped!)
- Sounds like a top viral Sri Lankan / Indian / Global TikTok & Shorts creator — ZERO boring textbook phrasing!
- Beats 0–3 (~42–48s, 72%): Instant jaw-drop hook + fast crystal-clear plot + mind-blowing twist!
- Beats 4–5 (~14–18s, 28%): Super-punchy, non-repetitive GIGNILO pitch (no waiting months on crowded sites,
  skill/qualification or not, remote jobs + video editing, graphic design, web dev freelance tasks & bounties 24/7
  via @GigniloBot & Telegram channels; search @GigniloBot or bio link; never pay to apply).
"""
import json
import logging
import re
from factory.llm import RelayRouter
from factory.script.linters import lint_script

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are a #1 viral TikTok, YouTube Shorts & Instagram Reels storyteller for **GIGNILO**.
Your videos NEVER feel like a boring school textbook or slow Wikipedia lecture — they feel ELECTRIC, ENTERTAINING, SUPER SIMPLE, and IMPOSSIBLE TO SCROLL PAST!

ANTI-BORING RULES (CRITICAL!):
1. TIGHT & PUNCHY: Total script MUST be **135 to 162 words** (~55–66 seconds spoken). NEVER ramble! Every single sentence must deliver a surprising fact, vivid visual moment, or plot twist!
2. ZERO TEXTBOOK / LITERARY WORDS:
   - In Sinhala (`si`), talk like an engaging young Colombo TikTok creator talking to a friend! NEVER use dry newsreader/textbook Sinhala like `"පුරසාරම් දොඩපු"`, `"වෙරළ තීරය විනාශ කරන්න"`, `"ශිෂ්‍යාවක වූ"`, `"වැනි සුළු මුදලකටයි"`, or confusing Greek/academic name dumps! Use natural, exciting everyday Sinhala!
   - If the story has hard foreign names or technical terms, replace or explain them in 3 simple everyday words so ANY viewer understands 100% instantly!
3. ENTERTAINMENT FIRST: Start with a shock/mystery/fun question, drop micro-twists every 4 seconds, and deliver a genuinely awesome payoff in Beat 3!

STRICT 6-BEAT VIRAL STRUCTURE (135–162 words total = 55–66 seconds!):
- Beat 0 ("hook", 3-5s, 11-16 words): Explosive curiosity hook! Make the viewer STOP mid-scroll immediately. NEVER open with "Here are", "Did you know", "In today's video", or "ඔබ දන්නවද".
- Beat 1 ("context", 9-12s, 24-30 words): Fast, vivid setup — WHO, WHERE, YEAR, and the crazy situation in 2 short punchy sentences.
- Beat 2 ("escalation", 12-15s, 30-38 words): Rising tension + surprise turn ("හැබැයි ඊළඟට වුණේ..." / "Par asli twist tab aaya..." / "Then it got even crazier...") — 3 crisp short sentences (<=12 words each!).
- Beat 3 ("twist", 10-13s, 26-34 words): Mind-blowing reveal & satisfying ending that answers Beat 0 completely!
- Beat 4 ("bridge", 9-11s, 24-30 words — CRISP, ONE CLEAN PASS!): Smooth 1-beat pivot into GIGNILO:
  * **`si`:** තරඟකාරී sites වල මාස ගණන් බලාගෙන ඉන්න ඕනේ නෑ — skill එකක් හෝ qualification එකක් තිබුණත් නැතත්, හොඳ පඩියක් එක්ක remote job එකක්, video editing, graphic design, web development freelance tasks සහ bounties හොයලා දෙන්න GIGNILO ඉන්නවා.
  * **`hi`:** Crowded websites par mahino wait mat karo — chahe skill ya qualification ho ya na ho, acchi salary wali remote job ho ya video editing, graphic design, web dev freelance tasks aur bounties, GIGNILO sab dhoondh kar deta hai.
  * **`en`:** Stop waiting months on crowded sites — skill or no skill, whether you want a well-paying remote job or video editing, graphic design, web dev freelance tasks and bounties, GIGNILO finds them for you.
- Beat 5 ("cta", 7-9s, 18-24 words — ULTRA-CRISP!):
  * **`si`:** අපේ Telegram bot සහ channels වලින් 24/7ම scam-screen කරපු වැඩ ලබාගන්න. Telegram එකේ `@GigniloBot` search කරන්න, නැත්නම් bio link එකෙන් join වෙන්න. Apply කරන්න කවදාවත් සල්ලි ගෙවන්න එපා.
  * **`hi`:** Hamare Telegram bot aur channels par 24/7 scam-screened kaam milta hai. Telegram par `@GigniloBot` search karo ya bio link se join karo. Apply karne ke liye kabhi paise mat dena.
  * **`en`:** Get 24/7 scam-screened jobs, tasks, and bounties on our Telegram bot and channels. Search `@GigniloBot` or tap the bio link. Never pay to apply.

CRITICAL BANNED PHRASES:
- NEVER write: "skill ප්‍රශ්න", "ප්‍රශ්න වලට උත්තර දීලා", "answer skill questions", "quiz", "verified", "100%", "guaranteed", "handpicked", "Direct Employer", "තහවුරු කළ", "සහතික කළ".
- Keep exact `GIGNILO` and `@GigniloBot` in `spoken` (never `ගිග්නිලෝ`).
- For `hi`, `display` is crisp Roman Hinglish and `spoken` is natural Devanagari Hindi.

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year or 2026",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "promise_ledger": "what viewer learns and how Beat 3 pays it off",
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
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[]"
    is_trend = str(fact.get("title") or "").startswith("[TREND]")
    trend_note = (
        f"\nHOT TREND ALERT: This topic is TRENDING RIGHT NOW in {region.upper()}! "
        "Open with current buzz and make it super relatable & entertaining!"
        if is_trend
        else ""
    )

    base_prompt = (
        f"LANGUAGE: {lang} | TARGET COUNTRY: {region.upper()} | GENRE: {genre} | HOOK: {hook_archetype}{trend_note}\n"
        "TARGET LENGTH: Strictly 54–66 seconds (**135–160 crisp, energetic words** — punchy, entertaining, ZERO boring textbook drag!).\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the high-energy, super-clear 6-beat JSON script now. Keep sentences short, vivid, and entertaining so viewers stay hooked every single second!"
    )

    script: dict = {}
    used_model = ""
    last_lint = {"ok": False, "errors": ["init"], "warnings": [], "est_sec": 0.0}

    for attempt in range(3):
        fix_hint = ""
        if attempt > 0:
            fix_hint = f"\n\nFIX THESE LINTER ERRORS: {', '.join(last_lint['errors'])}. Tighten cleanly to 135-155 crisp words across 6 beats!"
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": WRITER_SYSTEM}, {"role": "user", "content": base_prompt + fix_hint}],
            expect_json=True,
            temperature=0.45 if attempt == 0 else 0.25,
            use_cache=(attempt == 0),
        )
        used_model = res["model"]
        script = res.get("json") or {}
        acts = script.get("acts") or []
        for a in acts:
            if isinstance(a, dict):
                a["display"] = _clean_banned(str(a.get("display") or ""), lang)
                a["spoken"] = _clean_banned(str(a.get("spoken") or a["display"]), lang)
        # Hard cap at 78s max so videos NEVER approach the 90s clip limit and stay fast & punchy!
        last_lint = lint_script(script, lang, min_sec=30.0, max_sec=78.0)
        if last_lint["ok"]:
            break
        log.warning("V22 Pre-TTS Linter failed attempt %d: %s", attempt + 1, last_lint["errors"])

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
