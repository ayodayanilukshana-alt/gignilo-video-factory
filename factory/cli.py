import argparse
import datetime
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import time
from dotenv import load_dotenv

from factory.audio.align import align_dual_track_tokens
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_voice
from factory.llm import RelayRouter
from factory.media import populate_scene_media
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
    lab_dir = OUT / "pron_lab"
    lab_dir.mkdir(parents=True, exist_ok=True)
    tests = [
        ("pron_en.wav", "en", "Charon", "GIGNILO is a free scam-screened Telegram job network. Join our channels or start @GigniloBot."),
        ("pron_hi.wav", "hi", "Puck", "GIGNILO ek free Telegram job network hai. Bio link se channels join karo aur @GigniloBot start karo."),
        ("pron_si_sulafat.wav", "si", "Sulafat", "GIGNILO කියන්නේ නොමිලේ scam-screen කරපු remote jobs දෙන Telegram network එකක්. Bio link එකෙන් channels join වෙලා @GigniloBot start කරන්න."),
    ]
    tag = "pron-lab"
    for idx, (fname, lang, v_ovr, txt) in enumerate(tests):
        if idx > 0:
            time.sleep(3.0)
        wav = lab_dir / fname
        res = synthesize_voice(txt, lang, wav, db=db, voice_override=v_ovr)
        up = upload_to_media_release(wav, tag=tag, asset_name=fname)
        print(f"🎙  [{fname}] engine={res['engine']} voice={res['voice']} uploaded={up['uploaded']}")


