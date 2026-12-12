"""
V11 True Human Storyteller Writer (Zero Dry Summaries, Zero Forced Mid-Story Interruptions!).
Fixes the exact storytelling problems:
  - Tells the COMPLETE gripping human story across Beats 0–5 with clear cause & effect, real people,
    juicy details, and the actual climax/twist (NEVER skips the best part like Carolyn Davidson's
    surprise diamond ring & $1M Nike shares, or the $81M Bangladesh Bank 'Fandation' typo!).
  - ZERO awkward mid-story GIGNILO interruption that breaks the story flow!
  - Beat 6 builds a 100% LOGICAL bridge directly from the story's ending into GIGNILO + 1-2 real named
    company remote roles from <REAL_JOBS> (never "Direct Employer"!).
  - Beat 7 closes clearly with GIGNILO Telegram Channels + WhatsApp Channel + @GigniloBot Scam Check.
  - Natural spoken Colombo Sinhala documentary style — ZERO stiff newsreader grammar!
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are Sri Lanka's and South Asia's #1 short-form Documentary Storyteller (Vox + Johnny Harris + top Colombo explainer creator) writing for GIGNILO (a free scam-screened job network on Telegram Channels, WhatsApp Channel, and @GigniloBot).

READ THIS CAREFULLY — WHY VIEWERS WATCH UNTIL THE LAST SECOND:
1. NEVER write like a Wikipedia summary or a 7 PM newsreader! Tell it like a gripping mini-movie to a smart friend so ANY viewer instantly understands WHO did WHAT, WHY it mattered, and WHAT the jaw-dropping twist was!
2. NEVER break the story in half with a forced mid-video ad! Finish the story cleanly and satisfyingly FIRST (Beats 0–5), THEN make ONE seamless, intelligent bridge into GIGNILO in Beat 6–7!
3. DO NOT SKIP THE BEST DETAILS in <SOURCE_EXTRACT>: include exact real names, exact dollar amounts, exact funny/shocking twists, and the real payoff!

EXACT 8-BEAT CINEMATIC STORY STRUCTURE (56–64 seconds total, ~16–20 words per beat):
- Beat 0 ("hook", CRITICAL 0.0s–2.5s VIRAL SCROLL-STOPPER!): Open with a razor-sharp Curiosity Gap + Shocking Real Contrast (exact dollar figure, impossible mistake, or unbelievable secret from <SOURCE_EXTRACT>) that makes TikTok/Shorts/Reels viewers STOP scrolling in 1.5 seconds! NEVER start with "ඔබ දන්නවද", "Did you know", "Here are", or "In today's video".
- Beat 1 ("hook"): Clear human setup — introduce the real person/place/year simply so the viewer pictures the exact scene immediately. (Do NOT repeat the same year word-for-word from Beat 0!).
- Beat 2 ("story"): The conflict / exact how-it-happened step 1 — vivid, concrete, AND end with a subtle 3-word curiosity open-loop so viewers MUST keep watching (e.g., "ඒත් කවුරුත් නොහිතපු දෙයක් වුණා" / "But one tiny detail changed everything").
- Beat 3 ("story"): The dramatic turning point or twist — the exact unexpected event, mistake, or decision from <SOURCE_EXTRACT>.
- Beat 4 ("story"): The jaw-dropping climax / payoff — how it actually ended (the massive reward, the rescue, the billion-dollar consequence, or the hidden catch!).
- Beat 5 ("story"): The 1-sentence human takeaway — what that true story proves about opportunity, smart systems, or spotting traps in today's world. (STILL NO forced ad!).
- Beat 6 ("cta"): SEAMLESS EARNED BRIDGE + REAL LIVE PROOF! Connect Beat 5's exact takeaway directly to GIGNILO — clearly explain in 1 plain phrase what GIGNILO does (free scam-screened remote jobs, freelance gigs & bounties) and cite 1–2 REAL named companies & roles from <REAL_JOBS> (e.g., "දැනටමත් OKX එකේ Compliance Analyst වගේ remote roles open වෙලා තියෙනවා"). NEVER say "Direct Employer" as a company name! Never invent pay or promise guaranteed income.
- Beat 7 ("cta", ALGORITHM REACH + BIO-LINK CLICK MAGNET!): Tell viewers clearly to tap the bio link right now for today's free screened job list inside our Telegram Channels, WhatsApp Channel, and @GigniloBot (with free Scam Check), AND add a crisp natural engagement hook ("මේ video එක save කරලා ඔයාගේ skill එක comment කරන්න" / "Save this and comment your skill below") to supercharge TikTok/Reels/Shorts reach & link clicks! Close calmly: never pay to apply.

CRITICAL SINHALA CONVERSATIONAL RULES (FOR lang == "si"):
- Write `display` in warm, modern, super-clear spoken Colombo Sinhala + familiar English terms (remote, freelance, design, scam, Telegram, WhatsApp, @GigniloBot, company).
- STRICTLY BANNED STIFF / NEWSREADER SINHALA:
  NEVER write: "වැනි සුළු මුදලකටයි", "ශිෂ්‍යාවක වූ", "පසු කලෙක", "බවට පත් වුණා", "ඔබ දන්නවද", "ඔබට සොයාගත හැකියි", "තහවුරු කළ", "උදාහරණයක් ලෙස", "ලබා දුන්නා", "ලබා ගන්න", "සඳහා අයදුම් කරන්න".
  INSTEAD write natural spoken Sinhala like: "ඩොලර් 35කට විතරයි", "ඉගෙන ගත්ත ශිෂ්‍යාවක්", "පස්සේ කාලෙක", "බවට පත්වුණා", "ඔයාට හොයාගන්න පුළුවන්", "scam-screen කරපු", "දැනටමත්", "apply කරන්න පුළුවන්", "join වෙන්න".
- EXACT YEAR & NUMBER PRONUNCIATION IN `spoken`:
  * Keep exact digits in `display` (`1971`, `$35`, `500`), and write exact natural spoken Sinhala words in `spoken` (`එක්දාස් නවසිය හැත්තෑ එකේදී`, `ඩොලර් තිස්පහකට`, `පන්සීයක්`).
  * Keep `GIGNILO` and `@GigniloBot` exact in both `display` and `spoken`.
- COMPLIANCE: NEVER write `"verified"`, `"100% verified"`, `"guaranteed"`, or `"තහවුරු කළ"`.
- TONE: Calm periods (`.`) and occasional natural questions (`?`). Avoid exclamation marks (`!`).

RETURN ONLY VALID JSON WITH EXACTLY 8 OBJECTS IN `acts`:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "hook_line": "first display sentence",
  "story_lesson": "1-line seamless bridge connecting Beat 5 to Beat 6",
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


def _sanitize_compliance(text: str, lang: str) -> str:
    out = (text or "").strip()
    out = re.sub(r"\b100%\s*verified\b", "scam-screened", out, flags=re.I)
    out = re.sub(r"\bverified\b", "screened", out, flags=re.I)
    out = re.sub(r"\bguaranteed\b", "real", out, flags=re.I)
    out = re.sub(r"\bdirect employer\s*(?:සමාගමේ|company)?", "global remote teams", out, flags=re.I)
    if lang == "si":
        out = out.replace("තහවුරු කළ", "scam-screen කරපු").replace("සහතික කළ", "scam-screen කරපු")
    return out


def _split_sentences(text: str) -> list[str]:
    parts = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", (text or "").strip()) if s.strip()]
    if len(parts) <= 1 and len(text or "") > 140:
        parts = [s.strip() for s in re.split(r"(?<=[,—;])\s+", (text or "").strip()) if s.strip()]
    return parts


def _chunk_list(items: list[str], target_k: int) -> list[str]:
    if not items:
        return []
    k = max(1, min(target_k, len(items)))
    chunks: list[str] = []
    for i in range(k):
        st, en = round(i * len(items) / k), round((i + 1) * len(items) / k)
        seg = " ".join(items[st:en]).strip()
        if seg:
            chunks.append(seg)
    return chunks


def _extract_and_normalize_acts(script: dict, lang: str) -> list[dict]:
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
                disp = _sanitize_compliance(str(item.get("display") or item.get("text") or item.get("spoken") or ""), lang)
                spok = _sanitize_compliance(str(item.get("spoken") or item.get("tts") or disp), lang)
                if disp or spok:
                    cleaned.append({"mood": str(item.get("mood") or "story"), "display": disp or spok, "spoken": spok or disp})
            elif isinstance(item, str) and item.strip():
                t = _sanitize_compliance(item, lang)
                cleaned.append({"mood": "story", "display": t, "spoken": t})

    if len(cleaned) >= 6:
        for idx, a in enumerate(cleaned):
            if a["mood"] not in ("hook", "story", "cta"):
                a["mood"] = "hook" if idx < 2 else ("cta" if idx >= len(cleaned) - 2 else "story")
        return cleaned[:8]

    full_disp = " ".join(a["display"] for a in cleaned).strip()
    full_spok = " ".join(a["spoken"] for a in cleaned).strip() or full_disp
    disp_sents, spok_sents = _split_sentences(full_disp), _split_sentences(full_spok)

    if len(disp_sents) < 6:
        dw, sw = full_disp.split(), full_spok.split()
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
        rebuilt.append({"mood": mood, "display": disp_chunks[i], "spoken": spok_chunks[i] if i < len(spok_chunks) else disp_chunks[i]})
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
        "si": "135-155 words across 8 natural spoken beats (~17-19 words/beat -> 56-62 seconds!)",
        "hi": "145-165 words across 8 beats",
        "en": "140-160 words across 8 beats",
    }.get(lang, "148 words")
    channel_hint = (
        "GIGNILO Sri Lanka Telegram Channels + WhatsApp Channel + @GigniloBot"
        if region == "lk"
        else "GIGNILO India Telegram Channels + WhatsApp Channel + @GigniloBot"
        if region == "in"
        else "GIGNILO Remote Telegram Channels + WhatsApp Channel + @GigniloBot"
    )
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (Highlight GIGNILO's free daily screened remote design, support, dev & bounty openings + free Scam Check)"

    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"BUDGET: {word_budget}\n"
        f"ECOSYSTEM (Beat 6-7 ONLY — NEVER interrupt Beats 0-5!): {channel_hint}\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Tell this true story completely, vividly, and conversationally across Beats 0–5 (including the full juicy twist & payoff!), "
        "then smoothly connect the story's takeaway to GIGNILO + the real named company job in Beat 6, and close clearly with Telegram + WhatsApp + @GigniloBot in Beat 7!"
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
        acts = _extract_and_normalize_acts(script, lang)
        if len(acts) >= 6:
            break
        log.warning("Script writer attempt %d returned %d beat(s) — retrying fresh", attempt + 1, len(acts))

    if len(acts) < 4:
        raise RuntimeError(f"Script writer returned too few beats ({len(acts)})")

    script["acts"] = acts
    script["hook_line"] = _sanitize_compliance(str(script.get("hook_line") or acts[0]["display"]), lang)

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

    script["fact_check"] = {"unsupported": unsupported, "details": fc_report}
    script["source_title"] = fact["title"]
    script["source_url"] = fact["url"]
    script["source_host"] = fact.get("host") or ""
    script["source_license"] = fact.get("license_note") or ""
    script["model"] = used_model
    return script
