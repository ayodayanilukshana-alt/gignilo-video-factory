import argparse
import datetime
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
from dotenv import load_dotenv

from factory.audio.align import align_dual_track_tokens
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_voice
from factory.llm import RelayRouter
from factory.qc.ffcheck import check_font_coverage, check_rendered_mp4
from factory.qc.vision import run_vision_qc
from factory.storage import upload_to_media_release
from factory.turso import TursoDB

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("vf.cli")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
ENGINE = ROOT / "engine"


def cmd_init_db(db: TursoDB) -> None:
    if not db.enabled:
        raise RuntimeError("TURSO_URL and TURSO_TOKEN must be set!")
    n = db.apply_sql_file(ROOT / "cloud" / "003_video_factory.sql")
    slots = db.execute("SELECT slot_key, local_time, lang FROM vf_slots ORDER BY local_time")
    routes = db.execute("SELECT COUNT(*) AS c FROM vf_model_routes")
    styles = db.execute("SELECT id, name, status FROM reference_styles")
    print(f"✅ Migration 003 applied ({n} statements)")
    print(f"   Slots: {len(slots)} | Model Routes: {routes[0]['c']} | Styles: {len(styles)}")


def cmd_pron_lab(db: TursoDB) -> None:
    """Phase 1 Pronunciation Lab: generates short brand-pronunciation WAVs for EN, HI, and SI."""
    lab_dir = OUT / "pron_lab"
    lab_dir.mkdir(parents=True, exist_ok=True)
    samples = {
        "en": "GIGNILO screens remote jobs daily. Start @GigniloBot on Telegram for free alerts.",
        "hi": "GIGNILO roz remote jobs screen karta hai. Free alerts ke liye Telegram par @GigniloBot start karein.",
        "si": "GIGNILO දිනපතා remote jobs screen කරලා දෙනවා. නොමිලේ alerts ගන්න Telegram එකේ @GigniloBot start කරන්න.",
    }
    tag = "pron-lab"
    for lang, txt in samples.items():
        wav = lab_dir / f"pron_{lang}.wav"
        res = synthesize_voice(txt, lang, wav, db=db)
        up = upload_to_media_release(wav, tag=tag, asset_name=wav.name)
        print(f"🎙  [{lang.upper()}] engine={res['engine']} voice={res['voice']} spoken='{res['tts_text']}' uploaded={up['uploaded']}")


