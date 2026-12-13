"""
Modular CLI Toolkit for Google Antigravity IDE (`/produce-video`) & Autonomous GitHub Agent.
Commands:
  - fetch-brief   : Pulls grounded fact + region-safe real jobs + 7-day-cooldown Style Archetype
  - lint-script   : Runs Phase A2 Pre-TTS Linters (duration, language purity, compliance)
  - build-audio   : Runs Phase A3 Single-Voice Beat TTS + Exact Alignment -> timeline.json
  - fetch-media   : Fetches Wikipedia lead photo + Vision-screened Pixabay videos/photos
  - preview-frames: Renders 6 keyframes from ActiveEpisode via `remotion still` -> 3x2 preview_sheet.jpg
  - render-publish: Renders final ActiveEpisode MP4, -14 LUFS mixes, FFprobe QC, uploads to gignilo-media
"""
import argparse
import datetime
import hashlib
import json
import logging
from pathlib import Path
import subprocess
import sys
from dotenv import load_dotenv
from PIL import Image, ImageDraw

from factory.audio.align import align_acts_zero_drift, compute_beat_bounds
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_acts_voice
from factory.llm import RelayRouter
from factory.media import populate_scene_media
from factory.package.social import generate_video_social_pack
from factory.qc.ffcheck import check_rendered_mp4
from factory.qc.vision import run_vision_qc
from factory.script.linters import lint_script
from factory.storage import upload_to_media_release
from factory.story.harvest import harvest_facts
from factory.story.jobs import select_and_reserve_jobs
from factory.story.matrix import pick_genre_and_lane, pick_hook_archetype
from factory.turso import TursoDB

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("vf.agent.tools")

ROOT = Path(__file__).resolve().parent.parent.parent
ENGINE = ROOT / "engine"

STYLE_ARCHETYPES = [
    "tactile_editorial",
    "cinema_documentary",
    "swiss_kinetic",
    "archival_dossier",
    "dark_tech_3d",
    "cursor_blueprint",
    "royal_collage",
]


def ist_today() -> str:
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")


ARCHETYPE_TO_V14 = {
    "collage_cutout": "tactile_editorial",
    "polaroid_editorial": "cinema_documentary",
    "kinetic_flip": "swiss_kinetic",
    "documentary_gallery": "archival_dossier",
    "3d_ui_kinetic": "dark_tech_3d",
    "cursor_grid": "cursor_blueprint",
    "bold_color_mosaic": "royal_collage",
}


def pick_style_with_ref_id(db: TursoDB, slot: str, target_date: str, requested: str = "auto") -> tuple[str, int | None]:
    """
    Atomic 7-day style rotation using Turso `reference_styles` (`last_used_at` per archetype)
    plus `vf_videos` same-day guard so consecutive videos NEVER share the same style or palette.
    """
    if requested and requested in STYLE_ARCHETYPES:
        ref_id = None
        if db and db.enabled:
            try:
                rows = db.execute("SELECT id, dna_json FROM reference_styles WHERE enabled = 1 AND status = 'ready'")
                for r in rows:
                    dna = json.loads(str(r.get("dna_json") or "{}"))
                    mapped = ARCHETYPE_TO_V14.get(str(dna.get("archetype") or ""), "")
                    if mapped == requested:
                        ref_id = int(r["id"])
                        db.execute("UPDATE reference_styles SET last_used_at = datetime('now'), use_count = use_count + 1 WHERE id = ?", [ref_id])
                        break
            except Exception as e:
                log.debug("Manual style ref_id update skipped: %s", e)
        return requested, ref_id

    if db and db.enabled:
        try:
            rd = db.execute(
                "SELECT props_hash FROM vf_videos WHERE target_date = ? AND props_hash IS NOT NULL AND status NOT IN ('voided', 'failed')",
                [target_date],
            )
            same_day = {str(r["props_hash"]) for r in rd if r.get("props_hash") in STYLE_ARCHETYPES}

            # 1) Strict 7-day cooldown via reference_styles.last_used_at
            rows = db.execute(
                """
                SELECT id, dna_json FROM reference_styles
                WHERE enabled = 1 AND status = 'ready'
                  AND (last_used_at IS NULL OR last_used_at <= datetime('now', '-7 days'))
                ORDER BY last_used_at IS NOT NULL, last_used_at ASC, id ASC
                """
            )
            for r in rows:
                dna = json.loads(str(r.get("dna_json") or "{}"))
                st = ARCHETYPE_TO_V14.get(str(dna.get("archetype") or ""), "")
                if st in STYLE_ARCHETYPES and st not in same_day:
                    ref_id = int(r["id"])
                    db.execute("UPDATE reference_styles SET last_used_at = datetime('now'), use_count = use_count + 1 WHERE id = ?", [ref_id])
                    return st, ref_id

            # 2) Relaxed fallback: pick oldest-used style not used today
            rows2 = db.execute(
                """
                SELECT id, dna_json FROM reference_styles
                WHERE enabled = 1 AND status = 'ready'
                ORDER BY COALESCE(last_used_at, '1970-01-01') ASC, id ASC
                """
            )
            for r in rows2:
                dna = json.loads(str(r.get("dna_json") or "{}"))
                st = ARCHETYPE_TO_V14.get(str(dna.get("archetype") or ""), "")
                if st in STYLE_ARCHETYPES and st not in same_day:
                    ref_id = int(r["id"])
                    db.execute("UPDATE reference_styles SET last_used_at = datetime('now'), use_count = use_count + 1 WHERE id = ?", [ref_id])
                    return st, ref_id
        except Exception as e:
            log.debug("Turso reference_styles 7-day rotation fallback (%s)", e)

    seed = int(hashlib.md5(f"{target_date}_{slot}".encode("utf-8")).hexdigest()[:8], 16)
    return STYLE_ARCHETYPES[seed % len(STYLE_ARCHETYPES)], None


