"""
Phase A5: Typed Claim Cards & Semantic Safety Validator (Blueprint Section 5.6).
Rules:
  1) Free-form checkmarks/crosses (✓, ✗, ✕, ✅, ❌) are BANNED in headlines/subtext/cards outside typed `myth_reality` cards.
  2) Inside `myth_reality` cards (or anywhere paired with ✓/✕), raw place names + dollar amounts
     (e.g. "SRI LANKA • $20M", "✓ SRI LANKA • $20M", or "PHILIPPINES • $81M")
     are REJECTED so stolen money / countries can NEVER be accidentally stamped with a green ✓ or red ✗!
  3) `myth` MUST be a genuine misconception sentence (not a bare country/number), and `reality` MUST be the true claim.
"""
import re

CHECK_SYMBOLS_RE = re.compile(r"[✓✔✕✖✗✅❌]")
PLACE_NAMES_RE = re.compile(
    r"\b(?:sri\s+lanka|philippines|bangladesh|india|usa|united\s+states|uk|china|manila|colombo|new\s+york|dhaka)\b",
    re.I,
)
MONEY_AMOUNT_RE = re.compile(r"\$\s?\d+[\d.,]*\s*[mkb]?\b", re.I)
PLACE_AMOUNT_RE = re.compile(
    r"^\s*[✓✔✕✖✗✅❌\s]*"
    r"(?:sri\s+lanka|philippines|bangladesh|india|usa|united\s+states|uk|china|manila|colombo|new\s+york|dhaka)"
    r"(?:\s*[•\-–—:|,/]*\s*(?:\$\s?\d+[\d.,]*\s*[mkb]?|stopped|stolen|lost|saved|halted))*\s*$",
    re.I,
)


def _is_unsafe_place_amount(text: str) -> bool:
    s = CHECK_SYMBOLS_RE.sub("", (text or "")).strip()
    if not s:
        return False
    if PLACE_AMOUNT_RE.match(s):
        return True
    if PLACE_NAMES_RE.search(s) and MONEY_AMOUNT_RE.search(s) and len(s.split()) <= 6:
        return True
    return False


def validate_scene_semantics(scenes: list[dict]) -> dict:
    """Validates every scene's visual semantics before rendering. Returns {"ok": bool, "defects": list[str]}."""
    defects: list[str] = []
    for sc in scenes:
        sid = sc.get("id", "?")
        card = sc.get("card") or {}
        ctype = str(card.get("kind") or "")

        # 1. No free-form check/cross symbols in headlines, badges, or card fields!
        for fld in ("headline", "subtext", "badge", "kicker"):
            val = str(sc.get(fld) or "")
            if CHECK_SYMBOLS_RE.search(val):
                defects.append(f"{sid}:freeform_check_symbol_in_{fld}")

        if isinstance(card, dict) and card:
            for cf in ("hero_label", "doc_excerpt", "doc_header", "msg_title", "msg_body", "myth", "reality", "cta_benefit"):
                cval = str(card.get(cf) or "")
                if CHECK_SYMBOLS_RE.search(cval):
                    defects.append(f"{sid}:freeform_check_symbol_in_card_{cf}")
            for it in (card.get("items") or []):
                if CHECK_SYMBOLS_RE.search(str(it)):
                    defects.append(f"{sid}:freeform_check_symbol_in_card_items")

        # 2. Strict myth_reality typed card check
        if ctype == "myth_reality":
            myth = str(card.get("myth") or "").strip()
            reality = str(card.get("reality") or "").strip()
            if not myth or not reality:
                defects.append(f"{sid}:empty_myth_or_reality")
            if _is_unsafe_place_amount(myth) or _is_unsafe_place_amount(reality):
                defects.append(f"{sid}:invalid_place_or_amount_in_myth_reality")
            if len(myth.split()) < 3 or len(reality.split()) < 3:
                defects.append(f"{sid}:myth_reality_too_terse_risks_ambiguity")

    return {"ok": len(defects) == 0, "defects": defects}


