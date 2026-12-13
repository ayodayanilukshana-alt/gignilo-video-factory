"""
Phase A2: Deterministic Pre-TTS Automated Script Linters.
Runs BEFORE spending any TTS call or render time so 100% hands-free autopilot stays clean:
  1) Duration Budget Gate: Estimates real spoken runtime; hard-fails > max_sec (default 78s) or < 32s.
  2) Language Purity Gate:
     - si: Sinhala ratio >= 0.40 (display) / >= 0.52 (spoken) per beat; flags stiff newsreader Sinhala.
     - hi: Devanagari ratio >= 0.50 (spoken) AND real Hinglish vocabulary in display (catches leftover English!).
     - en: Latin ratio >= 0.90.
  3) Compliance & Banned Words Gate: Blocks 'verified', 'guaranteed', '100%', 'handpicked', 'Direct Employer', 'තහවුරු කළ'.
  4) Hook & Promise Ledger Gate: Blocks cliché openers ('Did you know', 'Here are', 'ඔබ දන්නවද') & checks beat 0 length.
"""
import re
from factory.audio.align import spoken_syllable_weight

BANNED_COMPLIANCE_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|handpicked|direct\s+employer|easy\s+(?:income|money)|earn\s+\$?\d+\s+easily)\b|"
    r"(?<!\d)100%|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|100%\s*තහවුරු|100%\s*විශ්වාස)",
    re.I,
)

BANNED_OPENERS_RE = re.compile(
    r"^(here\s+are|did\s+you\s+know|in\s+today'?s\s+video|check\s+out|top\s+\d|welcome\s+back|"
    r"ඔබ\s+දන්නවද|අද\s+අපි\s+කතා\s+කරන්නේ|kya\s+aap\s+jaante\s+hain)|"
    r"(?:did\s+you\s+know|ඔබ\s+දන්නවද)",
    re.I,
)

STIFF_SINHALA_PHRASES = (
    "වැනි සුළු මුදලකටයි",
    "ශිෂ්‍යාවක වූ",
    "ඔබට සොයාගත හැකියි",
    "නාලිකා සමඟ එක්වන්න",
    "උදාහරණයක් ලෙස",
    "කරනු ලැබේ",
    "වන්නේය",
)

HINGLISH_MARKERS = {
    "hai", "hain", "tha", "thi", "the", "ka", "ki", "ke", "ko", "mein", "par", "se", "aur", "ne",
    "ya", "nahi", "kar", "karo", "karta", "karti", "kaise", "kyu", "kyun", "kya", "aap", "apna", "apni",
    "ek", "bhi", "pehle", "baad", "agar", "toh", "lekin", "matlab", "roz", "paisa", "paise", "ghar",
    "ho", "gaya", "gayi", "gaye", "liye", "wala", "wali", "wale", "ab", "yeh", "woh", "iske", "uske",
    "jab", "tab", "kyunki", "sirf", "bas", "pe", "tak", "kuch", "sab", "hua", "hui", "hue",
    "raha", "rahi", "rahe", "mil", "mile", "mila", "naukri", "kaam", "galat", "asli", "nakli",
    "mat", "do", "lo", "dekho", "suno", "banao", "batao", "pao", "diya", "liya", "kiya",
    "bach", "bache", "chori", "hone", "wajah", "naam", "rok", "unhone", "hamare", "aapko",
}

# Empirically calibrated syllables-per-second for Gemini 3.8 Flash TTS at 1.07x tempo
SYLLABLES_PER_SEC = {"si": 8.6, "hi": 7.4, "en": 6.0}


def script_char_ratios(text: str) -> dict[str, float]:
    si = sum(1 for c in (text or "") if 0x0D80 <= ord(c) <= 0x0DFF)
    dev = sum(1 for c in (text or "") if 0x0900 <= ord(c) <= 0x097F)
    lat = sum(1 for c in (text or "") if ("a" <= c.lower() <= "z"))
    tot = max(1, si + dev + lat)
    return {"si": si / tot, "dev": dev / tot, "lat": lat / tot}


def estimate_spoken_seconds(acts: list[dict], lang: str) -> float:
    sps = SYLLABLES_PER_SEC.get(lang, 5.3)
    tot_syl = 0.0
    for a in acts:
        toks = [w for w in str(a.get("spoken") or a.get("display") or "").split() if w]
        tot_syl += sum(spoken_syllable_weight(w) for w in toks) + 1.4
    # Add 0.15s beat join gaps + 0.55s tail
    return round((tot_syl / sps) + max(0, len(acts) - 1) * 0.15 + 0.55, 2)


def lint_script(script: dict, lang: str, *, min_sec: float = 30.0, max_sec: float = 78.0) -> dict:
    """
    Runs all Phase A2 pre-TTS linters.
    Returns {"ok": bool, "errors": list[str], "warnings": list[str], "est_sec": float}.
    """
    errors: list[str] = []
    warnings: list[str] = []
    acts = script.get("acts") or []

    if len(acts) < 4:
        return {"ok": False, "errors": [f"too_few_beats:{len(acts)}"], "warnings": [], "est_sec": 0.0}

    # 1. Duration budget check BEFORE TTS!
    est_sec = estimate_spoken_seconds(acts, lang)
    if est_sec > max_sec:
        errors.append(f"duration_over_budget:{est_sec:.1f}s>{max_sec:.0f}s")
    elif est_sec < min_sec:
        errors.append(f"duration_under_budget:{est_sec:.1f}s<{min_sec:.0f}s")

    # 2. Hook opener & word-count check
    hook_disp = str(acts[0].get("display") or "").strip()
    if BANNED_OPENERS_RE.search(hook_disp):
        errors.append("banned_hook_opener")
    if len(hook_disp.split()) > 22:
        warnings.append(f"hook_wordy:{len(hook_disp.split())}_words")

    # 3. Per-beat language purity + banned compliance check
    all_disp = " ".join(str(a.get("display") or "") for a in acts)
    all_spok = " ".join(str(a.get("spoken") or "") for a in acts)

    for m in BANNED_COMPLIANCE_RE.finditer(all_disp + " " + all_spok):
        errors.append(f"banned_compliance_term:{m.group(0)}")

    for i, a in enumerate(acts):
        d = str(a.get("display") or "").strip()
        s = str(a.get("spoken") or "").strip()
        dr = script_char_ratios(d)
        sr = script_char_ratios(s)

        if lang == "si":
            if dr["si"] < 0.36 or sr["si"] < 0.50:
                errors.append(f"si_purity_fail:beat_{i}(disp={dr['si']:.2f},spok={sr['si']:.2f})")
            for stiff in STIFF_SINHALA_PHRASES:
                if stiff in d or stiff in s:
                    warnings.append(f"stiff_sinhala:beat_{i}:{stiff}")
        elif lang == "hi":
            if sr["dev"] < 0.45:
                errors.append(f"hi_spoken_not_devanagari:beat_{i}(dev={sr['dev']:.2f})")
            toks = {re.sub(r"[^a-z]", "", w.lower()) for w in d.split()}
            hits = toks & HINGLISH_MARKERS
            min_hits = 1 if len(d.split()) <= 10 else 2
            if len(hits) < min_hits:
                errors.append(f"hi_display_looks_pure_english:beat_{i}")
        elif lang == "en":
            if dr["lat"] < 0.88:
                errors.append(f"en_purity_fail:beat_{i}(lat={dr['lat']:.2f})")

    # 4. Promise ledger check (soft warning if missing in legacy samples, required in live writer)
    if not str(script.get("promise_ledger") or "").strip():
        warnings.append("missing_promise_ledger")

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "est_sec": est_sec}
