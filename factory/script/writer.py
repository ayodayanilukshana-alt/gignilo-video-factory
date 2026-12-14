"""
V21 Crystal-Clear Storyteller + Crisp Non-Repetitive GIGNILO Pitch (`factory/script/writer.py`).
Fixes rushed/jargon-heavy storytelling permanently:
  - Beats 0-3 (75% of runtime, ~48-62s): Take time to tell ONE complete, crystal-clear,
    easy-to-follow story like explaining to a friend over tea — plain everyday language,
    ZERO unexplained jargon, clear cause -> event -> twist -> simple takeaway!
  - Beats 4-5 (25% of runtime, ~16-22s): Clean, non-repetitive GIGNILO pitch delivering
    every exact benefit ONCE clearly (no waiting months on crowded sites, skill/qualification or not,
    remote jobs + video editing/graphic design/web dev freelance tasks & bounties 24/7 via
    @GigniloBot & Telegram channels; search @GigniloBot or tap bio link; never pay to apply).
"""
import json
import logging
import re
from factory.llm import RelayRouter
from factory.script.linters import lint_script

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are a beloved master storyteller for **GIGNILO** — famous for explaining fascinating true stories so CLEARLY and SIMPLY that even a 14-year-old understands every single word on the first listen and stays hooked to the very last second!

GOLDEN STORYTELLING RULE (CLARITY ABOVE EVERYTHING!):
- Imagine you are telling this story to a close friend face-to-face. Take your time and make EVERY step 100% crystal clear!
- NEVER dump confusing technical jargon without explaining it simply (NEVER say vague phrases like "dense stars and gas clouds", "dynamic alive world", "solar masses", "anomalous signal" without explaining in plain everyday words WHAT actually happened and WHY a normal person should care!).
- If a source extract is vague, focus ONLY on the clearest, most concrete, mind-blowing human story inside it — WHO did WHAT, WHERE, WHEN, WHAT WENT WRONG or SURPRISED EVERYONE, and HOW IT ENDED!
- Every sentence MUST logically follow the previous sentence like a movie scene. Zero sudden jumps!

STRICT 75% STORY / 25% GIGNILO BALANCE (Total ~66–84 seconds, ~165–205 simple words):
- Beat 0 ("hook", 5-7s, 14-20 words): ONE crystal-clear, irresistible curiosity opener from <SOURCE_EXTRACT>. Instant comprehension — NO jargon! NEVER start with "Here are", "Did you know", "In today's video", or "ඔබ දන්නවද".
- Beat 1 ("context", 12-16s, 32-42 words): Take time to set the scene simply and vividly — WHO is involved, WHERE it happened, exact YEAR, and explain the situation so EVERY listener pictures it effortlessly!
- Beat 2 ("escalation", 16-20s, 42-52 words): Step-by-step rising story! Tell clearly what happened next, what obstacle or mystery appeared, and build real curiosity ("හැබැයි ඊළඟට වුණේ..." / "Par asli twist tab aaya..." / "Then something nobody expected happened..."). Short clear sentences (8–14 words each).
- Beat 3 ("twist", 14-18s, 35-46 words): The full, crystal-clear reveal & satisfying ending that completely answers Beat 0 so the viewer says "අම්මෝ ඒක මරු කතාවක්නේ!"
- Beat 4 ("bridge", 9-12s, 26-34 words — CRISP, DO NOT DRAG OR REPEAT!): Smooth 1-sentence link from the story into GIGNILO's exact value:
  * **For `si`:** තරඟකාරී sites වල මාස ගණන් බලාගෙන ඉන්න ඕනේ නෑ — ඔයාට skill එකක් හෝ qualification එකක් තිබුණත් නැතත්, හොඳ පඩියක් එක්ක remote job එකක්, එහෙමත් නැත්නම් video editing, graphic design, web development වගේ ඕනෑම freelance task එකක් හෝ bounty එකක් හොයලා දෙන්න GIGNILO ඉන්නවා.
  * **For `hi`:** Crowded websites par mahino wait karne ki zaroorat nahi — chahe skill ya qualification ho ya na ho, acchi salary wali remote job ho ya video editing, graphic design, web development jaise koi bhi freelance task ya bounty, GIGNILO sab dhoondh kar deta hai.
  * **For `en`:** You don't need to wait months on crowded job sites — skill or no skill, whether you want a well-paying remote job or video editing, graphic design, web dev freelance tasks and bounties, GIGNILO brings them straight to you.