def sanitize_scene_semantics(scenes: list[dict]) -> list[dict]:
    """Automatically repairs/strips any semantic violation before render."""
    out: list[dict] = []
    for raw in scenes:
        sc = dict(raw)
        for fld in ("headline", "subtext", "badge", "kicker"):
            if sc.get(fld):
                sc[fld] = CHECK_SYMBOLS_RE.sub("", str(sc[fld])).strip()

        card = dict(sc.get("card") or {})
        if card:
            for cf in ("hero_label", "doc_excerpt", "doc_header", "msg_title", "msg_body", "myth", "reality", "cta_benefit"):
                if card.get(cf):
                    card[cf] = CHECK_SYMBOLS_RE.sub("", str(card[cf])).strip()
            if isinstance(card.get("items"), list):
                card["items"] = [CHECK_SYMBOLS_RE.sub("", str(it)).strip() for it in card["items"]]
            sc["card"] = card

        if card.get("kind") == "myth_reality":
            myth = str(card.get("myth") or "").strip()
            reality = str(card.get("reality") or "").strip()
            if (not myth or not reality or _is_unsafe_place_amount(myth) or _is_unsafe_place_amount(reality) or len(myth.split()) < 3):
                # Downgrade unsafe myth_reality card cleanly to a neutral document/quote proof card!
                sc["layout"] = "L3"
                sc["card"] = None
        out.append(sc)
    return out


def _strip_tsx_comments(code: str) -> str:
    """Strips JSX/TS comments so comments explaining rules never trigger false-positive semantic flags."""
    out = re.sub(r"/\*.*?\*/", " ", code or "", flags=re.S)
    out = re.sub(r"\{\s*/\*.*?\*/\s*\}", " ", out, flags=re.S)
    out = re.sub(r"(^|[^:])//[^\n]*", r"\1", out)
    return out


def validate_tsx_semantics(tsx_code: str) -> dict:
    """Validates generated ActiveEpisode.tsx against Studio Rules & Semantic Safety before render."""
    defects: list[str] = []
    raw = tsx_code or ""
    if "SafeCaptionBar" not in raw:
        defects.append("missing_SafeCaptionBar")
    if "export const ActiveEpisode" not in raw:
        defects.append("missing_ActiveEpisode_export")
    if "ActiveEpisodeProps" not in raw:
        defects.append("missing_ActiveEpisodeProps")

    cleaned = _strip_tsx_comments(raw)
    # Catch ✓ / ✕ ONLY when paired with country names or dollar amounts inside rendered string/JSX text!
    # Ignore standard UI icons like BrowserCard's {isOfficial ? "✓" : "✕"} or pure SVG tags without places/money.
    for line in cleaned.splitlines():
        if CHECK_SYMBOLS_RE.search(line) and (PLACE_NAMES_RE.search(line) or MONEY_AMOUNT_RE.search(line)):
            # Verify both appear inside quoted text or JSX text nodes (not variable names)
            str_lits = " ".join(re.findall(r'["\'`]([^"\'`]+)["\'`]|>([^<>{}]+)<', line) and [
                m[0] or m[1] for m in re.findall(r'["\'`]([^"\'`]+)["\'`]|>([^<>{}]+)<', line)
            ])
            if CHECK_SYMBOLS_RE.search(str_lits) and (PLACE_NAMES_RE.search(str_lits) or MONEY_AMOUNT_RE.search(str_lits)):
                defects.append(f"check_symbol_near_place_or_money:{line.strip()[:80]}")

    # Catch banned compliance terms in rendered string/JSX text literals
    text_chunks = " ".join(
        m[0] or m[1]
        for m in re.findall(r'["\'`]([^"\'`]+)["\'`]|>([^<>{}]+)<', cleaned)
    )
    if re.search(
        r"\b(100%\s*verified|verified|guaranteed|handpicked|direct\s+employer)\b|තහවුරු\s*කළ|සහතික\s*කළ",
        text_chunks,
        re.I,
    ):
        defects.append("banned_compliance_word_in_tsx")

    return {"ok": len(defects) == 0, "defects": defects}