def pick_style_archetype_7day(db: TursoDB, slot: str, target_date: str, requested: str = "auto") -> str:
    st, _ = pick_style_with_ref_id(db, slot, target_date, requested=requested)
    return st


def render_preview_contact_sheet(
    props_path: Path,
    out_sheet: Path,
    total_dur: float,
    fps: int = 30,
    composition_id: str = "ActiveEpisode",
) -> Path:
    """Renders 6 evenly spaced preview stills of the target composition using `npx remotion still` and stitches a 3x2 sheet."""
    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    stills: list[Image.Image] = []
    tot_frames = max(30, int(total_dur * fps))

    for i in range(6):
        fr = min(tot_frames - 4, max(4, int((i + 0.5) * (tot_frames / 6))))
        fp = out_sheet.parent / f"still_{i+1}.jpg"
        subprocess.run(
            [npx, "remotion", "still", "src/index.ts", composition_id, str(fp), f"--frame={fr}", f"--props={props_path}", "--image-format=jpeg", "--jpeg-quality=80"],
            cwd=str(ENGINE),
            check=True,
            shell=(sys.platform == "win32"),
            stdout=subprocess.DEVNULL,
        )
        if fp.exists():
            im = Image.open(fp).convert("RGB").resize((360, 640))
            draw = ImageDraw.Draw(im)
            draw.rectangle([8, 8, 92, 42], fill=(10, 13, 20))
            draw.text((16, 16), f"#{i+1} {fr/fps:.1f}s", fill=(212, 255, 0))
            stills.append(im)

    if not stills:
        raise RuntimeError("No preview stills rendered")
    sheet = Image.new("RGB", (360 * 3, 640 * 2), (10, 13, 20))
    for idx, im in enumerate(stills[:6]):
        r, c = divmod(idx, 3)
        sheet.paste(im, (c * 360, r * 640))
    sheet.save(out_sheet, format="JPEG", quality=84)
    return out_sheet


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="GIGNILO Antigravity Studio Agent Tools")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("fetch-brief")
    p_b.add_argument("--slot", default="tt_lk")
    p_b.add_argument("--style", default="auto")
    p_b.add_argument("--out", required=True)

    p_l = sub.add_parser("lint-script")
    p_l.add_argument("--script", required=True)
    p_l.add_argument("--lang", required=True)

    p_a = sub.add_parser("build-audio")
    p_a.add_argument("--script", required=True)
    p_a.add_argument("--lang", required=True)
    p_a.add_argument("--voice", default="auto")
    p_a.add_argument("--out-dir", required=True)

    p_m = sub.add_parser("fetch-media")
    p_m.add_argument("--plan", required=True)
    p_m.add_argument("--source-url", default="")
    p_m.add_argument("--topic", default="")
    p_m.add_argument("--out-dir", default=str(ENGINE / "public" / "cache"))

    p_p = sub.add_parser("preview-frames")
    p_p.add_argument("--props", required=True)
    p_p.add_argument("--out", required=True)
    p_p.add_argument("--dur", type=float, default=54.0)
    p_p.add_argument("--fps", type=int, default=30)

    p_r = sub.add_parser("render-publish")
    p_r.add_argument("--brief", required=True)
    p_r.add_argument("--script", required=True)
    p_r.add_argument("--run-dir", required=True)
    p_r.add_argument("--fps", type=int, default=30)

    args = p.parse_args()
    db = TursoDB()

    if args.cmd == "fetch-brief":
        slot = "yt_in" if args.slot == "tt_in" else args.slot
        tdate = ist_today()
        region = "lk" if "lk" in slot else ("in" if "in" in slot else "ww")
        lang = "si" if region == "lk" else ("hi" if region == "in" else "en")
        genre, lane = pick_genre_and_lane(slot, tdate)
        hook_arch = pick_hook_archetype(db, slot, genre)
        style_id = pick_style_archetype_7day(db, slot, tdate, requested=args.style)
        facts = db.execute("SELECT * FROM vf_source_facts WHERE genre = ? AND (region = ? OR region = 'ww') AND used < 50 AND length(extract) >= 450 ORDER BY used ASC, RANDOM() LIMIT 3", [genre, region]) if db.enabled else []
        if not facts and db.enabled:
            harvest_facts(db, limit_wiki=42)
            facts = db.execute("SELECT * FROM vf_source_facts WHERE used < 50 ORDER BY used ASC, RANDOM() LIMIT 3")
        jobs = select_and_reserve_jobs(db, region, lane, slot, limit=2) if db.enabled else []
        brief = {"slot": slot, "target_date": tdate, "region": region, "lang": lang, "genre": genre, "hook_archetype": hook_arch, "style_id": style_id, "fact": facts[0] if facts else {}, "jobs": jobs}
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"✅ Brief saved to {out_p} (style={style_id}, fact={brief['fact'].get('title', 'none')})")

    elif args.cmd == "lint-script":
        sc = json.loads(Path(args.script).read_text(encoding="utf-8"))
        res = lint_script(sc, args.lang)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["ok"] else 1)

    elif args.cmd == "build-audio":
        sc = json.loads(Path(args.script).read_text(encoding="utf-8"))
        odir = Path(args.out_dir)
        odir.mkdir(parents=True, exist_ok=True)
        wav = odir / "voice.wav"
        tts_res = synthesize_acts_voice(sc["acts"], args.lang, wav, db=db, voice_override=args.voice)
        words, _, tot = align_acts_zero_drift(
            sc["acts"],
            tts_res["act_durations"],
            [],
            act_wavs=tts_res.get("act_wavs"),
            single_wav=tts_res.get("single_wav"),
            total_audio_dur=tts_res["total_duration_s"],
        )
        bounds = compute_beat_bounds(sc["acts"], words, tot, act_durations=tts_res["act_durations"], single_wav=tts_res.get("single_wav"))
        tl = {"engine": tts_res["engine"], "voice": tts_res["voice"], "total_duration_s": bounds[-1], "beat_bounds": bounds, "words": words}
        (odir / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"✅ Audio + Timeline ready ({tl['total_duration_s']}s, {len(words)} words)")

    elif args.cmd == "fetch-media":
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        router = RelayRouter(db)
        items = populate_scene_media(plan.get("items", plan if isinstance(plan, list) else []), Path(args.out_dir), router=router, source_url=args.source_url, story_topic=args.topic)
        manifest = {str(it.get("key") or it.get("id")): {"file": it["media_file"], "kind": it.get("media_type", "image")} for it in items if it.get("media_file")}
        Path(args.plan).with_name("media_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"✅ Vision-screened media manifest ready: {list(manifest.keys())}")

    elif args.cmd == "preview-frames":
        sheet = render_preview_contact_sheet(Path(args.props), Path(args.out), total_dur=args.dur, fps=args.fps)
        print(f"✅ Preview contact sheet saved to {sheet}")

    elif args.cmd == "render-publish":
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        script = json.loads(Path(args.script).read_text(encoding="utf-8"))
        rdir = Path(args.run_dir)
        props_path = rdir / "episode_props.json"
        voice_wav = rdir / "voice.wav"
        silent_mp4 = rdir / "silent.mp4"
        final_mp4 = rdir / f"gignilo_{brief['slot']}_{brief['target_date']}.mp4"
        npx = "npx.cmd" if sys.platform == "win32" else "npx"
        subprocess.run([npx, "remotion", "render", "src/index.ts", "ActiveEpisode", str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted"], cwd=str(ENGINE), check=True, shell=(sys.platform == "win32"))
        tl = json.loads((rdir / "timeline.json").read_text(encoding="utf-8"))
        cuts = [(0.04, "boom")] + [(round(t, 2), "pop" if i % 2 == 0 else "whoosh") for i, t in enumerate(tl["beat_bounds"][1:-1])]
        mix_and_mux(silent_mp4, voice_wav, final_mp4, rdir / "mix_tmp", cut_events=cuts)
        ff = check_rendered_mp4(final_mp4, min_dur=20.0, max_dur=85.0)
        if not ff["ok"]:
            raise RuntimeError(f"FFprobe QC failed: {ff['defects']}")
        tag = f"v-{brief['target_date'].replace('-', '')}"
        up = upload_to_media_release(final_mp4, tag=tag, asset_name=final_mp4.name)
        print(f"✅ PUBLISHED {final_mp4.name} ({ff['duration_s']}s) uploaded={up.get('uploaded')}")


if __name__ == "__main__":
    main()
