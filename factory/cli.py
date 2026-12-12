import argparse
import datetime
import hashlib
import hmac
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import httpx
from dotenv import load_dotenv

from factory.audio.align import align_acts_zero_drift
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_acts_voice
from factory.director.storyboard import build_ae_storyboard
from factory.fonts import sync_custom_sinhala_fonts
from factory.llm import RelayRouter
from factory.package.social import generate_daily_text_packs, generate_video_social_pack
from factory.qc.ffcheck import check_font_coverage, check_rendered_mp4
from factory.qc.vision import run_vision_qc
from factory.script.writer import write_and_verify_script
from factory.storage import send_telegram_alert, upload_to_media_release
from factory.story.harvest import harvest_facts
from factory.story.jobs import is_job_region_safe, select_and_reserve_jobs
from factory.story.matrix import pick_genre_and_lane, pick_hook_archetype
from factory.story.memory import check_story_collision, compute_simhash64, compute_topic_hash
from factory.style.extract import extract_style_dna_from_video
from factory.style.pick import pick_style_dna
from factory.turso import TursoDB

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("vf.cli")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
ENGINE = ROOT / "engine"


def local_today_ist() -> str:
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    return datetime.datetime.now(ist).strftime("%Y-%m-%d")


def cmd_init_db(db: TursoDB) -> None:
    if not db.enabled:
        raise RuntimeError("TURSO_URL and TURSO_TOKEN must be set!")
    n1 = db.apply_sql_file(ROOT / "cloud" / "003_video_factory.sql")
    n2 = db.apply_sql_file(ROOT / "cloud" / "004_style_dnas_7refs.sql")
    n_facts = harvest_facts(db, limit_wiki=20)
    styles = db.execute("SELECT COUNT(*) AS c FROM reference_styles WHERE status='ready' AND enabled=1")[0]["c"]
    print(f"✅ FULL V2 INIT COMPLETE: SQL(003={n1}, 004={n2}) | Facts={n_facts} | Ready Styles={styles}")


def _render_video_bundle(
    db: TursoDB,
    router: RelayRouter,
    *,
    lang: str,
    region: str,
    acts: list[dict],
    scenes: list[dict],
    dna: dict,
    work: Path,
    out_name: str,
    fps: int = 30,
    voice: str = "auto",
    seed: int = 7,
) -> dict:
    """Shared high-craft render pipeline: Custom 100-Font Sync -> Act-Locked TTS -> Zero-Drift Align -> AE V4 Render -> 118 BPM Mix -> Vision QC."""
    work.mkdir(parents=True, exist_ok=True)
    sync_custom_sinhala_fonts(ENGINE)

    # 1. Glyph gate
    texts = [a.get("display", "") for a in acts]
    for sc in scenes:
        for k in ("kicker", "headline", "highlight", "subtext"):
            if sc.get(k):
                texts.append(str(sc[k]))
    glyph_issues = check_font_coverage(texts, [])
    if glyph_issues:
        raise RuntimeError(f"Glyph gate FAILED: {glyph_issues}")

    # 2. 3-Act Expressive Voiceover with EXACT per-act measured durations (0ms drift!)
    voice_wav = work / "voice.wav"
    tts_res = synthesize_acts_voice(acts, lang, voice_wav, db=db, voice_override=voice)
    log.info("TTS OK: engine=%s voice=%s acts=%s total=%.2fs", tts_res["engine"], tts_res["voice"], tts_res["act_durations"], tts_res["total_duration_s"])

    # 3. Act-Locked Zero-Drift Word & Scene Alignment!
    aligned_words, timed_scenes, total_dur = align_acts_zero_drift(acts, tts_res["act_durations"], scenes)

    cut_events: list[tuple[float, str]] = [(0.04, "boom")]
    cur = 0.0
    for idx, sc in enumerate(timed_scenes):
        if idx > 0:
            sfx = sc.get("sfx") or ("click" if sc["type"] in ("ae-cursor-select", "ae-domain-scan", "ae-search-cta") else "pop" if idx % 2 == 0 else "whoosh")
            if sfx != "none":
                cut_events.append((round(cur, 2), sfx))
        cur += float(sc["duration_s"])

    props = {
        "lang": lang,
        "regionCode": {"lk": "LK", "in": "IN", "ww": "GLOBAL"}.get(region, "GLOBAL"),
        "fps": fps,
        "totalDurationSec": total_dur,
        "seed": seed,
        "footer": "Pay & eligibility vary • Never pay to apply",
        "dna": dna,
        "scenes": timed_scenes,
        "words": aligned_words,
    }
    props_path = work / "props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Remotion AE V4 Silent Render
    silent_mp4 = work / "silent.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    subprocess.run(
        [npx, "remotion", "render", "src/index.ts", "Factory", str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted"],
        cwd=str(ENGINE),
        check=True,
        shell=(sys.platform == "win32"),
    )

    # 5. 118 BPM Documentary Beat + Cut SFX + -14 LUFS Mux
    final_mp4 = work / out_name
    mix_info = mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp", cut_events=cut_events)

    # 6. FFprobe + Vision QC
    ff_qc = check_rendered_mp4(final_mp4, min_dur=15.0, max_dur=95.0)
    if not ff_qc["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff_qc['defects']}")
    vqc = run_vision_qc(router, final_mp4, lang, work)

    return {
        "mp4_path": final_mp4,
        "sheet_path": work / "qc_frames" / "contact_sheet.jpg",
        "duration_s": ff_qc["duration_s"],
        "size_bytes": ff_qc["size_bytes"],
        "voice_engine": f"{tts_res['engine']}:{tts_res['voice']}",
        "qc_score": vqc["score"],
        "qc_model": vqc["model"],
        "qc_report": vqc["report"],
        "cuts": len(timed_scenes),
    }


