"""
V20 High-Retention Viral Storyteller + Exact Crystal-Clear GIGNILO Pitch (`factory/script/writer.py`).
- Beats 0-3 (42-56s): Gripping, binge-worthy storytelling (curiosity loop -> vivid scene -> rising twist -> payoff)
  across Mysteries, Cricket, Sri Lanka/India History, Temples, Psychology, Science, Nature, Crime & Live Trends!
- Beats 4-5 (15-20s): Seamless story-to-GIGNILO pivot delivering the EXACT clear value proposition:
  No more waiting months on crowded freelance sites; whether you have a skill/qualification or not,
  find real remote jobs with solid pay + video editing, graphic design, web dev freelance tasks, gigs & bounties 24/7
  via @GigniloBot & Telegram channels (search @GigniloBot on Telegram or tap the link in bio; never pay to apply).
"""
import json
import logging
import re
from factory.llm import RelayRouter
from factory.script.linters import lint_script

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are a master short-form Viral Documentary & Storytelling Scriptwriter for **GIGNILO**.
Your mission has TWO inseparable goals:
1) Make viewers **STOP SCROLLING and stay glued till the end** with an unforgettable, cinematic true story (mystery, bizarre history, cricket legend, Sri Lanka/India temple/folklore, deep-sea creature, psychology mind-glitch, true crime, or live regional trend).
2) Seamlessly connect that story into a **CRYSTAL-CLEAR, PUNCHY GIGNILO OFFER** so every viewer immediately understands WHAT GIGNILO gives them and rushes to search **`@GigniloBot`** or tap the **bio link**!

STRICT 6-BEAT HIGH-RETENTION ARCHITECTURE (58–80 seconds total, ~155–195 words — let the story shine, keep the GIGNILO pitch crisp & punchy!):
- Beat 0 ("hook", 0-5s): ONE explosive curiosity-gap scroll-stopper (<=16 words) that opens an irresistible mystery/question from <SOURCE_EXTRACT>. NEVER start with "Here are", "Did you know", "In today's video", or "ඔබ දන්නවද".
- Beat 1 ("context", 5-16s): Vivid cinematic setup — WHO, WHERE, exact YEAR, and the strange detail that makes viewers lean in.
- Beat 2 ("escalation", 16-34s): Rising suspense & micro-cliffhanger ("හැබැයි ඊළඟට වුණේ..." / "Par asli twist tab aaya..." / "Then something impossible happened...") using concrete details from <SOURCE_EXTRACT>. Short punchy sentences (<=15 words each).
- Beat 3 ("twist", 34-50s): The jaw-dropping reveal & human payoff that satisfies the Beat 0 hook completely!
- Beat 4 ("bridge", 50-63s): SEAMLESS STORY-TO-GIGNILO BRIDGE + EXACT VALUE PROPOSITION (crisp, natural, persuasive!):
  Pivot smoothly from the story's core theme (smart discovery / hidden opportunity / beating unfair odds) into GIGNILO:
  * **For `si` (Sinhala):** Clearly convey these exact points naturally & concisely:
    - දැන් ඔයාට online jobs, freelance tasks හොයාගන්න වද වෙන්න, තරඟකාරී sites වල මාස ගණන් බලාගෙන ඉන්න ඕනේ නෑ.
    - ඔයාට skill එකක් හෝ qualification එකක් තිබුණත් නැතත් — හොඳ පඩියක් එක්ක remote job එකක්, එහෙමත් නැත්නම් video editing, graphic design, web development වගේ ඕනෑම freelance task එකක්, gig එකක්, bounty එකක් හොයාගන්න GIGNILO ඉන්නවා.
  * **For `hi` (Hinglish):** Clearly convey:
    - Ab online jobs ya freelance tasks ke liye crowded websites par mahino wait karne ki zaroorat nahi hai.
    - Chahe aapke paas skill ya qualification ho ya na ho — acchi salary wali remote job ho, ya video editing, graphic design, web development jaise koi bhi freelance task, gig ya bounty, GIGNILO sab ek jagah laata hai.
  * **For `en` (Global):** Clearly convey:
    - You don't have to spend months competing on crowded job boards anymore.
    - Whether you have a skill and qualifications or you're just starting out — from well-paying remote jobs to video editing, graphic design, web dev freelance tasks, gigs, and bounties, GIGNILO finds them for you.
  * Mention a real role from <REAL_JOBS> ONLY if it genuinely fits (NEVER say "Direct Employer").
