"""
Phase A5: Typed Claim Cards & Semantic Safety Validator (Blueprint Section 5.6).
Rules:
  1) Free-form checkmarks/crosses (✓, ✗, ✕, ✅, ❌) are BANNED in headlines/subtext outside typed `myth_reality` cards.
  2) Inside `myth_reality` cards, raw place names + dollar amounts (e.g. "SRI LANKA • $20M" or "PHILIPPINES • $81M")
     are REJECTED so stolen money / countries can NEVER be accidentally stamped with a green ✓ or red ✗!
  3) `myth` MUST be a genuine misconception sentence (not a bare country/number), and `reality` MUST be the true claim.
"""
import re

CHECK_SYMBOLS_RE = re.compile(r"[✓✔✕✖✗✅❌]")
PLACE_AMOUNT_RE = re.compile(
    r"^\s*(?:sri\s+lanka|philippines|bangladesh|india|usa|united\s+states|uk|china|manila|colombo|new\s+york)"
    r"\s*[•\-–—:|]*\s*(?:\$\s?\d+[\d.,]*\s*[mkb]?)?\s*$",
    re.I,
)


def validate_scene_semantics(scenes: list[dict]) -> dict:
    """Validates every scene's visual semantics before rendering. Returns {"ok": bool, "defects": list[str]}."""
    defects: list[str] = []
    for sc in scenes:
        sid = sc.get("id", "?")
        card = sc.get("card") or {}
        ctype = str(card.get("kind") or "")

        # 1. No free-form check/cross symbols in headlines or badges outside typed myth_reality!
        for fld in ("headline", "subtext", "badge", "kicker"):
            val = str(sc.get(fld) or "")
            if CHECK_SYMBOLS_RE.search(val):
                defects.append(f"{sid}:freeform_check_symbol_in_{fld}")

        # 2. Strict myth_reality typed card check
        if ctype == "myth_reality":
            myth = str(card.get("myth") or "").strip()
            reality = str(card.get("reality") or "").strip()
            if not myth or not reality:
                defects.append(f"{sid}:empty_myth_or_reality")
            if PLACE_AMOUNT_RE.match(myth) or PLACE_AMOUNT_RE.match(reality):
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
        if card.get("kind") == "myth_reality":
            myth = str(card.get("myth") or "").strip()
            reality = str(card.get("reality") or "").strip()
            if (not myth or not reality or PLACE_AMOUNT_RE.match(myth) or PLACE_AMOUNT_RE.match(reality) or len(myth.split()) < 3):
                # Downgrade unsafe myth_reality card cleanly to a neutral document/quote proof card!
                sc["layout"] = "L3"
                sc["card"] = None
        out.append(sc)
    return out
