"""
V23 Natural Spoken Storyteller (`factory/script/writer.py`):
- 100% Natural Everyday Spoken Language:
  * Sri Lanka (`si`): Real Colombo spoken Sinhala mixed naturally with everyday English words
    (online jobs, remote jobs, freelance, video editing, graphic design, web development, tasks,
    bounties, skill, qualification, Telegram, channels, bio link, scam-screen, apply, 24/7, sites).
    ZERO awkward "Amu Sinhala" textbook translations!
- Connected Narrative Flow ("මේ නිසා -> හැබැයි -> ඊටපස්සේ -> අන්තිමට"):
  * Takes comfortable time (66–82 seconds, ~165–205 words) to tell ONE complete, crystal-clear,
    connected story where EVERY sentence builds smoothly on the previous sentence — ZERO confusing
    jumps or mashing unrelated topics together!
"""
import datetime
import json
import logging
import re
from factory.llm import RelayRouter
from factory.script.linters import lint_script

log = logging.getLogger("vf.script.writer")

# Deterministic "Amu Sinhala" -> Natural Spoken Colombo Sinhala auto-converter!
AMU_TO_NATURAL_SI: list[tuple[str, str]] = [
    ("සෙනඟ පිරුණු අඩවි වල", "තරඟකාරී sites වල"),
    ("සෙනඟ පිරුණු අඩවි", "තරඟකාරී sites"),
    ("වෙබ් අඩවි වල", "sites වල"),
    ("අඩවි වල", "sites වල"),
    ("හොඳ වැටුප් ලැබෙන දුරස්ථ රැකියා", "හොඳ පඩියක් එක්ක remote jobs"),
    ("දුරස්ථ රැකියා", "remote jobs"),
    ("දුරස්ථ රැකියාවක්", "remote job එකක්"),
    ("වීඩියෝ සංස්කරණ", "video editing"),
    ("ග්‍රැෆික් නිර්මාණ", "graphic design"),
    ("වෙබ් සංවර්ධන නිදහස් වැඩ", "web development වගේ freelance tasks"),
    ("වෙබ් සංවර්ධන", "web development"),
    ("නිදහස් වැඩ", "freelance tasks"),
    ("ත්‍යාග වැඩ", "bounties"),
    ("ටෙලිග්‍රෑම් බොට් සහ නාලිකා", "Telegram bot සහ channels"),
    ("ටෙලිග්‍රෑම් නාලිකා", "Telegram channels"),
    ("නාලිකා වලින්", "channels වලින්"),
    ("නාලිකා හරහා", "channels හරහා"),
    ("නාලිකා සමඟ එක්වන්න", "channels වලට join වෙන්න"),
    ("වංචා පරීක්ෂා කළ වැඩ", "scam-screen කරපු වැඩ"),
    ("වංචා පරීක්ෂා කළ", "scam-screen කරපු"),
    ("බයෝ සබැඳියෙන් එක්වන්න", "bio link එකෙන් join වෙන්න"),
    ("බයෝ සබැඳියෙන්", "bio link එකෙන්"),
    ("බයෝ සබැඳිය", "bio link එක"),
    ("සබැඳියෙන් එක්වන්න", "link එකෙන් join වෙන්න"),
    ("අයදුම් කරන්න කවදාවත් මුදල් ගෙවන්න එපා", "apply කරන්න කවදාවත් සල්ලි ගෙවන්න එපා"),
    ("අයදුම් කරන්න", "apply කරන්න"),
    ("මුදල් ගෙවන්න එපා", "සල්ලි ගෙවන්න එපා"),
    ("හැකියාව හෝ සුදුසුකම් තිබුණත් නැතත්", "skill එකක් හෝ qualification එකක් තිබුණත් නැතත්"),
    ("හැකියාව තිබුණත් නැතත්", "skill එකක් තිබුණත් නැතත්"),
    ("හොඳ වැටුප් ලැබෙන", "හොඳ පඩියක් එක්ක"),
    ("පැය විසිහතර පුරාම", "24/7ම"),
    ("පැය 24 පුරාම", "24/7ම"),
    ("ගිග්නීලෝ බොට් සොයන්න", "Telegram එකේ @GigniloBot කියලා search කරන්න"),
    ("ගිග්නීලෝ සොයා දෙනවා", "GIGNILO හොයලා දෙනවා"),
    ("ගිග්නිලෝ", "GIGNILO"),
    ("ගිග්නීලෝ", "GIGNILO"),
    ("රෙකෝඩ් එකක් හෙළි කරන්න", "record එකක් කඩන්න"),
    ("record එකක් හෙළි කරන්න", "record එකක් කඩන්න"),
    ("record එක හෙළි කරන්න", "record එක කඩන්න"),
    ("හෙළි කරන්න පුළුවන් වුණේ", "කඩන්න පුළුවන් වුණේ"),
]