def cmd_smoke_render(db: TursoDB, lang: str = "si", fps: int = 30) -> None:
    """Phase 1.6 High-Velocity (<60s) Hybrid B-Roll + Editorial Motion Render."""
    work = OUT / f"smoke_{lang}"
    work.mkdir(parents=True, exist_ok=True)

    dna_row = None
    if db.enabled:
        rows = db.execute("SELECT id, name, dna_json FROM reference_styles WHERE status = 'ready' ORDER BY id ASC LIMIT 1")
        dna_row = rows[0] if rows else None

    dna = json.loads(dna_row["dna_json"]) if dna_row else json.loads((ENGINE / "src" / "default_dna.json").read_text(encoding="utf-8"))
    sample_path = ROOT / "factory" / "samples" / f"phase1_{lang}.json"
    sample = json.loads(sample_path.read_text(encoding="utf-8"))

    # 1. Glyph gate
    all_texts = [sample["hook"], sample["footer"]]
    for sc in sample["scenes"]:
        for k in ("kicker", "headline", "highlight", "subtext", "stat_value", "stat_label", "job_title", "company", "pay"):
            if sc.get(k):
                all_texts.append(str(sc[k]))
    font_files = list((ENGINE / "public" / "fonts").glob("*.ttf")) + list((ENGINE / "public" / "fonts").glob("*.otf"))
    glyph_issues = check_font_coverage(all_texts, font_files)
    if glyph_issues:
        raise RuntimeError(f"Glyph gate FAILED: {glyph_issues}")
    log.info("Glyph gate PASSED (%d strings checked)", len(all_texts))

    # 2. Fetch topic-matched real B-Roll clips / documentary photos into engine/public/cache/
    scenes_with_media = populate_scene_media(sample["scenes"], ENGINE / "public" / "cache")

    # 3. Energetic fast-paced voice synthesis (silence trimmed + natural tempo boost!)
    voice_wav = work / "voice.wav"
    tts_res = synthesize_voice(sample["spoken_script"], lang, voice_wav, db=db)
    log.info("TTS OK: engine=%s voice=%s", tts_res["engine"], tts_res["voice"])

    # 4. Word alignment
    tokens = [{"disp": w, "beat_id": "b1"} for w in sample["display_script"].split()]
    align_res = align_dual_track_tokens(tokens, voice_wav, tts_res.get("boundaries"))
    dur_s = align_res["duration_s"]
    log.info("Alignment OK: rung=%d voice_duration=%.2fs words=%d", align_res["rung"], dur_s, len(align_res["words"]))

    # Scale fast scenes to exact voice duration + 1.0s clean outro tail (strictly under 60s!)
    target_dur = round(dur_s + 1.0, 2)
    raw_sum = sum(float(s["duration_s"]) for s in scenes_with_media)
    ratio = target_dur / max(1.0, raw_sum)

    scaled_scenes = []
    cut_events: list[tuple[float, str]] = []
    cursor_s = 0.0
    for idx, s in enumerate(scenes_with_media):
        sc2 = dict(s)
        sc2["duration_s"] = round(float(s["duration_s"]) * ratio, 2)
        if idx > 0:
            # Punchy subtle SFX on every key visual hit
            if sc2["type"] in ("sticker-alert", "split-impact", "telegram-card", "channels-hub", "broll-stat"):
                cut_events.append((round(cursor_s, 2), "pop"))
            elif idx % 2 == 1:
                cut_events.append((round(cursor_s, 2), "whoosh"))
        cursor_s += sc2["duration_s"]
        scaled_scenes.append(sc2)

    props = {
        "lang": lang,
        "regionCode": {"si": "LK", "hi": "IN", "en": "GLOBAL"}.get(lang, "GLOBAL"),
        "fps": fps,
        "totalDurationSec": target_dur,
        "showBottomCaptions": False,  # Clean like video_2.mp4 — zero noisy bottom bar clutter!
        "footer": sample["footer"],
        "dna": dna,
        "scenes": scaled_scenes,
        "words": align_res["words"],
    }
    props_path = work / "props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5. Remotion render
    silent_mp4 = work / "silent.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    cmd = [
        npx, "remotion", "render", "src/index.ts", "Factory", str(silent_mp4),
        f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted",
    ]
    log.info("Rendering High-Velocity Hybrid Engine (%d fast cuts, %dfps, %.1fs)...", len(scaled_scenes), fps, target_dur)
    subprocess.run(cmd, cwd=str(ENGINE), check=True, shell=(sys.platform == "win32"))

    # 6. FFmpeg audio mix + ducking + cut SFX + -14 LUFS + mux
    final_mp4 = work / f"gignilo_p16_{lang}.mp4"
    mix_info = mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp", cut_events=cut_events)
    log.info("Audio mix & mux OK: %s", mix_info)

    # 7. Deterministic FFprobe QC
    ff_qc = check_rendered_mp4(final_mp4, min_dur=15.0, max_dur=75.0)
    log.info("FFprobe QC: %s", ff_qc)
    if not ff_qc["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff_qc['defects']}")

    # 8. Vision QC
    router = RelayRouter(db)
    vqc = run_vision_qc(router, final_mp4, lang, work)
    qc_score = vqc["score"]
    log.info("Vision QC (%s, status=%s): score=%d", vqc["model"], vqc.get("status"), qc_score)

    # 9. Upload MP4 + QC sheet to private gignilo-media Releases
    tag = f"v-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}"
    up = upload_to_media_release(final_mp4, tag=tag, asset_name=final_mp4.name)
    sheet = work / "qc_frames" / "contact_sheet.jpg"
    if sheet.exists():
        upload_to_media_release(sheet, tag=tag, asset_name=f"qc_p16_{lang}.jpg")
    print(
        f"✅ PHASE 1.6 PRO RENDER COMPLETE: {final_mp4.name} | {ff_qc['duration_s']}s | "
        f"Cuts={len(scaled_scenes)} | Voice={tts_res['engine']} ({tts_res['voice']}) | "
        f"QC={qc_score} ({vqc['model']}) | Release={up.get('uploaded')}"
    )


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="GIGNILO Auto-Video Factory CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init-db")
    sub.add_parser("pron-lab")
    p_smoke = sub.add_parser("smoke-render")
    p_smoke.add_argument("--lang", choices=["en", "si", "hi"], default="si")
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