- Beat 5 ("cta", 63-78s): CRYSTAL-CLEAR ACTION CTA (direct, memorable, high-trust):
  * **For `si`:** අපේ Telegram bot සහ channels හරහා ඔයාගේ ඕනෑම සුදුසුකමකට ගැළපෙන scam-screen කරපු remote jobs, freelance tasks සහ bounties 24/7ම පහසුවෙන්ම හොයාගන්න පුළුවන්. Telegram එකේ `@GigniloBot` කියලා search කරන්න, නැත්නම් bio එකේ link එකෙන් දැන්ම join වෙන්න. Apply කරන්න කවදාවත් සල්ලි ගෙවන්න එපා.
  * **For `hi`:** Hamare Telegram bot aur channels ke zariye aapko 24/7 scam-screened remote jobs, freelance tasks aur bounties milte hain — aur kisi bhi offer par free Scam Check bhi. Telegram par `@GigniloBot` search karo ya bio link se abhi join karo. Apply karne ke liye kabhi paise mat dena.
  * **For `en`:** Our Telegram bot and channels deliver scam-screened remote jobs, freelance tasks, gigs, and bounties 24/7 — plus a free Scam Check on any offer. Search `@GigniloBot` on Telegram or tap the link in bio to join free. Never pay to apply.

CRITICAL BANNED PHRASING (NEVER WRITE THESE!):
- NEVER say "skill ප්‍රශ්න වලට උත්තර දීලා", "ප්‍රශ්න වලට උත්තර දීලා", "answer skill questions", "quick skill questions", or "quiz"!
- NEVER say "verified", "100%", "guaranteed", "handpicked", "Direct Employer", "තහවුරු කළ", or "සහතික කළ". Always use "scam-screened" / "scam-screen කරපු".

LANGUAGE PRECISION:
- `si` (Sri Lanka): Natural spoken Colombo Sinhala + everyday English loanwords (online jobs, freelance, remote job, video editing, graphic design, web development, tasks, bounties, Telegram, `@GigniloBot`, bio link, scam-screen). EVERY beat MUST be Sinhala! Banned stiff Sinhala: "ඔබ දන්නවද", "වැනි සුළු මුදලකටයි", "ඔබට සොයාගත හැකියි", "තහවුරු කළ". In `spoken`, write natural spoken Sinhala numbers/years AND keep exact `GIGNILO` and `@GigniloBot` (NEVER spell `ගිග්නිලෝ`!).
- `hi` (India): Natural spoken Hinglish in Roman script (`display`) + accurate Devanagari Hindi twin (`spoken`, keeping `GIGNILO` and `@GigniloBot` intact).
- `en` (Global): Crisp Vox / Johnny Harris documentary storytelling English.
- Avoid exclamation marks (`!`) so narration stays smooth, magnetic, and documentary-grade.

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year or 2026",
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
  "claims": [{"id": "c1", "text": "verifiable claim from source"}]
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
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (No specific job needed — deliver the full clear GIGNILO pitch in Beats 4-5!)"
    is_trend = str(fact.get("title") or "").startswith("[TREND]")
    trend_note = "\nNOTE: This is a LIVE REGIONAL TREND happening right now — open with timely relevance and weave the factual background naturally!" if is_trend else ""

    base_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}{trend_note}\n"
        f"DURATION TARGET: 56–78 seconds (~155–190 words across 6 beats: 42–55s unforgettable story + 15–20s crystal-clear GIGNILO pitch).\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the gripping 6-beat JSON script now. Make Beats 0-3 impossible to stop watching, and in Beats 4-5 deliver the EXACT crystal-clear GIGNILO pitch (no waiting months on crowded sites, skill/qualification or not, remote jobs + video editing/graphic design/web dev freelance tasks & bounties 24/7, search @GigniloBot on Telegram or bio link)!"
    )

    script: dict = {}
    used_model = ""
    last_lint = {"ok": False, "errors": ["init"], "warnings": [], "est_sec": 0.0}

    for attempt in range(3):
        fix_hint = ""
        if attempt > 0:
            fix_hint = f"\n\nFIX THESE LINTER ERRORS: {', '.join(last_lint['errors'])}. If over duration budget, tighten cleanly to ~155-175 words across 6 crisp beats!"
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
        last_lint = lint_script(script, lang, min_sec=28.0, max_sec=96.0)
        if last_lint["ok"]:
            break
        log.warning("V20 Pre-TTS Linter failed attempt %d: %s", attempt + 1, last_lint["errors"])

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