def cmd_produce_slot(db: TursoDB, slot_key: str, target_date: str, mode: str = "new_story", fps: int = 30, voice: str = "auto") -> None:
    """Full End-to-End Automated Production for ONE scheduled slot (Phases 1 + 2 + 3 + 4)."""
    router = RelayRouter(db)
    slot_rows = db.execute("SELECT * FROM vf_slots WHERE slot_key = ?", [slot_key]) if db.enabled else []
    slot = slot_rows[0] if slot_rows else {"slot_key": slot_key, "account": slot_key, "kind": "video", "region": "lk" if "lk" in slot_key else ("in" if "in" in slot_key else "ww"), "lang": "si" if "lk" in slot_key else ("hi" if "in" in slot_key else "en"), "link_code": f"{slot_key}_01"}

    # Handle Text Packs (wa_lk, x_gl, fb_group) cleanly
    if slot_key in ("text", "wa_lk", "x_gl", "fb_group"):
        lk_jobs = select_and_reserve_jobs(db, "lk", 2, "text_lk", limit=5)
        gl_jobs = select_and_reserve_jobs(db, "ww", 3, "text_gl", limit=5)
        generate_daily_text_packs(router, db, target_date, lk_jobs, gl_jobs)
        print(f"✅ Daily Text Packs (WhatsApp + X Thread + FB Group) ready for {target_date}!")
        return

    # Handle IG Reel & FB Page Repackage from YT Shorts Master (Saves 100% render minutes!)
    if slot_key in ("package", "ig_gl", "fb_page"):
        yt_rows = db.execute("SELECT * FROM vf_videos WHERE slot_key = 'yt_gl' AND target_date = ? AND status IN ('ready','uploaded','needs_review') ORDER BY id DESC LIMIT 1", [target_date])
        if not yt_rows:
            log.warning("No ready yt_gl master found for %s — skipping IG/FB repackage", target_date)
            return
        yt = yt_rows[0]
        script = json.loads(yt["script_json"] or "{}")
        for sub_slot, link_code in [("ig_gl", "ig_gl_01"), ("fb_page", "fb_lk_01")]:
            pack = generate_video_social_pack(router, script, slot_key=sub_slot, lang="en", link_code=link_code)
            db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [sub_slot, target_date])
            db.execute(
                "INSERT INTO vf_posts (video_id, slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, ?, 'video_post', ?, ?, ?, ?, ?, 'ready')",
                [yt["id"], sub_slot, target_date, pack["title"], pack["caption"], pack["pinned_comment"], pack["hashtags"], pack["tracked_url"]],
            )
        print(f"✅ Repackaged IG Reels + FB Page from YT Shorts master #{yt['id']}!")
        return

    # Idempotency check for video slots (tt_lk, tt_in, yt_gl)
    if db.enabled and mode == "scheduled":
        existing = db.execute("SELECT id, status FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status IN ('ready','uploaded')", [slot_key, target_date])
        if existing:
            print(f"ℹ️ Slot {slot_key} for {target_date} already ready (#{existing[0]['id']}) — skipping.")
            return

    # Void prior row on manual regenerate
    if db.enabled and mode in ("new_story", "new_style", "rerender"):
        old_rows = db.execute("SELECT id, story_id FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status NOT IN ('voided','failed')", [slot_key, target_date])
        for old in old_rows:
            db.execute("UPDATE vf_videos SET status='voided' WHERE id=?", [old["id"]])
            db.execute("UPDATE vf_posts SET status='void' WHERE video_id=?", [old["id"]])
            if mode == "new_story":
                db.execute("DELETE FROM job_feature_log WHERE video_id=?", [old["id"]])
                if old.get("story_id"):
                    db.execute("UPDATE story_memory SET status='void' WHERE id=?", [old["story_id"]])

    region = str(slot["region"])
    lang = str(slot["lang"])
    account = str(slot["account"])
    genre, day_lane = pick_genre_and_lane(slot_key, target_date)
    archetype = pick_hook_archetype(db, account, genre)

    # Create planned video row
    vid_id = None
    if db.enabled:
        db.execute("INSERT INTO vf_videos (slot_key, target_date, status, genre) VALUES (?, ?, 'scripting', ?)", [slot_key, target_date, genre])
        vid_id = int(db.execute("SELECT id FROM vf_videos WHERE slot_key=? AND target_date=? ORDER BY id DESC LIMIT 1", [slot_key, target_date])[0]["id"])
        db.log_event(vid_id, "plan", "start", f"{slot_key} {target_date} genre={genre} hook={archetype}")

    # Ensure grounded fact pool has candidates
    facts = db.execute(
        "SELECT * FROM vf_source_facts WHERE genre = ? AND (region = ? OR region = 'ww') ORDER BY used ASC, RANDOM() LIMIT 6",
        [genre, region],
    ) if db.enabled else []
    if not facts and db.enabled:
        harvest_facts(db, limit_wiki=20)
        facts = db.execute("SELECT * FROM vf_source_facts ORDER BY used ASC, RANDOM() LIMIT 6")

    # Select & reserve region-safe live jobs from mirror_jobs (hard assertion blocks US-only jobs!)
    jobs = select_and_reserve_jobs(db, region, day_lane, account, video_id=vid_id, limit=2)
    for j in jobs:
        assert is_job_region_safe({"title": j["title"], "company": j["company"], "summary": j["summary"], "channels": region}, region), f"Region assertion failed for job {j['id']}!"

    # Pick Style DNA with 7-day cooldown
    style_id, dna = pick_style_dna(db, target_date, ENGINE / "src" / "default_dna.json", video_id=vid_id)

    # Write & open-book fact-check grounded 3-act script (try up to 3 candidate facts against anti-repetition gates!)
    chosen_script = None
    chosen_fact = None
    for cand in facts[:3]:
        sc = write_and_verify_script(router, cand, jobs, lang=lang, region=region, genre=genre, hook_archetype=archetype)
        if sc["fact_check"]["unsupported"] > 2:
            log.warning("Candidate '%s' failed fact-check (%d unsupported) — trying next", cand["title"], sc["fact_check"]["unsupported"])
            continue
        th = compute_topic_hash(sc.get("primary_entity", cand["title"]), sc.get("era_or_year", ""))
        ok_mem, reason = check_story_collision(db, th, sc.get("entity_keys") or [], sc.get("hook_line") or "")
        if not ok_mem:
            log.warning("Candidate '%s' rejected by anti-repetition gate (%s)", cand["title"], reason)
            continue
        chosen_script, chosen_fact = sc, cand
        break

    if not chosen_script:
        raise RuntimeError(f"Could not produce a non-duplicate, fact-checked script for {slot_key} ({genre})")

    # Record story_memory atomically
    story_id = None
    if db.enabled and chosen_fact:
        th = compute_topic_hash(chosen_script.get("primary_entity", chosen_fact["title"]), chosen_script.get("era_or_year", ""))
        db.execute(
            "INSERT OR IGNORE INTO story_memory (topic_hash, entity_keys, genre, hook_archetype, hook_text, hook_sig, source_id, account, lang, video_id, featured_job_ids, status, used_on) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'rendered', ?)",
            [th, json.dumps(chosen_script.get("entity_keys") or []), genre, archetype, chosen_script.get("hook_line", ""), compute_simhash64(chosen_script.get("hook_line", "")), chosen_fact["id"], account, lang, vid_id, json.dumps([j["id"] for j in jobs]), target_date],
        )
        db.execute("UPDATE vf_source_facts SET used = used + 1 WHERE id = ?", [chosen_fact["id"]])
        srows = db.execute("SELECT id FROM story_memory WHERE topic_hash = ? LIMIT 1", [th])
        story_id = int(srows[0]["id"]) if srows else None

    # Direct 18-22 rapid AE V4 scenes aligned to the 3 acts!
    scenes = build_ae_storyboard(router, chosen_script, dna, jobs, lang=lang, region=region)
    if db.enabled and vid_id:
        db.execute("UPDATE vf_videos SET status='rendering', story_id=?, style_id=?, script_json=? WHERE id=?", [story_id, style_id, json.dumps(chosen_script, ensure_ascii=False), vid_id])

    work = OUT / f"{target_date}_{slot_key}"
    out_name = f"gignilo_{slot_key}_{target_date}.mp4"
    seed = int(hashlib.md5(f"{target_date}_{slot_key}".encode()).hexdigest()[:6], 16)
    res = _render_video_bundle(db, router, lang=lang, region=region, acts=chosen_script["acts"], scenes=scenes, dna=dna, work=work, out_name=out_name, fps=fps, voice=voice, seed=seed)

    # Upload MP4 + Cover/QC sheet to private gignilo-media Releases
    tag = f"v-{target_date.replace('-', '')}"
    up = upload_to_media_release(res["mp4_path"], tag=tag, asset_name=out_name)
    cover_url = ""
    if res["sheet_path"].exists():
        cup = upload_to_media_release(res["sheet_path"], tag=tag, asset_name=f"cover_{slot_key}_{target_date}.jpg")
        cover_url = cup.get("download_url") or ""

    # Generate Upload Social Pack (Title, Caption, Pinned Comment + Source Credit, Hashtags, /go link)
    pack = generate_video_social_pack(router, chosen_script, slot_key=slot_key, lang=lang, link_code=str(slot.get("link_code") or f"{slot_key}_01"))

    final_status = "ready" if (res["qc_score"] >= 80 or res["qc_score"] < 0) else "needs_review"
    if db.enabled and vid_id:
        db.execute(
            """
            UPDATE vf_videos
            SET status=?, voice_engine=?, align_rung=1, qc_score=?, mp4_url=?, release_tag=?, asset_name=?, cover_url=?, duration_s=?, size_bytes=?, ready_at=datetime('now')
            WHERE id=?
            """,
            [final_status, res["voice_engine"], res["qc_score"], up.get("api_url") or up.get("download_url") or "", tag, out_name, cover_url, res["duration_s"], res["size_bytes"], vid_id],
        )
        db.execute(
            "INSERT INTO vf_qc_reports (video_id, pass_no, model, score, report_json) VALUES (?, 1, ?, ?, ?)",
            [vid_id, res["qc_model"], res["qc_score"], json.dumps(res["qc_report"])],
        )
        db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [slot_key, target_date])
        db.execute(
            "INSERT INTO vf_posts (video_id, slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, ?, 'video_post', ?, ?, ?, ?, ?, 'ready')",
            [vid_id, slot_key, target_date, pack["title"], pack["caption"], pack["pinned_comment"], pack["hashtags"], pack["tracked_url"]],
        )
        db.log_event(vid_id, "publish", "ok", f"{out_name} {res['duration_s']}s QC={res['qc_score']}")

    print(f"✅ PRODUCED {slot_key} ({target_date}): {out_name} | {res['duration_s']}s | Cuts={res['cuts']} | Style={dna['name']} | QC={res['qc_score']} | Uploaded={up.get('uploaded')}")