def cmd_smoke_render(db: TursoDB, lang: str = "en", fps: int = 30) -> None:
    """Phase 1 End-to-End Smoke Render: TTS -> Align -> Glyph Gate -> Remotion -> FFmpeg -14 LUFS -> Vision QC -> Release Upload."""
    work = OUT / f"smoke_{lang}"
    work.mkdir(parents=True, exist_ok=True)

    # Fetch Style DNA #1 from Turso (or built-in fallback)
    dna_row = None
    if db.enabled:
        rows = db.execute("SELECT id, name, dna_json FROM reference_styles WHERE status = 'ready' ORDER BY id ASC LIMIT 1")
        dna_row = rows[0] if rows else None

    dna = json.loads(dna_row["dna_json"]) if dna_row else json.loads((ENGINE / "src" / "default_dna.json").read_text(encoding="utf-8"))

    # Load Phase 1 hand-crafted sample storyboard for this language
    sample_path = ROOT / "factory" / "samples" / f"phase1_{lang}.json"
    sample = json.loads(sample_path.read_text(encoding="utf-8"))

    # 1. Glyph coverage check (deterministic, BEFORE spending render minutes!)
    all_texts = [sample["hook"], sample["footer"]]
    for sc in sample["scenes"]:
        for k in ("kicker", "headline", "highlight", "subtext", "stat_value", "stat_label", "job_title", "company", "pay"):
            if sc.get(k):
                all_texts.append(str(sc[k]))
    fonts_dir = ENGINE / "public" / "fonts"
    font_files = list(fonts_dir.glob("*.ttf")) + list(fonts_dir.glob("*.otf"))
    glyph_issues = check_font_coverage(all_texts, font_files)
    if glyph_issues:
        raise RuntimeError(f"Glyph gate FAILED: {glyph_issues}")
    log.info("Glyph gate PASSED (%d strings checked)", len(all_texts))

    # 2. Voice synthesis (Gemini TTS -> edge-tts fallback)
    voice_wav = work / "voice.wav"
    tts_res = synthesize_voice(sample["spoken_script"], lang, voice_wav, db=db)
    log.info("TTS OK: engine=%s voice=%s", tts_res["engine"], tts_res["voice"])

    # 3. Word alignment
    tokens = [{"disp": w, "beat_id": "b1"} for w in sample["display_script"].split()]
    align_res = align_dual_track_tokens(tokens, voice_wav, tts_res.get("boundaries"))
    dur_s = align_res["duration_s"]
    log.info("Alignment OK: rung=%d duration=%.2fs words=%d", align_res["rung"], dur_s, len(align_res["words"]))

    # Scale scene durations cleanly to match real voiceover duration + 1.2s tail
    target_dur = round(dur_s + 1.2, 2)
    raw_sum = sum(float(s["duration_s"]) for s in sample["scenes"])
    ratio = target_dur / max(1.0, raw_sum)
    scaled_scenes = []
    for s in sample["scenes"]:
        sc2 = dict(s)
        sc2["duration_s"] = round(float(s["duration_s"]) * ratio, 2)
        scaled_scenes.append(sc2)

    props = {
        "lang": lang,
        "regionCode": {"si": "LK", "hi": "IN", "en": "GLOBAL"}.get(lang, "GLOBAL"),
        "fps": fps,
        "totalDurationSec": target_dur,
        "footer": sample["footer"],
        "dna": dna,
        "scenes": scaled_scenes,
        "words": align_res["words"],
    }
    props_path = work / "props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Remotion silent video render
    silent_mp4 = work / "silent.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    cmd = [
        npx, "remotion", "render", "src/index.ts", "Factory", str(silent_mp4),
        f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted",
    ]
    log.info("Rendering Remotion composition (%dfps, %.1fs)...", fps, target_dur)
    subprocess.run(cmd, cwd=str(ENGINE), check=True, shell=(sys.platform == "win32"))

    # 5. FFmpeg audio mix + sidechain ducking + 2-pass -14 LUFS + mux
    final_mp4 = work / f"gignilo_p1_{lang}.mp4"
    mix_info = mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp")
    log.info("Audio mix & mux OK: %s", mix_info)

    # 6. Deterministic FFprobe QC
    ff_qc = check_rendered_mp4(final_mp4, min_dur=10.0, max_dur=90.0)
    log.info("FFprobe QC: %s", ff_qc)
    if not ff_qc["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff_qc['defects']}")

    # 7. Vision QC (nemotron-3.5-super-vl x0.001!)
    qc_score = 90
    if os.getenv("RELAY_API_KEY") or os.getenv("RELAY_KEY"):
        router = RelayRouter(db)
        vqc = run_vision_qc(router, final_mp4, lang, work)
        qc_score = vqc["score"]
        log.info("Vision QC (%s): score=%d report=%s", vqc["model"], qc_score, json.dumps(vqc["report"])[:240])
    else:
        log.info("RELAY_KEY not set — skipped Vision QC")

    # 8. Upload MP4 to private gignilo-media Releases
    tag = f"v-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}"
    up = upload_to_media_release(final_mp4, tag=tag, asset_name=final_mp4.name)
    print(f"✅ PHASE 1 SMOKE RENDER COMPLETE: {final_mp4.name} | {ff_qc['duration_s']}s | QC={qc_score} | Release={up.get('uploaded')}")


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="GIGNILO Auto-Video Factory CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init-db")
    sub.add_parser("pron-lab")
    p_smoke = sub.add_parser("smoke-render")
    p_smoke.add_argument("--lang", choices=["en", "si", "hi"], default="en")
    p_smoke.add_argument("--fps", type=int, default=30)

    args = parser.parse_args()
    db = TursoDB()
    if args.cmd == "init-db":
        cmd_init_db(db)
    elif args.cmd == "pron-lab":
        cmd_pron_lab(db)
    elif args.cmd == "smoke-render":
        cmd_smoke_render(db, lang=args.lang, fps=args.fps)


if __name__ == "__main__":
    main()
