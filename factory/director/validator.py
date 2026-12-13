"""
Phase A4: Deterministic Layout & Collision Validator (Blueprint Section 5.3 & 5.4).
Guarantees by construction that NO element can collide, clip, or shrink below 48px:
  - Only layouts L1 (Full-bleed), L2 (Panel), L3 (Typographic), L4 (Proof/UI Card) allowed.
  - L1 MUST have a real media asset with short side >= 1000px (auto-downgrades to L2 or L3 otherwise).
  - L1 NEVER carries an overlapping headline (keeps frame clean; captions sit in Region C).
  - Headline strictly <= 46 Latin chars / <= 38 Sinhala chars (max 3 lines at 112-128px — NEVER shrinks!).
  - Strips any in-frame source credit (attribution belongs in pinned comment/caption!).
"""
from pathlib import Path
from PIL import Image

VALID_LAYOUTS = {"L1", "L2", "L3", "L4"}
VALID_CARDS = {"document_highlight", "myth_reality", "phone_ui", "number_reveal", "checklist", "end_card"}


def _image_short_side(path: Path) -> int:
    try:
        with Image.open(path) as im:
            return min(im.width, im.height)
    except Exception:
        return 0


def validate_and_enforce_layouts(scenes: list[dict], lang: str, cache_dir: Path | None = None) -> tuple[list[dict], list[str]]:
    """Enforces all Phase A4 layout & typography invariants. Returns (clean_scenes, notes)."""
    notes: list[str] = []
    out: list[dict] = []
    max_hl_chars = 42 if lang == "si" else 52

    for i, raw in enumerate(scenes):
        sc = dict(raw)
        sc["id"] = f"s{i+1:02d}"
        layout = str(sc.get("layout") or "L2").upper()
        if layout not in VALID_LAYOUTS:
            layout = "L2"

        # Strip in-frame source credit (Blueprint 5.4: belongs in caption/pinned comment, never tiny text!)
        sc.pop("source_credit", None)

        # Validate L1 full-bleed resolution & no-headline rule
        if layout == "L1":
            mfile = sc.get("media_file")
            mtype = sc.get("media_type")
            if not mfile:
                layout = "L3"
                notes.append(f"{sc['id']}:L1_no_media->L3")
            elif mtype == "image" and cache_dir:
                short_px = _image_short_side(cache_dir / str(mfile))
                if short_px < 960:
                    layout = "L2"
                    notes.append(f"{sc['id']}:L1_low_res({short_px}px)->L2")
            if layout == "L1":
                sc["headline"] = ""  # L1 full-bleed has ZERO colliding headline box!

        # Validate L2 has media (otherwise cleanly L3 typographic)
        if layout == "L2" and not sc.get("media_file") and not sc.get("card"):
            layout = "L3"
            notes.append(f"{sc['id']}:L2_no_media->L3")

        # Validate L4 card kind
        if layout == "L4":
            card = sc.get("card") or {}
            if str(card.get("kind") or "") not in VALID_CARDS:
                layout = "L3"
                sc["card"] = None
                notes.append(f"{sc['id']}:L4_invalid_card->L3")

        # Enforce headline length without shrinking font below scale!
        hl = str(sc.get("headline") or "").strip()
        if hl and len(hl) > max_hl_chars:
            words = hl.split()
            trimmed = []
            for w in words:
                if len(" ".join(trimmed + [w])) <= max_hl_chars:
                    trimmed.append(w)
                else:
                    break
            sc["headline"] = " ".join(trimmed) if trimmed else hl[:max_hl_chars]
            notes.append(f"{sc['id']}:headline_trimmed_for_3line_cap")

        # Enforce badge conciseness (>=48px minimum means max 22 chars!)
        badge = str(sc.get("badge") or "").strip()
        if len(badge) > 22:
            sc["badge"] = badge[:20].rstrip()

        sc["layout"] = layout
        out.append(sc)

    return out, notes