def cmd_smoke_render(db: TursoDB, lang: str = "si", fps: int = 30, voice: str = "auto") -> None:
    """Instant AE V4 + 100-Font Sinhala/FM + Act-Locked Zero-Drift Test Render."""
    router = RelayRouter(db)
    dna = json.loads((ENGINE / "src" / "default_dna.json").read_text(encoding="utf-8"))
    sample = json.loads((ROOT / "factory" / "samples" / f"phase1_{lang}.json").read_text(encoding="utf-8"))
    region = {"si": "lk", "hi": "in", "en": "ww"}.get(lang, "ww")
    work = OUT / f"smoke_v4_{lang}"
    out_name = f"gignilo_ae_v4_{lang}.mp4"
    res = _render_video_bundle(db, router, lang=lang, region=region, acts=sample["acts"], scenes=sample["scenes"], dna=dna, work=work, out_name=out_name, fps=fps, voice=voice)
    tag = f"v-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}"
    up = upload_to_media_release(res["mp4_path"], tag=tag, asset_name=out_name)
    if res["sheet_path"].exists():
        upload_to_media_release(res["sheet_path"], tag=tag, asset_name=f"qc_ae_v4_{lang}.jpg")
    print(f"✅ AE V4 SMOKE COMPLETE: {out_name} | {res['duration_s']}s | Cuts={res['cuts']} | Voice={res['voice_engine']} | QC={res['qc_score']} | Release={up.get('uploaded')}")


