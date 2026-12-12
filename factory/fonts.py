"""
V6 Bold-Verified Unicode Sinhala Font Loader.
Checks BOTH:
  1) True Unicode Sinhala cmap (U+0D85..U+0DC6) -> quarantines ASCII-hacked FM/DL fonts.
  2) OS/2 weight >= 600 -> quarantines thin/spindly handwriting fonts that look tiny & broken on mobile!
Built-in Google Fonts (Noto Sans Sinhala 800/900, Gemunu Libre 800, Abhaya Libre 800, Yaldevi 700)
remain the rock-solid primary display fonts so text is ALWAYS massive, sharp, and legible!
"""
import json
import logging
from pathlib import Path
import zipfile
from fontTools.ttLib import TTFont
from factory.storage import download_from_media_release

log = logging.getLogger("vf.fonts")

REQUIRED_SINHALA_CPS = {0x0D85, 0x0D9A, 0x0DAD, 0x0DB1, 0x0DB8, 0x0DCA, 0x0DCF, 0x0DD9}
BAD_STYLE_HINTS = ("hand", "script", "thin", "light", "ital", "cursive", "callig", "narrow", "cond")


def inspect_sinhala_font(font_path: Path) -> tuple[bool, int]:
    """Returns (is_valid_bold_unicode, weight_class)."""
    low = font_path.stem.lower()
    if any(k in low for k in BAD_STYLE_HINTS):
        return False, 0
    try:
        tt = TTFont(str(font_path), lazy=True)
        cmaps: set[int] = set()
        for table in tt["cmap"].tables:
            if table.isUnicode():
                cmaps.update(table.cmap.keys())
        weight = int(tt["OS/2"].usWeightClass) if "OS/2" in tt else 400
        tt.close()
        return REQUIRED_SINHALA_CPS.issubset(cmaps) and weight >= 600, weight
    except Exception:
        return False, 0


def sync_custom_sinhala_fonts(engine_dir: Path) -> list[dict]:
    custom_dir = engine_dir / "public" / "fonts" / "custom"
    custom_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = engine_dir / "src" / "fonts" / "customFonts.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    existing = list(custom_dir.rglob("*.ttf")) + list(custom_dir.rglob("*.otf"))
    if not existing:
        zip_tmp = custom_dir / "_sinhala_fonts.zip"
        if download_from_media_release("fonts", "sinhala_fonts.zip", zip_tmp):
            try:
                with zipfile.ZipFile(zip_tmp, "r") as zf:
                    for member in zf.infolist():
                        if not member.is_dir() and Path(member.filename).suffix.lower() in (".ttf", ".otf"):
                            (custom_dir / Path(member.filename).name).write_bytes(zf.read(member))
            except Exception as e:
                log.warning("Could not extract sinhala_fonts.zip: %s", e)
            finally:
                zip_tmp.unlink(missing_ok=True)

    registry: list[dict] = []
    skipped = 0
    for fp in sorted(list(custom_dir.rglob("*.ttf")) + list(custom_dir.rglob("*.otf"))):
        ok, wt = inspect_sinhala_font(fp)
        if ok:
            low = fp.stem.lower()
            mood = "editorial" if any(k in low for k in ("abhaya", "serif", "classic", "malithi")) else "impact"
            family = "BoldSi_" + "".join(ch if ch.isalnum() else "_" for ch in fp.stem)[:28]
            registry.append({
                "family": family,
                "label": fp.stem,
                "relPath": fp.relative_to(engine_dir / "public").as_posix(),
                "encoding": "unicode",
                "weight": wt,
                "mood": mood,
            })
        else:
            skipped += 1

    manifest_path.write_text(json.dumps({"count": len(registry), "fonts": registry}, indent=2), encoding="utf-8")
    log.info("V6 Bold Font Registry: %d verified bold Unicode Sinhala custom fonts (%d legacy/thin quarantined)", len(registry), skipped)
    return registry
