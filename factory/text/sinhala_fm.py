"""
Production Unicode Sinhala -> FM Legacy (FM-Abhaya / FM-Derana / FM-Bindumathi / Wijesekera) Transcoder.
Handles kombuwa pre-positioning, rakaranshaya, yansaya, repaya, al-lakuna, pillam, and mixed Latin runs.
"""
import re

# Base Unicode consonants -> FM Legacy ASCII code
CONSONANTS = {
    "ක": "l", "ඛ": "L", "ග": ".", "ඝ": ">", "ඞ": "Ù", "ඟ": "Õ",
    "ච": "p", "ඡ": "P", "ජ": "c", "JH": "C", "ඣ": "C", "ඤ": "[", "ඥ": "{", "ඦ": "×",
    "ට": "g", "ඨ": "G", "ඩ": "v", "ඪ": "V", "ණ": "K", "ඬ": "ඬ",
    "ත": ";", "ථ": ":", "ද": "o", "ධ": "O", "න": "k", "ඳ": "÷",
    "ප": "m", "ඵ": "M", "බ": "n", "භ": "N", "ම": "u", "ඹ": "U",
    "ය": "h", "ර": "r", "ල": ",", "ව": "j",
    "ශ": "Y", "ෂ": "I", "ස": "i", "හ": "y", "ළ": "<", "ෆ": "*",
}

# Independent vowels
VOWELS = {
    "අ": "w", "ආ": "wd", "ඇ": "we", "ඈ": "wE", "ඉ": "b", "ඊ": "B",
    "උ": "W", "ඌ": "W!", "ඍ": "RD", "එ": "t", "ඒ": "ta", "ඓ": "ft",
    "ඔ": "T", "ඕ": "TA", "ඖ": "T!",
}

# Consonants that take 'A' (upper) al-lakuna / ispilla variants in FM Abhaya/Wijesekera layout
UPPER_FLAG_CONSONANTS = set("ඛගඝචඡජඣටඨඩඪතථදධනපඵබභමයරලවශෂසහළෆ")


def _al_lakuna(cons: str) -> str:
    if cons in ("ක", "ත", "න", "භ", "ම", "ල", "ස", "හ", "ග", "ප", "බ", "ව", "ද"):
        return "a"
    return "A"


def unicode_sinhala_to_fm(text: str) -> str:
    """Converts a pure Sinhala Unicode run into FM-Abhaya/Derana/Bindumathi legacy glyph codes."""
    if not text:
        return ""
    s = text.replace("\u200d", "").replace("\u200c", "")
    # Repaya (ර් + consonant -> consonant + ¾)
    out: list[str] = []
    i = 0
    n = len(s)

    while i < n:
        ch = s[i]

        # Independent vowels
        if ch in VOWELS:
            out.append(VOWELS[ch])
            i += 1
            continue

        # Binduwa / Visargaya
        if ch == "ං":
            out.append("x")
            i += 1
            continue
        if ch == "ඃ":
            out.append("H")
            i += 1
            continue

        # Repaya detection: ර + ් + consonant
        has_repaya = False
        if ch == "ර" and i + 2 < n and s[i + 1] == "්" and s[i + 2] in CONSONANTS:
            has_repaya = True
            i += 2
            ch = s[i]

        if ch in CONSONANTS:
            base = CONSONANTS[ch]
            i += 1

            # Check for rakaranshaya (් + ර) or yansaya (් + ය)
            conjunct = ""
            if i + 1 < n and s[i] == "්" and s[i + 1] == "ර":
                conjunct = "`"
                i += 2
            elif i + 1 < n and s[i] == "්" and s[i + 1] == "ය":
                conjunct = "H"
                i += 2

            # Check trailing vowel sign / al-lakuna
            sign = s[i] if i < n else ""
            if sign == "්":
                i += 1
                out.append(base + conjunct + _al_lakuna(ch))
            elif sign == "ා":
                i += 1
                out.append(base + conjunct + "d")
            elif sign == "ැ":
                i += 1
                out.append(base + conjunct + "e")
            elif sign == "ෑ":
                i += 1
                out.append(base + conjunct + "E")
            elif sign == "ි":
                i += 1
                out.append(base + conjunct + "s")
            elif sign == "ී":
                i += 1
                out.append(base + conjunct + "S")
            elif sign == "ු":
                i += 1
                out.append(base + conjunct + "q")
            elif sign == "ූ":
                i += 1
                out.append(base + conjunct + "Q")
            elif sign == "ෘ":
                i += 1
                out.append(base + conjunct + "D")
            elif sign == "ෙ":
                i += 1
                out.append("f" + base + conjunct)
            elif sign == "ේ":
                i += 1
                out.append("f" + base + conjunct + _al_lakuna(ch))
            elif sign == "ෛ":
                i += 1
                out.append("ff" + base + conjunct)
            elif sign == "ො":
                i += 1
                out.append("f" + base + conjunct + "d")
            elif sign == "ෝ":
                i += 1
                out.append("f" + base + conjunct + "da")
            elif sign == "ෞ":
                i += 1
                out.append("f" + base + conjunct + "!")
            elif sign == "ෟ":
                i += 1
                out.append(base + conjunct + "!")
            else:
                out.append(base + conjunct)

            if has_repaya:
                out.append("¾")
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def split_sinhala_runs(text: str) -> list[dict]:
    """Splits mixed Sinhala + English text into runs so Latin words stay in Inter while Sinhala uses FM/Unicode fonts."""
    parts = re.split(r"([\u0D80-\u0DFF\u200D\u200C]+)", text or "")
    runs = []
    for p in parts:
        if not p:
            continue
        is_si = any(0x0D80 <= ord(c) <= 0x0DFF for c in p)
        runs.append({"text": p, "is_sinhala": is_si, "fm": unicode_sinhala_to_fm(p) if is_si else p})
    return runs