def cmd_extract_style(db: TursoDB, url: str, name: str) -> None:
    router = RelayRouter(db)
    work = OUT / "style_extract"
    work.mkdir(parents=True, exist_ok=True)
    ref_mp4 = work / "ref_input.mp4"
    with httpx.Client(timeout=90, follow_redirects=True) as client:
        r = client.get(url)
        r.raise_for_status()
        ref_mp4.write_bytes(r.content)
    dna = extract_style_dna_from_video(db, router, ref_mp4, name=name, ref_url=url, work_dir=work)
    print(f"✅ Style DNA extracted & enabled: {dna['name']} ({dna['archetype']})")


def cmd_deadline_check(db: TursoDB, target_date: str) -> None:
    if not db.enabled:
        return
    missing = []
    for sk in ("tt_lk", "tt_in", "yt_gl"):
        rows = db.execute("SELECT status FROM vf_videos WHERE slot_key=? AND target_date=? AND status IN ('ready','uploaded')", [sk, target_date])
        if not rows:
            missing.append(sk)
    if missing:
        send_telegram_alert(f"⚠️ GIGNILO Video Factory ({target_date}): Missing slots at 05:37 IST: {', '.join(missing)}. Open Video Studio to regenerate.")
    else:
        print(f"✅ All video slots ready for {target_date}!")


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="GIGNILO Auto-Video Factory V2.0 Full-Stack CLI")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init-db")
    sub.add_parser("harvest")
    p_smoke = sub.add_parser("smoke-render")
    p_smoke.add_argument("--lang", choices=["si", "en", "hi"], default="si")
    p_smoke.add_argument("--fps", type=int, default=30)
    p_smoke.add_argument("--voice", default="auto")
    p_prod = sub.add_parser("produce")
    p_prod.add_argument("--slot", required=True)
    p_prod.add_argument("--date", default="")
    p_prod.add_argument("--mode", default="scheduled")
    p_prod.add_argument("--fps", type=int, default=30)
    p_prod.add_argument("--voice", default="auto")
    p_ext = sub.add_parser("extract-style")
    p_ext.add_argument("--url", required=True)
    p_ext.add_argument("--name", required=True)
    p_dl = sub.add_parser("deadline-check")
    p_dl.add_argument("--date", default="")

    args = p.parse_args()
    db = TursoDB()
    tdate = getattr(args, "date", "") or local_today_ist()

    if args.cmd == "init-db":
        cmd_init_db(db)
    elif args.cmd == "harvest":
        harvest_facts(db, limit_wiki=35)
    elif args.cmd == "smoke-render":
        cmd_smoke_render(db, lang=args.lang, fps=args.fps, voice=args.voice)
    elif args.cmd == "produce":
        cmd_produce_slot(db, slot_key=args.slot, target_date=tdate, mode=args.mode, fps=args.fps, voice=args.voice)
    elif args.cmd == "extract-style":
        cmd_extract_style(db, url=args.url, name=args.name)
    elif args.cmd == "deadline-check":
        cmd_deadline_check(db, target_date=tdate)


if __name__ == "__main__":
    main()