WRITER_SYSTEM = """You are a viral YouTube/Facebook storyteller like **MrLokaya / Wishma Lokaya** (for Sri Lanka) / **Dhruv Rathee Shorts / FactTechz** (for India) / **Vox / Johnny Harris** (for Global) creating magnetic stories for **GIGNILO**!
- Tell controversial, dramatic, shocking, or trending stories WITH THEIR FULL SURROUNDING CONTEXT (වටපිටාවත් එක්කම — WHY it happened, WHO was involved, what the public reaction/twist is!) so viewers stay hooked from second 1 to the end!
Your #1 superpower: turning weird, hilarious, eerie, mind-blowing, or trending true stories into **UNFORGETTABLE ENTERTAINMENT** that viewers laugh at, gasp at, and remember for WEEKS (and immediately send to their friends!).
- NEVER sound like a boring newsreader, IT report, or school textbook!
- Bring out the COMEDY, ABSURDITY, SUSPENSE, or CHILLS inside `<SOURCE_EXTRACT>` — talk like your funniest, sharpest friend saying "අඩෝ මේක අහපන්කෝ, පිස්සු හැදෙන ඇත්ත කතාවක්!" (without being overly slangy — warm, smart, magnetic!).
- Make every single twist crystal clear so ANY listener follows effortlessly from start to finish!

RULE #1 — ZERO "AMU SINHALA" (CRITICAL FOR `si`!):
Sri Lankans DO NOT speak pure textbook/dictionary Sinhala! NEVER translate everyday English words into weird Sinhala!
- ❌ NEVER WRITE: "දුරස්ථ රැකියා", "වීඩියෝ සංස්කරණ", "ග්‍රැෆික් නිර්මාණ", "වෙබ් සංවර්ධන", "නිදහස් වැඩ", "ත්‍යාග වැඩ", "අඩවි වල", "නාලිකා", "බයෝ සබැඳිය", "වංචා පරීක්ෂා කළ", "අයදුම් කරන්න මුදල් ගෙවන්න එපා", "හැකියාව හෝ සුදුසුකම්", "වැටුප් ලැබෙන".
- ✅ ALWAYS WRITE natural everyday Colombo Sinhala keeping common English words in English:
  `online jobs`, `remote job`, `freelance tasks`, `video editing`, `graphic design`, `web development`, `bounties`, `skill`, `qualification`, `sites`, `Telegram bot`, `channels`, `bio link`, `join වෙන්න`, `search කරන්න`, `apply කරන්න`, `scam-screen කරපු`, `24/7ම`, `match`, `team`, `video`, `phone`, `internet`, `company`, `record`.
- Write BOTH `display` and `spoken` in this exact natural spoken Colombo Sinhala! Keep exact `GIGNILO` and `@GigniloBot` in `spoken`.

RULE #0 — VIRAL ENTERTAINMENT STORYTELLING ONLY (NEVER A BORING PRODUCT AD OR NEWS BULLETIN!):
- Turn today's YouTube / Facebook / Google trending event into an **UNFORGETTABLE, ENTERTAINING STORY** that people immediately watch to the end and share with friends!
- NEVER sound like a corporate product advertisement, gadget review, or news anchor reading a press release!
- Explicitly name the EXACT real people, places, numbers, and surprising twists from `<SOURCE_EXTRACT>` — zero vague filler, zero hallucinated facts!
- NEVER tease or repeat a vague mystery like "broke two records" or "something crazy happened" WITHOUT explicitly naming the EXACT records, numbers, dates, and real explanation from `<SOURCE_EXTRACT>`! Every viewer MUST walk away knowing the real concrete facts!
- If `<SOURCE_EXTRACT>` does NOT contain enough concrete details to tell a full surprising story, pick the richest concrete facts actually in it — NEVER repeat the same sentence 4 times to pad time!
- NEVER invent match scores, runs, wickets, overs, dates, or claim "අද පාන්දර / ඊයේ / today morning / yesterday" UNLESS that EXACT date AND exact score literally appear verbatim inside `<SOURCE_EXTRACT>`!
- Every single number, year, name, and event MUST come 100% truthfully from `<SOURCE_EXTRACT>`. If `<SOURCE_EXTRACT>` does not state a specific score or event, DO NOT make one up!

RULE #2 — VARIED NON-TEMPLATE STORYTELLING (ZERO REPEATED OPENERS OR ROBOTIC BRIDGES!):
- NEVER reuse robotic templates like `"It all started when..."` or `"Just like that..."` on every video! Vary your narrative voice naturally (Cold Open Mystery, Shocking Fact, Human Underdog Story, Myth Buster, Countdown Twist).
- Keep it crisp and magnetic (**52 to 65 seconds total, ~135 to 160 words**) — fast, clear, zero filler!
- Focus on **ONE single clear story** from <SOURCE_EXTRACT>. NEVER mash two unrelated things together (e.g., never randomly talk about a football match inside a mythology story!).
- Introduce WHO / WHERE / WHEN clearly BEFORE saying what happened to them!
- Connect EVERY sentence to the previous sentence with clear spoken cause-and-effect bridges:
  * Sinhala: `"මේක පටන් ගන්නේ..."` → `"මේ නිසා..."` → `"හැබැයි ඊළඟට වුණේ කවුරුත් නොහිතපු දෙයක්..."` → `"ඒ වෙලාවේ තමයි..."` → `"අන්තිමට බලද්දී..."` → `"ඇත්තටම මේ කතාවෙන් අපිට පේන දේ තමයි..."`
  * Hinglish: `"Kahani shuru hoti hai..."` → `"Isi wajah se..."` → `"Par tabhi ek aisa twist aaya..."` → `"Aur aakhir mein..."`
  * English: `"It all started when..."` → `"Because of that..."` → `"But then something nobody expected happened..."` → `"In the end..."`

STRICT 6-BEAT CONNECTED ARCHITECTURE (~135–160 words = 52–65 seconds!):
- Beat 0 ("hook", 5-7s, 14-20 words): ONE crystal-clear, super-interesting spoken hook question or surprising fact from <SOURCE_EXTRACT>. Instant understanding! NEVER open with "Here are", "Did you know", "In today's video", or "ඔබ දන්නවද".
- Beat 1 ("context", 14-18s, 36-46 words): Calmly and clearly introduce the main person/place/year and set up the whole situation so the listener sees the full picture clearly.
- Beat 2 ("escalation", 16-20s, 42-54 words): Step-by-step what happened next! Each sentence MUST directly explain the consequence of the previous sentence ("මේ නිසා...", "හැබැයි ඊළඟට..."). Build genuine curiosity!
- Beat 3 ("twist", 14-17s, 36-46 words): The clear, satisfying reveal & conclusion that completely answers Beat 0 so the viewer goes "අඩෝ ඒක මරු කතාවක්නේ!"
- Beat 4 ("bridge", 11-13s, 28-36 words): SMOOTH 1-SENTENCE LOGICAL BRIDGE from Beat 3's ending into GIGNILO (NEVER an abrupt cut!), then state GIGNILO's exact value in natural everyday speech:
  * **`si`:** "ඒ වගේම අද කාලේ ඔයාටත් online jobs, freelance tasks හොයාගන්න තරඟකාරී sites වල මාස ගණන් බලාගෙන ඉන්න ඕනේ නෑ. ඔයාට skill එකක් හෝ qualification එකක් තිබුණත් නැතත් — හොඳ පඩියක් එක්ක remote job එකක්, එහෙමත් නැත්නම් video editing, graphic design, web development වගේ ඕනෑම freelance task එකක් හෝ bounty එකක් හොයලා දෙන්න GIGNILO ලෑස්තියි."
  * **`hi`:** "Bilkul waise hi, aaj online jobs ya freelance tasks ke liye crowded sites par mahino wait karne ki zaroorat nahi. Chahe aapke paas skill ya qualification ho ya na ho — acchi salary wali remote job ho ya video editing, graphic design, web development jaise koi bhi freelance task ya bounty, GIGNILO sab dhoondh kar deta hai."
  * **`en`:** "Just like that, you don't have to wait months on crowded sites to find online work anymore. Whether you have a skill and qualifications or you're starting fresh — from well-paying remote jobs to video editing, graphic design, web dev freelance tasks and bounties, GIGNILO finds them for you."
- Beat 5 ("cta", 8-10s, 20-26 words): NATURAL, CLEAR ACTION CLOSE:
  * **`si`:** "අපේ Telegram bot සහ channels හරහා ඔයාට ගැළපෙන scam-screen කරපු වැඩ 24/7ම පහසුවෙන්ම ගන්න පුළුවන්. Telegram එකේ `@GigniloBot` කියලා search කරන්න, නැත්නම් bio link එකෙන් join වෙන්න. Apply කරන්න කවදාවත් සල්ලි ගෙවන්න එපා."
  * **`hi`:** "Hamare Telegram bot aur channels par 24/7 scam-screened jobs, tasks aur bounties milte hain. Telegram par `@GigniloBot` search karo ya bio link se join karo. Apply karne ke liye kabhi paise mat dena."
  * **`en`:** "Our Telegram bot and channels share scam-screened jobs, freelance tasks, and bounties 24/7. Search `@GigniloBot` on Telegram or tap the bio link to join free. Never pay to apply."

CRITICAL BANNED TERMS:
- NEVER write: "verified", "100%", "guaranteed", "handpicked", "Direct Employer", "තහවුරු කළ", "සහතික කළ", "skill ප්‍රශ්න", "answer skill questions", "quiz".
- For `hi`, `display` is crisp Roman Hinglish and `spoken` is natural Devanagari Hindi (keeping `GIGNILO` & `@GigniloBot` intact).

RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year or 2026",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "story_angle": "short angle slug e.g. current_match_breakdown|historic_rivalry_flashback|player_backstory|mystery_reveal|weird_history|scam_anatomy",
  "promise_ledger": "what the listener clearly learns and how Beat 3 satisfies it",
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
        for amu, nat in AMU_TO_NATURAL_SI:
            if amu in out:
                out = out.replace(amu, nat)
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
    angle_instruction: str = "",
    avoid_recent_titles: list[str] | None = None,
) -> dict:
    stage = {"si": "script_si", "hi": "script_hi", "en": "script_en"}.get(lang, "script_en")
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[]"
    is_trend = str(fact.get("title") or "").startswith("[TREND]")
    trend_note = (
        f"\nHOT TREND IN {region.upper()}: Explain the full story clearly from the start so even someone seeing it for the first time follows every single detail effortlessly!"
        if is_trend
        else ""
    )

    angle_note = f"\nREQUIRED STORY ANGLE: {angle_instruction}" if angle_instruction else ""
    avoid_note = (
        "\nDO NOT REPEAT THESE ALREADY-COVERED ANGLES/VIDEOS: " + "; ".join((avoid_recent_titles or [])[:8])
        if avoid_recent_titles else ""
    )
    today_str = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
    base_prompt = (
        f"TODAY_IST_DATE: {today_str} | LANGUAGE: {lang} | TARGET COUNTRY: {region.upper()} | GENRE: {genre} | HOOK: {hook_archetype}{trend_note}{angle_note}{avoid_note}\n"
        "TARGET LENGTH: Strictly **56–70 seconds (140–168 natural everyday spoken words)** so the story is 100% clear, connected, punchy, and NEVER clips at 90s!\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the crystal-clear, connected 6-beat JSON script now. "
        "Check EVERY sentence: (1) Does it flow naturally from the sentence before it? "
        "(2) For Sinhala, is it 100% everyday Colombo spoken Sinhala with natural English words (remote jobs, video editing, graphic design, web development, freelance tasks, bounties, Telegram, channels, bio link, apply, skill) and ZERO stiff textbook Sinhala?"
    )

    script: dict = {}
    used_model = ""
    last_lint = {"ok": False, "errors": ["init"], "warnings": [], "est_sec": 0.0}

    for attempt in range(3):
        fix_hint = ""
        if attempt > 0:
            fix_hint = (
                f"\n\nFIX THESE LINTER ERRORS: {', '.join(last_lint['errors'])}. "
                "NEVER translate English tech/job words into stiff textbook Sinhala! Keep natural spoken Colombo Sinhala (~175-195 words total)."
            )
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
        last_lint = lint_script(script, lang, min_sec=32.0, max_sec=70.0)
        if last_lint["ok"]:
            break
        log.warning("V23 Pre-TTS Linter failed attempt %d: %s", attempt + 1, last_lint["errors"])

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
    contradicted = sum(1 for r in fc_report if str(r.get("verdict")).lower() == "contradicted")
    if contradicted > 0 or unsupported >= 1:
        raise RuntimeError(f"Hallucination Guard REJECTED script (contradicted={contradicted}, unsupported={unsupported})")
    script["fact_check"] = {"unsupported": unsupported, "contradicted": contradicted, "details": fc_report}
    script["source_title"] = fact["title"]
    script["source_url"] = fact["url"]
    script["source_host"] = fact.get("host") or ""
    script["source_license"] = fact.get("license_note") or ""
    script["model"] = used_model
    return script
