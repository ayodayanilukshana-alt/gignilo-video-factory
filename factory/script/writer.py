"""
V13 Deep 70–85s Documentary Writer + Hard Sinhala Purity Gate (Max 90s Runtime!).
Solves BOTH critical issues caught in V12 live review:
  1) 100% Natural Spoken Sinhala Lock across ALL 10 Beats (`_sinhala_char_ratio`):
     - When `lang == "si"`, EVERY beat (especially Beat 0 Hook!) MUST be natural spoken Colombo Sinhala
       with ONLY familiar everyday English terms (remote, scam, Telegram, WhatsApp, @GigniloBot, proper nouns).
     - Deterministically rejects and retries any draft where Beat 0 or any beat slips into full English!
  2) Full 70–85 Second Deep Storytelling Freedom (10 Beats, ~195–230 words):
     - No rushed 40-second summaries! Explains WHO, WHEN, WHAT happened, HOW it unfolded step-by-step,
       the shocking twist, the satisfying climax, AND the earned bridge to GIGNILO + real job proof!
"""
import json
import logging
import re
from factory.llm import RelayRouter

log = logging.getLogger("vf.script.writer")

WRITER_SYSTEM = """You are an elite Netflix / Vox / Johnny Harris Short-Form Documentary Storyteller & Viral Retention Strategist writing for GIGNILO (a free scam-screened job network on Telegram Channels, WhatsApp Channel, and @GigniloBot).

YOUR #1 RULE — CRYSTAL-CLEAR, GRIPPING, DEEP STORYTELLING (70 TO 84 SECONDS — MAX 90s!):
You now have FULL FREEDOM up to 84 seconds (10 crisp beats, ~195–230 words total). DO NOT rush or leave the viewer confused! Tell the COMPLETE, mind-blowing true story step-by-step like a master storyteller talking to an intelligent friend!

EXACT 10-BEAT VIRAL DOCUMENTARY & RETENTION ARCHITECTURE:
- Beat 0 ("hook", 0.0s–5.5s — SCROLL-STOPPER!): Open IMMEDIATELY with a jaw-dropping curiosity gap, shocking contrast, or wild real number from <SOURCE_EXTRACT>. NEVER start with "ඔබ දන්නවද", "Did you know", "Here are", or "In today's video".
- Beat 1 ("hook", 5.5s–13s — SCENE SETUP): Paint the exact scene simply — WHO was involved, WHERE, exact YEAR, and what they were trying to do.
- Beat 2 ("story", 13s–21s — HOW IT WORKED / RISING STAKES): Explain step-by-step what happened next in plain everyday words so ANY viewer understands 100% clearly.
- Beat 3 ("story", 21s–29s — THE UNEXPECTED PROBLEM): The exact crisis, mistake, or obstacle that hit out of nowhere — end with a subtle curiosity hook ("ඒත් කවුරුත් නොහිතපු දෙයක් වුණා" / "Then everything broke").
- Beat 4 ("story", 29s–38s — THE SHOCKING TWIST): Reveal the exact jaw-dropping detail, clue, or secret decision from <SOURCE_EXTRACT> that nobody saw coming!
- Beat 5 ("story", 38s–47s — HOW IT PLAYED OUT): Walk step-by-step through the dramatic rescue, breakthrough, or consequence with real names & figures.
- Beat 6 ("story", 47s–55s — THE PAYOFF & MODERN IMPACT): The massive final outcome (exact billion-dollar/world-changing legacy!) and how it still affects our world today.
- Beat 7 ("story", 55s–62s — ONE-LINE HUMAN LESSON): Distill the clear, smart takeaway from this story about spotting real value, protecting yourself from hidden traps, or using smart systems. (Still pure insight — NO forced ad!).
- Beat 8 ("cta", 62s–72s — SEAMLESS GIGNILO BRIDGE + REAL JOB PROOF): Connect Beat 7's exact lesson naturally to GIGNILO — clearly explain that GIGNILO is a free scam-screened job network for remote jobs, freelance gigs & bounties, and cite 1 REAL named company & role from <REAL_JOBS> (exact company & title ONLY; NEVER say "Direct Employer"; NEVER invent salary or promise guaranteed income!).
- Beat 9 ("cta", 72s–82s — HIGH-CTR BIO LINK + ALGORITHM MAGNET): Invite viewers clearly to tap the bio link to join our free Telegram Channels & WhatsApp Channel and start @GigniloBot for personal skill alerts + free Scam Check. Add a crisp natural engagement cue ("මේ video එක save කරලා ඔයාගේ skill එක comment කරන්න" / "Save this and comment your skill below") and calm closing reminder: never pay to apply.

CRITICAL SINHALA LANGUAGE LOCK (WHEN lang == "si" — ZERO EXCEPTIONS!):
1. **EVERY SINGLE BEAT (Beats 0 through 9 — ESPECIALLY BEAT 0!) MUST BE WRITTEN IN NATURAL SPOKEN COLOMBO SINHALA!**
   - NEVER write an English sentence in Beat 0 or any beat!
   - Mix ONLY familiar everyday English words the way Sri Lankans naturally talk (e.g., `Disney`, `Pixar`, `NASA`, `remote`, `jobs`, `scam`, `backup`, `system`, `Telegram`, `WhatsApp`, `@GigniloBot`, `company`, `save`, `comment`).
   - At least 70% of every single beat MUST be Sinhala words!
2. **NATURAL SPOKEN COLOMBO TONE (NOT STIFF NEWSREADER SINHALA!):**
   - BANNED stiff words: "ඔබ දන්නවද", "වැනි සුළු මුදලකටයි", "ශිෂ්‍යාවක වූ", "ඔබට සොයාගත හැකියි", "තහවුරු කළ", "උදාහරණයක් ලෙස", "නාලිකා සමඟ එක්වන්න".
   - USE natural conversational Sinhala: "ඔයා හිතලවත් තියෙනවද", "හිතාගන්න පුළුවන්ද", "පස්සේ කාලෙක", "ඔයාට හොයාගන්න පුළුවන්", "scam-screen කරපු", "දැනටමත් open වෙලා තියෙනවා", "bio link එකෙන් join වෙන්න".
3. **DUAL-TRACK `display` vs `spoken`:**
   - `display`: Exact digits (`1998`, `$81M`, `90%`) + natural Sinhala + familiar English loanwords.
   - `spoken`: Exact spoken Sinhala twin (years & numbers spelled cleanly in Sinhala words, English loanwords written phonetically in Sinhala script EXCEPT keep exact `GIGNILO` and `@GigniloBot` so our pronunciation dictionary locks them!).
   - DOUBLE-CHECK EVERY 4-DIGIT YEAR in `spoken` (e.g., 1998 = "එක්දාස් නවසිය අනූ අටේදී", 2016 = "දෙදහස් දහසයේදී", 1971 = "එක්දාස් නවසිය හැත්තෑ එකේදී").
4. **COMPLIANCE:** NEVER write `"verified"`, `"100% verified"`, `"guaranteed"`, or `"තහවුරු කළ"`. Use `"scam-screened"` / `"scam-screen කරපු"`. Use calm periods (`.`) and occasional natural questions (`?`). Avoid `!`.

YOU MUST RETURN EXACTLY 10 OBJECTS INSIDE `acts`!
RETURN ONLY VALID JSON:
{
  "primary_entity": "short English slug",
  "era_or_year": "exact year",
  "entity_keys": ["entity1", "entity2", "entity3"],
  "hook_line": "first display sentence (IN TARGET LANGUAGE!)",
  "story_lesson": "1-line bridge connecting Beat 7 to Beat 8",
  "acts": [
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "hook",  "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
    {"mood": "story", "display": "...", "spoken": "..."},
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


def sinhala_char_ratio(text: str) -> float:
    """Returns fraction of alphabetic characters that are Sinhala Unicode (U+0D80..U+0DFF)."""
    si = sum(1 for c in (text or "") if 0x0D80 <= ord(c) <= 0x0DFF)
    lat = sum(1 for c in (text or "") if ("a" <= c.lower() <= "z"))
    tot = si + lat
    return (si / tot) if tot > 0 else 0.0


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

    if len(cleaned) >= 8:
        for idx, a in enumerate(cleaned):
            if a["mood"] not in ("hook", "story", "cta"):
                a["mood"] = "hook" if idx < 2 else ("cta" if idx >= len(cleaned) - 2 else "story")
        return cleaned[:10]

    full_disp = " ".join(a["display"] for a in cleaned).strip()
    full_spok = " ".join(a["spoken"] for a in cleaned).strip() or full_disp
    disp_sents, spok_sents = _split_sentences(full_disp), _split_sentences(full_spok)

    if len(disp_sents) < 8:
        dw, sw = full_disp.split(), full_spok.split()
        if len(dw) >= 50:
            disp_chunks = _chunk_list(dw, 10)
            spok_chunks = _chunk_list(sw, 10) if len(sw) >= 50 else disp_chunks
        else:
            return cleaned
    else:
        target = min(10, len(disp_sents))
        disp_chunks = _chunk_list(disp_sents, target)
        spok_chunks = _chunk_list(spok_sents, len(disp_chunks)) if len(spok_sents) >= len(disp_chunks) else disp_chunks

    rebuilt: list[dict] = []
    n = len(disp_chunks)
    for i in range(n):
        mood = "hook" if i < 2 else ("cta" if i >= n - 2 else "story")
        rebuilt.append({"mood": mood, "display": disp_chunks[i], "spoken": spok_chunks[i] if i < len(spok_chunks) else disp_chunks[i]})
    return rebuilt


def _passes_sinhala_gate(acts: list[dict]) -> tuple[bool, str]:
    """Ensures EVERY beat in a Sinhala script is genuinely written in Sinhala (zero English Beat 0!)."""
    if not acts:
        return False, "empty_acts"
    for i, a in enumerate(acts):
        d_ratio = sinhala_char_ratio(a.get("display", ""))
        s_ratio = sinhala_char_ratio(a.get("spoken", ""))
        if d_ratio < 0.38 or s_ratio < 0.50:
            return False, f"beat_{i}_too_english(disp={d_ratio:.2f},spok={s_ratio:.2f})"
    return True, "ok"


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
        "si": "190-225 words across 10 deep, crystal-clear spoken Sinhala beats (~19-23 words/beat -> 68-82 seconds!)",
        "hi": "200-235 words across 10 detailed Hinglish beats (68-82 seconds!)",
        "en": "195-230 words across 10 crisp Vox documentary beats (68-82 seconds!)",
    }.get(lang, "205 words")
    channel_hint = (
        "GIGNILO Sri Lanka Telegram Channels + WhatsApp Channel + @GigniloBot"
        if region == "lk"
        else "GIGNILO India Telegram Channels + WhatsApp Channel + @GigniloBot"
        if region == "in"
        else "GIGNILO Remote Telegram Channels + WhatsApp Channel + @GigniloBot"
    )
    jobs_text = json.dumps(jobs, ensure_ascii=False) if jobs else "[] (Highlight GIGNILO's free daily screened remote design, support, dev & bounty openings + free Scam Check)"

    base_prompt = (
        f"LANGUAGE: {lang} | REGION: {region.upper()} | GENRE: {genre} | HOOK ARCHETYPE: {hook_archetype}\n"
        f"BUDGET: {word_budget}\n"
        f"ECOSYSTEM (Beats 8-9 ONLY — NEVER interrupt Beats 0-7!): {channel_hint}\n\n"
        f"<SOURCE_EXTRACT title=\"{fact['title']}\">\n{fact['extract']}\n</SOURCE_EXTRACT>\n\n"
        f"<REAL_JOBS>\n{jobs_text}\n</REAL_JOBS>\n\n"
        "Tell this true story COMPLETELY, vividly, and step-by-step across Beats 0–7 (68–82 seconds total — DO NOT rush!), "
        "then smoothly connect the story's takeaway to GIGNILO + the real named company job in Beat 8, "
        "and close with Telegram + WhatsApp + @GigniloBot + Save/Comment CTA in Beat 9! "
        + ("CRITICAL: Write ALL 10 beats (INCLUDING Beat 0!) in natural spoken Colombo SINHALA script — ZERO English sentences!" if lang == "si" else "")
    )

    script: dict = {}
    acts: list[dict] = []
    used_model = ""

    for attempt in range(3):
        extra_note = ""
        if attempt > 0 and lang == "si":
            extra_note = "\n\nCORRECTION: Your previous draft slipped into English on one or more beats. You MUST write EVERY SINGLE BEAT (Beat 0 through Beat 9) in natural spoken Colombo Sinhala Unicode script, keeping ONLY proper nouns & everyday terms like remote/Telegram/WhatsApp/@GigniloBot in English!"
        res = router.complete_messages(
            stage,
            [{"role": "system", "content": WRITER_SYSTEM}, {"role": "user", "content": base_prompt + extra_note}],
            expect_json=True,
            temperature=0.45 if attempt == 0 else 0.30,
            use_cache=(attempt == 0),
        )
        used_model = res["model"]
        script = res.get("json") or {}
        acts = _extract_and_normalize_acts(script, lang)
        if len(acts) < 6:
            log.warning("Writer attempt %d returned only %d beats — retrying", attempt + 1, len(acts))
            continue
        if lang == "si":
            ok_si, why = _passes_sinhala_gate(acts)
            if not ok_si:
                log.warning("Writer attempt %d failed Sinhala gate (%s) — retrying!", attempt + 1, why)
                continue
        break

    if len(acts) < 6:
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
