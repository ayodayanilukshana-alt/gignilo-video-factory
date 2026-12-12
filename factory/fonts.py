"""
Bulletproof Unicode-Verified Sinhala Font Auto-Loader.
Uses fontTools to inspect every .ttf/.otf file's Unicode `cmap` table:
  - True Unicode Sinhala fonts (containing U+0D85..U+0DC6) are registered automatically & sorted by mood.
  - Legacy ASCII-remapped FM/DL fonts (which turn English words & '08:00' into Sinhala gibberish!)
    are automatically quarantined so ZERO text corruption can EVER happen!
"""
import json
import logging
from pathlib import Path
import zipfile
from fontTools.ttLib import TTFont
from factory.storage import download_from_media_release

log = logging.getLogger("vf.fonts")

IMPACT_HINTS = ("gemunu", "bold", "black", "heavy", "display", "poster", "bhashita", "arjun", "derana", "bindu")
EDITORIAL_HINTS = ("abhaya", "serif", "iskoola", "book", "classic", "malithi", "kandy", "samantha")
BRUSH_HINTS = ("brush", "hand", "script", "art", "style", "ganganee", "sandhya", "emanee")

REQUIRED_SINHALA_CPS = {0x0D85, 0x0D9A, 0x0DAD, 0x0DB1, 0x0DB8, 0x0DCA, 0x0DCF, 0x0DD9}


def has_true_unicode_sinhala(font_path: Path) -> bool:
    """Returns True ONLY if the TTF/OTF genuinely maps standard Unicode Sinhala codepoints."""
    try:
        tt = TTFont(str(font_path), lazy=True)
        cmaps: set[int] = set()
        for table in tt["cmap"].tables:
            if table.isUnicode():
                cmaps.update(table.cmap.keys())
        tt.close()
        return REQUIRED_SINHALA_CPS.issubset(cmaps)
    except Exception:
        return False


def classify_unicode_font(path: Path) -> dict:
    stem = path.stem
    low = stem.lower()
    if any(k in low for k in BRUSH_HINTS):
        mood = "brush"
    elif any(k in low for k in IMPACT_HINTS):
        mood = "impact"
    elif any(k in low for k in EDITORIAL_HINTS):
        mood = "editorial"
    else:
        mood = "modern"
    family = "UniSi_" + "".join(ch if ch.isalnum() else "_" for ch in stem)[:30]
    return {"family": family, "label": stem, "file": path.name, "relPath": "", "encoding": "unicode", "mood": mood}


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
                        if member.is_dir():
                            continue
                        if Path(member.filename).suffix.lower() in (".ttf", ".otf"):
                            dest = custom_dir / Path(member.filename).name
                            dest.write_bytes(zf.read(member))
            except Exception as e:
                log.warning("Could not extract sinhala_fonts.zip: %s", e)
            finally:
                zip_tmp.unlink(missing_ok=True)

    font_files = sorted(list(custom_dir.rglob("*.ttf")) + list(custom_dir.rglob("*.otf")))
    registry: list[dict] = []
    skipped_legacy = 0

    for fp in font_files:
        if has_true_unicode_sinhala(fp):
            entry = classify_unicode_font(fp)
            entry["relPath"] = fp.relative_to(engine_dir / "public").as_posix()
            registry.append(entry)
        else:
            skipped_legacy += 1

    manifest_path.write_text(json.dumps({"count": len(registry), "fonts": registry}, indent=2), encoding="utf-8")
    log.info(
        "Font Registry synced: %d verified Unicode Sinhala custom fonts active (%d legacy ASCII-hacked fonts quarantined safely)",
        len(registry),
        skipped_legacy,
    )
    return registry
