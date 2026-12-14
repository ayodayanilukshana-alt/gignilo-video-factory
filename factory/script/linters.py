"""
V23 Pre-TTS Automated Script Linters (`factory/script/linters.py`).
  1) Duration Budget Gate: 46s–86s so stories have real room to connect smoothly without rushing OR clipping at 90s!
  2) Natural Spoken Language Gate:
     - si: Allows natural everyday Sri Lankan Singlish loanwords (remote jobs, video editing, graphic design,
       web development, Telegram, channels, bio link, skill, apply, 24/7) without forcing robotic pure Sinhala!
     - HARD-BLOCKS "Amu Sinhala" (awkward literal textbook Sinhala translations like දුරස්ථ රැකියා, නාලිකා, අඩවි, බයෝ සබැඳිය)!
     - hi: Devanagari spoken + authentic Roman Hinglish display.
     - en: Natural conversational English.
  3) Compliance & Banned Words Gate.
"""
import re
from factory.audio.align import spoken_syllable_weight

BANNED_COMPLIANCE_RE = re.compile(
    r"\b(100%\s*verified|verified|guaranteed|handpicked|direct\s+employer|earn\s+\$?\d+\s+easily)\b|"
    r"(තහවුරු\s*කළ|සහතික\s*කළ|100%\s*තහවුරු|100%\s*විශ්වාස|skill\s*ප්‍රශ්න|ස්කිල්\s*ප්‍රශ්න|ප්‍රශ්න\s*වලට\s*උත්තර|skill\s+questions?)",
    re.I,
)

BANNED_OPENERS_RE = re.compile(
    r"^(here\s+are|did\s+you\s+know|in\s+today'?s\s+video|check\s+out|top\s+\d|welcome\s+back|"
    r"ඔබ\s+දන්නවද|අද\s+අපි\s+කතා\s+කරන්නේ|kya\s+aap\s+jaante\s+hain)",
    re.I,
)

# HARD-BANNED robotic "Amu Sinhala" textbook translations that NO Sri Lankan uses in everyday speech!
AMU_SINHALA_BANNED = (
    "දුරස්ථ රැකියා",
    "වීඩියෝ සංස්කරණ",
    "ග්‍රැෆික් නිර්මාණ",
    "වෙබ් සංවර්ධන",
    "නිදහස් වැඩ",
    "ත්‍යාග වැඩ",
    "බයෝ සබැඳිය",
    "සබැඳියෙන්",
    "වංචා පරීක්ෂා කළ",
    "සෙනඟ පිරුණු අඩවි",
    "වෙබ් අඩවි වල",
    "නාලිකා වලින්",
    "නාලිකා සමඟ",
    "අයදුම් කරන්න",
    "මුදල් ගෙවන්න",
    "වැටුප් ලැබෙන",
    "පුරසාරම් දොඩ",
    "වැනි සුළු මුදලකටයි",
    "ශිෂ්‍යාවක වූ",
    "ඔබට සොයාගත හැකියි",
    "කරනු ලැබේ",
    "වන්නේය",
)

HINGLISH_MARKERS = {
    "hai", "hain", "tha", "thi", "the", "ka", "ki", "ke", "ko", "mein", "par", "se", "aur",
    "ya", "nahi", "kar", "karo", "karta", "karti", "kaise", "kyu", "kyun", "kya", "aap", "apna",
    "ek", "bhi", "pehle", "baad", "agar", "toh", "lekin", "matlab", "roz", "paisa", "paise", "ghar",
}

SYLLABLES_PER_SEC = {"si": 9.2, "hi": 8.4, "en": 7.6}


def script_char_ratios(text: str) -> dict[str, float]:
    si = sum(1 for c in (text or "") if 0x0D80 <= ord(c) <= 0x0DFF)
    dev = sum(1 for c in (text or "") if 0x0900 <= ord(c) <= 0x097F)
    lat = sum(1 for c in (text or "") if ("a" <= c.lower() <= "z"))
    tot = max(1, si + dev + lat)
    return {"si": si / tot, "dev": dev / tot, "lat": lat / tot}


def estimate_spoken_seconds(acts: list[dict], lang: str) -> float:
    sps = SYLLABLES_PER_SEC.get(lang, 7.6)
    tot_syl = 0.0
    for a in acts:
        toks = [w for w in str(a.get("spoken") or a.get("display") or "").split() if w]
        tot_syl += sum(spoken_syllable_weight(w) for w in toks) + 1.4
    return round((tot_syl / sps) + max(0, len(acts) - 1) * 0.15 + 0.55, 2)


def lint_script(script: dict, lang: str, *, min_sec: float = 42.0, max_sec: float = 86.0) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    acts = script.get("acts") or []

    if len(acts) < 4:
        return {"ok": False, "errors": [f"too_few_beats:{len(acts)}"], "warnings": [], "est_sec": 0.0}

    est_sec = estimate_spoken_seconds(acts, lang)
    if est_sec > max_sec:
        errors.append(f"duration_over_budget:{est_sec:.1f}s>{max_sec:.0f}s")
    elif est_sec < min_sec:
        errors.append(f"duration_under_budget:{est_sec:.1f}s<{min_sec:.0f}s")

    hook_disp = str(acts[0].get("display") or "").strip()
    if BANNED_OPENERS_RE.search(hook_disp):
        errors.append("banned_hook_opener")
    if len(hook_disp.split()) > 24:
        warnings.append(f"hook_wordy:{len(hook_disp.split())}_words")

    all_disp = " ".join(str(a.get("display") or "") for a in acts)
    all_spok = " ".join(str(a.get("spoken") or "") for a in acts)

    for m in BANNED_COMPLIANCE_RE.finditer(all_disp + " " + all_spok):
        errors.append(f"banned_compliance_term:{m.group(0)}")

    if lang == "si":
        # Overall script must clearly be Sinhala, while allowing rich everyday English loanwords!
        overall_dr = script_char_ratios(all_disp)
        if overall_dr["si"] < 0.42:
            errors.append(f"si_overall_too_low:{overall_dr['si']:.2f}")

    for i, a in enumerate(acts):
        d = str(a.get("display") or "").strip()
        s = str(a.get("spoken") or "").strip()
        dr = script_char_ratios(d)
        sr = script_char_ratios(s)

        if lang == "si":
            # Relaxed per-beat threshold so Beat 4-5 with natural English tech/job words NEVER gets rejected!
            if dr["si"] < 0.18 or sr["si"] < 0.20:
                errors.append(f"si_purity_fail:beat_{i}(disp={dr['si']:.2f},spok={sr['si']:.2f})")
            for bad_si in AMU_SINHALA_BANNED:
                if bad_si in d or bad_si in s:
                    errors.append(f"amu_sinhala_word:beat_{i}:{bad_si}")
        elif lang == "hi":
            if sr["dev"] < 0.35:
                errors.append(f"hi_spoken_not_devanagari:beat_{i}(dev={sr['dev']:.2f})")
            toks = {re.sub(r"[^a-z]", "", w.lower()) for w in d.split()}
            hits = toks & HINGLISH_MARKERS
            if len(hits) < 2:
                errors.append(f"hi_display_looks_pure_english:beat_{i}")
        elif lang == "en":
            if dr["lat"] < 0.88:
                errors.append(f"en_purity_fail:beat_{i}(lat={dr['lat']:.2f})")

    if not str(script.get("promise_ledger") or "").strip():
        warnings.append("missing_promise_ledger")

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "est_sec": est_sec}
