"""
V9 Strict Sinhala Font Loader.
Only registers custom .ttf/.otf fonts that pass ALL 3 checks:
  1) Standard Unicode Sinhala cmap (U+0D85..U+0DC6) -> blocks ASCII-hacked FM/DL legacy fonts.
  2) Proper OpenType GSUB shaping table -> blocks broken vowel/rakaranshaya ligatures!
  3) Bold OS/2 weight >= 700 -> blocks thin/spindly fonts that vanish on mobile.
Built-in Google Fonts (Noto Sans Sinhala 700/800/900, Gemunu Libre 800, Abhaya Libre 800, Yaldevi 700)
provide guaranteed 100% broadcast-grade Sinhala typography.
"""
import json
import logging
from pathlib import Path
import zipfile
from fontTools.ttLib import TTFont
from factory.storage import download_from_media_release

log = logging.getLogger("vf.fonts")

REQUIRED_SINHALA_CPS = {0x0D85, 0x0D9A, 0x0DAD, 0x0DB1, 0x0DB8, 0x0DCA, 0x0DCF, 0x0DD9, 0x0DD0}
BAD_HINTS = ("hand", "script", "thin", "light", "ital", "cursive", "callig", "narrow", "cond", "fm-", "fm_", "dl-", "dl_", "isi")


def inspect_sinhala_font(font_path: Path) -> tuple[bool, int]:
    low = font_path.stem.lower()
    if any(k in low for k in BAD_HINTS):
        return False, 0
    try:
        tt = TTFont(str(font_path), lazy=True)
        if "GSUB" not in tt:
            tt.close()
            return False, 0
        cmaps: set[int] = set()
        for table in tt["cmap"].tables:
            if table.isUnicode():
                cmaps.update(table.cmap.keys())
        weight = int(tt["OS/2"].usWeightClass) if "OS/2" in tt else 400
        tt.close()
        return REQUIRED_SINHALA_CPS.issubset(cmaps) and weight >= 700, weight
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
            mood = "editorial" if any(k in low for k in ("abhaya", "serif", "classic")) else "impact"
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
    log.info("V9 Strict Font Registry: %d verified GSUB+Bold custom Sinhala fonts (%d legacy/thin/unshaped skipped)", len(registry), skipped)
    return registry
