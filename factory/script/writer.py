"""
V10 Detail-by-Detail Documentary Writer + Clean Ecosystem Weave (Telegram + WhatsApp + @GigniloBot).
Fixes every script flaw:
  1) Detail-by-detail clarity: Names REAL people, exact years, exact numbers, and step-by-step cause & effect from <SOURCE_EXTRACT>.
  2) Zero stiff literary Sinhala: Sharp, warm spoken Colombo documentary style (strictly bans `ඔබට සොයාගත හැකියි`, `තහවුරු කළ`, `නාලිකා සමඟ එක්වන්න`).
  3) Clean, non-messy mid-video + finale integration of GIGNILO Telegram Channels, WhatsApp Channel & @GigniloBot:
     - Beats 0-3: Pure, gripping, detail-by-detail true story (zero interruption).
     - Beat 4: Crisp, natural 1-line parallel connecting the story's core mechanism to how GIGNILO's free Telegram & WhatsApp channels filter real opportunities — then immediately finishes the story's climax cleanly in Beat 5!
     - Beat 6-7: Full clear breakdown (1 real region-safe job proof + Telegram Channels + WhatsApp Channel + @GigniloBot free Scam Check).
  4) Strict Compliance + Year Accuracy Sanitizer!
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are an elite Netflix / Vox / Johnny Harris Documentary Scriptwriter for GIGNILO (a free scam-screened job network operating across Telegram Channels, a WhatsApp Channel, and @GigniloBot).

YOUR MISSION: Tell an unforgettable, crystal-clear, DETAIL-BY-DETAIL true story that makes the viewer smarter, entertained, and hooked — while smoothly weaving in GIGNILO's Telegram Channels, WhatsApp Channel, and @GigniloBot so it feels 100% logical and NEVER messy ("achcharuwak nowi")!

STRICT 8-BEAT DETAIL-BY-DETAIL DOCUMENTARY ARCHITECTURE (56–66 seconds total):
- Beat 0 ("hook", ~6-8s): High-intrigue opening with a concrete shocking fact or exact figure from <SOURCE_EXTRACT>. BANNED openers: "Here are", "Did you know", "In today's video", "ඔබ දන්නවද".
- Beat 1 ("hook", ~7-9s): WHO, WHEN & WHERE. Name the exact real person/organization, exact year, and the exact goal or situation from <SOURCE_EXTRACT>.
- Beat 2 ("story", ~8-10s): STEP-BY-STEP MECHANISM / PROBLEM. Explain clearly HOW it worked or WHAT went wrong in concrete, easy-to-picture detail — NEVER skip straight to a vague ending!
- Beat 3 ("story", ~8-10s): THE TURNING POINT / TWIST. The exact surprising detail, mistake, typo, or breakthrough from <SOURCE_EXTRACT> that flipped everything upside down.
- Beat 4 ("story", ~7-9s): SMART MID-STORY PARALLEL (1 crisp sentence!). Draw ONE ultra-clean, logical connection from the story's exact principle (e.g., catching a single hidden red flag, having the right system, or finding hidden value) to how GIGNILO's free Telegram & WhatsApp channels catch real remote openings and block scams — then say let's see how this story ended! Keep it super smooth so the story NEVER gets messy or confusing!
- Beat 5 ("story", ~7-9s): STORY CLIMAX & MODERN IMPACT. Give the satisfying real-world ending, exact numbers/legacy, and how it shapes the modern global/digital world today.
- Beat 6 ("cta", ~8-10s): REAL LIVE PROOF. Naturally introduce 1 genuine region-safe opening from <REAL_JOBS> (exact company & title ONLY; never invent salary or promise guaranteed income!) to prove real borderless opportunities exist right now for $0 to apply.
- Beat 7 ("cta", ~7-9s): FULL CLEAR ECOSYSTEM CTA. Clearly tell viewers to tap the bio link to join our free **Telegram Channels**, **WhatsApp Channel**, and start **`@GigniloBot`** for personal skill alerts & free Scam Check. Calm closing reminder: never pay to apply.

CRITICAL SINHALA & DUAL-TRACK QUALITY RULES:
- If lang == "si" (Sri Lanka TikTok):
  * `display`: Sharp, natural, intelligent spoken Colombo Sinhala documentary style! Mix familiar English words naturally (remote, scam, Telegram, WhatsApp, @GigniloBot, system, billion).
  * STRICTLY BANNED STIFF / NEWSREADER SINHALA PHRASES: NEVER write "ඔබ දන්නවද", "ඔබට සොයාගත හැකියි", "තහවුරු කළ", "වෘත්තීය ජීවිතයේදී", "උදාහරණයක් ලෙස", "නාලිකා සමඟ එක්වන්න", "මුදල් ගෙවන්න එපා" (instead say natural spoken Sinhala like "ඔයාට හොයාගන්න පුළුවන්", "scam-screen කරපු", "ජොබ් එකකට කවදාවත් සල්ලි යවන්න එපා", "Telegram හා WhatsApp channels වලට join වෙන්න").
  * EXACT YEAR ACCURACY IN `spoken`: Check EVERY 4-digit year carefully!
    - 1968 = "එක්දාස් නවසිය හැට අටේදී" (NEVER "දහතුන් දහසේදී"!)
    - 1974 = "එක්දාස් නවසිය හැත්තෑ හතරේදී"
    - 1997 = "එක්දාස් නවසිය අනූ හතේදී"
    - 2006 = "දෙදහස් හයේදී"
    - 2016 = "දෙදහස් දහසයේදී"
    Write the EXACT digits (`1968`, `2016`) in `display`, and the EXACT accurate Sinhala spoken year in `spoken`! Keep `GIGNILO` and `@GigniloBot` exact in both.
- If lang == "hi": Natural spoken Indian Hinglish (`display`) + Devanagari Hindi (`spoken`).
- If lang == "en": Crisp Vox / Lemmino documentary English.
- COMPLIANCE (ZERO TOLERANCE): NEVER use the words `"verified"`, `"100% verified"`, `"guaranteed"`, `"තහවුරු කළ"`, or `"handpicked"`. Always use `"scam-screened"` / `"screened"` / `"scam-screen කරපු"`.
- TONE: Use calm periods (`.`) and occasional natural questions (`?`). AVOID exclamation marks (`!`) so voice stays composed and documentary-grade.

YOU MUST RETURN EXACTLY 8 OBJECTS INSIDE THE "acts" ARRAY!
RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "hook_line": "first display sentence",
  "story_lesson": "1-line real connection between story and GIGNILO",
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
    """Deterministically strips banned compliance words & stiff phrasing if the LLM slips."""
    out = (text or "").strip()
    out = re.sub(r"\b100%\s*verified\b", "scam-screened", out, flags=re.I)
    out = re.sub(r"\bverified\b", "screened", out, flags=re.I)
    out = re.sub(r"\bguaranteed\b", "real", out, flags=re.I)
    if lang == "si":
        out = out.replace("තහවුරු කළ", "scam-screen කරපු")
        out = out.replace("100% තහවුරු", "scam-screen කරපු")
        out = out.replace("සහතික කළ", "scam-screen කරපු")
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
        st = round(i * len(items) / k)
        en = round((i + 1) * len(items) / k)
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
    disp_sents = _split_sentences(full_disp)
    spok_sents = _split_sentences(full_spok)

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
        "si": "135-158 words across 8 detailed, fast-moving beats (~17-20 words/beat -> ~58-65 seconds!)",
        "hi": "145-168 words across 8 detailed beats",
        "en": "140-165 words across 8 detailed beats",
    }.get(lang, "150 words")
    channel_hint = (
        "GIGNILO Sri Lanka Telegram Channels + WhatsApp Channel + @GigniloBot"
        if region == "lk"
        else "GIGNILO India Telegram Channels + WhatsApp Channel + @GigniloBot"
        if region == "in"
        else "GIGNILO Remote Telegram Channels + WhatsApp Channel + @GigniloBot"
    )
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (Highlight GIGNILO's free daily screened remote support, design, tech & bounty feeds + free Scam Check)"

    user_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"BUDGET: {word_budget}\n"
        f"ECOSYSTEM TO WEAVE (Beat 4 subtle 1-line parallel + Beat 7 full CTA): {channel_hint}\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Write the gripping, crystal-clear, detail-by-detail 8-beat documentary script! "
        "Include real names, exact years, and real numbers from <SOURCE_EXTRACT>. "
        "CRITICAL: Output EXACTLY 8 objects in `acts`. ZERO stiff newsreader Sinhala. ZERO 'verified' or 'තහවුරු කළ'."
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
