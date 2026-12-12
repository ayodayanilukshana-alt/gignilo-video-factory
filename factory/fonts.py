"""
100-Font Sinhala Auto-Loader & Mood Classifier.
Supports:
  1) Built-in Google Unicode Sinhala fonts (NotoSansSinhala, AbhayaLibre, GemunuLibre, Yaldevi, NotoSerifSinhala).
  2) User's private 100+ FM & Unicode Sinhala TTF/OTF pack uploaded as `sinhala_fonts.zip` to `gignilo-media` release `fonts`,
     OR dropped locally into `engine/public/fonts/custom/`.
Auto-generates `engine/src/fonts/customFonts.json` before every Remotion render!
"""
import json
import logging
from pathlib import Path
import zipfile
from factory.storage import download_from_media_release

log = logging.getLogger("vf.fonts")

IMPACT_HINTS = ("derana", "bindu", "basuru", "gemunu", "arjun", "bold", "black", "heavy", "display", "poster", "bhashita")
EDITORIAL_HINTS = ("abhaya", "malithi", "samantha", "serif", "iskoola", "book", "classic", "kandy", "anuradha")
BRUSH_HINTS = ("ganganee", "sandhya", "emanee", "rajantha", "brush", "hand", "script", "art", "style", "kalu")


def classify_font_file(path: Path) -> dict:
    stem = path.stem
    low = stem.lower()
    parent_low = path.parent.name.lower()

    is_fm = (
        parent_low == "fm"
        or low.startswith(("fm-", "fm_", "fm ", "dl-", "dl_", "isi-", "isi_", "kaputa", "wijesekera"))
    )
    encoding = "fm_legacy" if is_fm else "unicode"

    if any(k in low for k in BRUSH_HINTS):
        mood = "brush"
    elif any(k in low for k in IMPACT_HINTS):
        mood = "impact"
    elif any(k in low for k in EDITORIAL_HINTS):
        mood = "editorial"
    else:
        mood = "modern"

    family_name = "CustomSi_" + "".join(ch if ch.isalnum() else "_" for ch in stem)[:32]
    return {
        "family": family_name,
        "label": stem,
        "file": path.name,
        "relPath": "",  # populated relative to engine/public/
        "encoding": encoding,
        "mood": mood,
    }


def sync_custom_sinhala_fonts(engine_dir: Path) -> list[dict]:
    """Downloads optional `sinhala_fonts.zip` from private gignilo-media release `fonts` and builds customFonts.json."""
    custom_dir = engine_dir / "public" / "fonts" / "custom"
    custom_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = engine_dir / "src" / "fonts" / "customFonts.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    # Check if already present locally; if empty, try fetching private release `fonts/sinhala_fonts.zip`
    existing = list(custom_dir.rglob("*.ttf")) + list(custom_dir.rglob("*.otf"))
    if not existing:
        zip_tmp = custom_dir / "_sinhala_fonts.zip"
        if download_from_media_release("fonts", "sinhala_fonts.zip", zip_tmp):
            try:
                with zipfile.ZipFile(zip_tmp, "r") as zf:
                    for member in zf.infolist():
                        if member.is_dir():
                            continue
                        ext = Path(member.filename).suffix.lower()
                        if ext in (".ttf", ".otf"):
                            # Preserve fm/ or unicode/ subfolder hint if present
                            parts = [p for p in Path(member.filename).parts if p not in ("..", "", "/")]
                            sub = "fm" if any(p.lower() == "fm" for p in parts[:-1]) else "unicode"
                            dest = custom_dir / sub / Path(member.filename).name
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            dest.write_bytes(zf.read(member))
                log.info("Extracted custom Sinhala font pack from gignilo-media release `fonts`!")
            except Exception as e:
                log.warning("Could not extract sinhala_fonts.zip: %s", e)
            finally:
                zip_tmp.unlink(missing_ok=True)

    font_files = sorted(list(custom_dir.rglob("*.ttf")) + list(custom_dir.rglob("*.otf")))
    registry = []
    for fp in font_files[:120]:  # Support up to 120 custom Sinhala fonts!
        entry = classify_font_file(fp)
        entry["relPath"] = fp.relative_to(engine_dir / "public").as_posix()
        registry.append(entry)

    manifest_path.write_text(json.dumps({"count": len(registry), "fonts": registry}, indent=2), encoding="utf-8")
    log.info("Sinhala Font Registry synced: %d custom fonts (%d FM legacy, %d Unicode)",
             len(registry), sum(1 for r in registry if r["encoding"] == "fm_legacy"), sum(1 for r in registry if r["encoding"] == "unicode"))
    return registry