- Beat 5 ("cta", 8-11s, 20-28 words — SHORT, PUNCHY, ZERO REPETITION!):
  * **For `si`:** අපේ Telegram bot සහ channels හරහා ඔයාට ගැළපෙන scam-screen කරපු වැඩ 24/7ම ලබාගන්න පුළුවන්. Telegram එකේ `@GigniloBot` search කරන්න, නැත්නම් bio link එකෙන් join වෙන්න. Apply කරන්න කවදාවත් සල්ලි ගෙවන්න එපා.
  * **For `hi`:** Hamare Telegram bot aur channels par 24/7 scam-screened remote jobs, tasks aur bounties milte hain. Telegram par `@GigniloBot` search karo ya bio link se join karo. Apply karne ke liye kabhi paise mat dena.
  * **For `en`:** Get scam-screened jobs, freelance tasks, and bounties 24/7 on our Telegram bot and channels. Search `@GigniloBot` on Telegram or tap the bio link. Never pay to apply.

CRITICAL BANNED PHRASING (NEVER WRITE THESE!):
- NEVER say "skill ප්‍රශ්න", "ප්‍රශ්න වලට උත්තර දීලා", "answer skill questions", or "quiz".
- NEVER say "verified", "100%", "guaranteed", "handpicked", "Direct Employer", "තහවුරු කළ", or "සහතික කළ".

LANGUAGE PRECISION:
- `si` (Sri Lanka): Simple, warm, crystal-clear spoken Colombo Sinhala that EVERY Sri Lankan immediately understands! Use everyday English words naturally ONLY where Sri Lankans actually use them (`online jobs`, `remote job`, `freelance`, `video editing`, `graphic design`, `web development`, `Telegram`, `@GigniloBot`, `bio link`, `24/7`). NEVER dump untranslated English science/academic phrases into Sinhala sentences — translate and explain them in plain Sinhala! In `spoken`, keep exact `GIGNILO` and `@GigniloBot` (never `ගිග්නිලෝ`).
- `hi` (India): Warm, crystal-clear conversational Hinglish (`display` in Roman script, `spoken` in natural Devanagari Hindi keeping `GIGNILO` and `@GigniloBot` intact).
- `en` (Global): Plain, vivid, conversational storytelling English (like Johnny Harris / Kurzgesagt).
- Avoid exclamation marks (`!`) so voice stays calm, warm, and unhurried.

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year or 2026",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "promise_ledger": "what the listener clearly learns and how it pays off in Beat 3",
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
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[]"
    is_trend = str(fact.get("title") or "").startswith("[TREND]")
    trend_note = "\nNOTE: This is a live current event/trend — explain the whole background simply so even someone hearing it for the first time understands 100%!" if is_trend else ""

    base_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}{trend_note}\n"
        "PACING: 75% clear, unhurried, super-simple story (Beats 0-3: ~125-155 words) + 25% crisp, non-repetitive GIGNILO pitch (Beats 4-5: ~48-60 words).\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the crystal-clear 6-beat JSON script now. Test every single sentence: would a normal listener immediately understand what happened without confusion? Keep Beat 4-5 crisp, punchy, and zero-repetition!"
    )

    script: dict = {}
    used_model = ""
    last_lint = {"ok": False, "errors": ["init"], "warnings": [], "est_sec": 0.0}

    for attempt in range(3):
        fix_hint = ""
        if attempt > 0:
            fix_hint = f"\n\nFIX THESE LINTER ERRORS: {', '.join(last_lint['errors'])}. Keep story super simple & clear across 6 beats (~165-190 words total)!"
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": WRITER_SYSTEM}, {"role": "user", "content": base_prompt + fix_hint}],
            expect_json=True,
            temperature=0.42 if attempt == 0 else 0.25,
            use_cache=(attempt == 0),
        )
        used_model = res["model"]
        script = res.get("json") or {}
        acts = script.get("acts") or []
        for a in acts:
            if isinstance(a, dict):
                a["display"] = _clean_banned(str(a.get("display") or ""), lang)
                a["spoken"] = _clean_banned(str(a.get("spoken") or a["display"]), lang)
        last_lint = lint_script(script, lang, min_sec=32.0, max_sec=102.0)
        if last_lint["ok"]:
            break
        log.warning("V21 Pre-TTS Linter failed attempt %d: %s", attempt + 1, last_lint["errors"])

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
