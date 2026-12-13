import argparse
import datetime
import hashlib
import json
import logging
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import httpx
from dotenv import load_dotenv

from factory.audio.align import align_acts_zero_drift
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_acts_voice
from factory.director.storyboard import build_ae_storyboard
from factory.director.validator import validate_and_enforce_layouts
from factory.qc.semantic import sanitize_scene_semantics
from factory.script.linters import lint_script
from factory.fonts import sync_custom_sinhala_fonts
from factory.llm import RelayRouter
from factory.media import populate_scene_media
from factory.package.social import generate_daily_text_packs, generate_video_social_pack
from factory.qc.ffcheck import check_rendered_mp4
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

STYLE_WORLDS = {
    "ref01_dot_cursor": {
        "schema": "gignilo.style-dna/2", "id": "ref01_dot_cursor", "name": "Ref01-DotCursor-Minimal", "archetype": "cursor_grid",
        "palette": {"bg": ["#F4F4F2", "#111216"], "fg": ["#111317", "#F8FAFC"], "accent": ["#D4FF00", "#10B981"], "roles": {"highlight": "#D4FF00", "danger": "#E11D48"}},
        "surface": {"type": "dot-grid", "grid": {"kind": "dot", "step_px": 40, "opacity": 0.16}},
    },
    "ref02_dark_neon_3d": {
        "schema": "gignilo.style-dna/2", "id": "ref02_dark_neon_3d", "name": "Ref02-DarkNeon-3D", "archetype": "3d_ui_kinetic",
        "palette": {"bg": ["#F8FAFC", "#070A10"], "fg": ["#0F172A", "#FFFFFF"], "accent": ["#22C55E", "#3B82F6"], "roles": {"highlight": "#D4FF00", "danger": "#EF4444"}},
        "surface": {"type": "clean-matte", "grid": {"kind": "ruled", "step_px": 56, "opacity": 0.05}},
    },
    "ref03_vox_paper": {
        "schema": "gignilo.style-dna/2", "id": "ref03_vox_paper", "name": "Ref03-Vox-WarmPaper", "archetype": "documentary_gallery",
        "palette": {"bg": ["#F2ECE1", "#141210"], "fg": ["#181412", "#FAF6EE"], "accent": ["#FACC15", "#2563EB"], "roles": {"highlight": "#FDE047", "danger": "#DC2626"}},
        "surface": {"type": "paper-mat", "grid": {"kind": "ruled", "step_px": 50, "opacity": 0.09}},
    },
    "ref04_collage_cyan": {
        "schema": "gignilo.style-dna/2", "id": "ref04_collage_cyan", "name": "Ref04-Collage-Cyan", "archetype": "collage_cutout",
        "palette": {"bg": ["#EEF2F1", "#0C141A"], "fg": ["#0F172A", "#F8FAFC"], "accent": ["#06B6D4", "#D4FF00"], "roles": {"highlight": "#D4FF00", "danger": "#E11D48"}},
        "surface": {"type": "cutting-grid", "grid": {"kind": "ruled", "step_px": 46, "opacity": 0.11}},
    },
    "ref05_kinetic_teal": {
        "schema": "gignilo.style-dna/2", "id": "ref05_kinetic_teal", "name": "Ref05-Kinetic-Teal", "archetype": "kinetic_flip",
        "palette": {"bg": ["#FFFFFF", "#05070A"], "fg": ["#0A0D12", "#FFFFFF"], "accent": ["#14B8A6", "#FACC15"], "roles": {"highlight": "#14B8A6", "danger": "#F43F5E"}},
        "surface": {"type": "pure-contrast", "grid": {"kind": "dot", "step_px": 52, "opacity": 0.08}},
    },
    "ref07_royal_purple": {
        "schema": "gignilo.style-dna/2", "id": "ref07_royal_purple", "name": "Ref07-RoyalPurple-Mosaic", "archetype": "bold_color_mosaic",
        "palette": {"bg": ["#FFFFFF", "#3B0764"], "fg": ["#141118", "#FFFFFF"], "accent": ["#D4FF00", "#A855F7"], "roles": {"highlight": "#D4FF00", "danger": "#E11D48"}},
        "surface": {"type": "blueprint", "grid": {"kind": "ruled", "step_px": 54, "opacity": 0.12}},
    },
}


def local_today_ist() -> str:
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    return datetime.datetime.now(ist).strftime("%Y-%m-%d")



def _sanitize_dna_palette(dna: dict) -> dict:
    """Guarantees accent[0] and roles.highlight are NEVER dark (#111113) so captions & lines stay bright!"""
    d = dict(dna or {})
    pal = dict(d.get("palette") or {})
    acc = list(pal.get("accent") or ["#D4FF00", "#38BDF8"])
    roles = dict(pal.get("roles") or {})

    def _lum(hx: str) -> float:
        m = re.match(r"^#?([0-9a-fA-F]{6})$", (hx or "").strip())
        if not m:
            return 0.0
        v = int(m.group(1), 16)
        return (0.2126 * ((v >> 16) & 255) + 0.7152 * ((v >> 8) & 255) + 0.0722 * (v & 255)) / 255.0

    if not acc or _lum(str(acc[0])) < 0.36:
        acc = ["#D4FF00", acc[1] if len(acc) > 1 and _lum(str(acc[1])) >= 0.36 else "#10B981"]
    if _lum(str(roles.get("highlight") or "")) < 0.36:
        roles["highlight"] = acc[0]
    pal["accent"] = acc
    pal["roles"] = roles
    d["palette"] = pal
    return d


def _resolve_style_world(db: TursoDB, requested: str, target_date: str, video_id: int | None = None) -> tuple[int | None, dict]:
    if requested and requested != "auto" and requested in STYLE_WORLDS:
        return None, _sanitize_dna_palette(STYLE_WORLDS[requested])
    if db.enabled:
        sid, dna = pick_style_dna(db, target_date, ENGINE / "src" / "default_dna.json", video_id=video_id)
        if dna and dna.get("palette"):
            return sid, _sanitize_dna_palette(dna)
    return None, random.choice(list(STYLE_WORLDS.values()))


def cmd_init_db(db: TursoDB) -> None:
    if not db.enabled:
        raise RuntimeError("TURSO_URL and TURSO_TOKEN must be set!")
    n1 = db.apply_sql_file(ROOT / "cloud" / "003_video_factory.sql")
    n2 = db.apply_sql_file(ROOT / "cloud" / "004_style_dnas_7refs.sql")
    for mig in ("005_fix_style_palettes.sql", "006_upgrade_story_vault.sql", "007_vault_v13_upgrade.sql", "008_phase_a_slots.sql", "009_autopilot_and_links.sql"):
        if (ROOT / "cloud" / mig).exists():
            db.apply_sql_file(ROOT / "cloud" / mig)
    n_facts = harvest_facts(db, limit_wiki=45)
    styles = db.execute("SELECT COUNT(*) AS c FROM reference_styles WHERE status='ready' AND enabled=1")[0]["c"]
    print(f"✅ V6 INIT COMPLETE: SQL(003={n1}, 004={n2}) | Facts={n_facts} | Ready Styles={styles}")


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
    source_url: str = "",
    story_topic: str = "",
) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    sync_custom_sinhala_fonts(ENGINE)
    scenes_ready = populate_scene_media(scenes, ENGINE / "public" / "cache", router=router, source_url=source_url, story_topic=story_topic)
    scenes_ready = sanitize_scene_semantics(scenes_ready)
    scenes_ready, _ = validate_and_enforce_layouts(scenes_ready, lang, cache_dir=ENGINE / "public" / "cache")

    voice_wav = work / "voice.wav"
    tts_res = synthesize_acts_voice(acts, lang, voice_wav, db=db, voice_override=voice)
    log.info("SINGLE-VOICE TTS OK: engine=%s voice=%s total=%.2fs", tts_res["engine"], tts_res["voice"], tts_res["total_duration_s"])

    aligned_words, timed_scenes, total_dur = align_acts_zero_drift(acts, tts_res.get("act_durations") or [], scenes_ready, act_wavs=tts_res.get("act_wavs"), single_wav=tts_res.get("single_wav"), total_audio_dur=tts_res.get("total_duration_s"))

    cut_events: list[tuple[float, str]] = [(0.04, "boom")]
    cur = 0.0
    for idx, sc in enumerate(timed_scenes):
        if idx > 0:
            sfx = sc.get("sfx") or ("click" if sc["type"] in ("dc-domain-scan", "dc-search-cta", "dc-red-circle") else "pop" if idx % 2 == 0 else "whoosh")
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

    silent_mp4 = work / "silent.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    subprocess.run(
        [npx, "remotion", "render", "src/index.ts", "Factory", str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted"],
        cwd=str(ENGINE),
        check=True,
        shell=(sys.platform == "win32"),
    )

    final_mp4 = work / out_name
    mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp", cut_events=cut_events)

    ff_qc = check_rendered_mp4(final_mp4, min_dur=20.0, max_dur=96.0)
    if not ff_qc["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff_qc['defects']}")
    narration_txt = " ".join(str(a.get("display") or "") for a in acts)
    vqc = run_vision_qc(router, final_mp4, lang, work, narration=narration_txt)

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


def cmd_produce_slot(db: TursoDB, slot_key: str, target_date: str, mode: str = "new_story", fps: int = 30, voice: str = "auto", style: str = "auto") -> None:
    if slot_key == "tt_in":
        slot_key = "yt_in"
    # Route video slots straight through the V14 Antigravity Bespoke TSX Coding & Visual Self-Heal Agent!
    if slot_key in ("tt_lk", "tt_lk_pm", "yt_in", "yt_in_pm", "yt_gl", "tt_gl", "ig_in"):
        from factory.agent.runner import run_autonomous_agent_episode
        run_autonomous_agent_episode(db, slot=slot_key, style=style, fps=fps, voice=voice)
        return
    router = RelayRouter(db)
    slot_rows = db.execute("SELECT * FROM vf_slots WHERE slot_key = ?", [slot_key]) if db.enabled else []
    slot = slot_rows[0] if slot_rows else {"slot_key": slot_key, "account": slot_key, "kind": "video", "region": "lk" if "lk" in slot_key else ("in" if "in" in slot_key else "ww"), "lang": "si" if "lk" in slot_key else ("hi" if "in" in slot_key else "en"), "link_code": f"{slot_key}_01"}

    if slot_key in ("text", "wa_lk", "x_gl", "fb_group"):
        lk_jobs = select_and_reserve_jobs(db, "lk", 2, "text_lk", limit=5)
        gl_jobs = select_and_reserve_jobs(db, "ww", 3, "text_gl", limit=5)
        generate_daily_text_packs(router, db, target_date, lk_jobs, gl_jobs)
        print(f"✅ Daily Text Packs ready for {target_date}!")
        return

    if slot_key in ("package", "ig_gl", "fb_page", "ig_in"):
        from factory.agent.autopilot import run_repackaging
        done = run_repackaging(db, router, target_date)
        print(f"✅ Repackaged {done} for {target_date}!")
        return
    if False:
        yt_rows = db.execute("SELECT * FROM vf_videos WHERE slot_key = 'yt_gl' AND target_date = ? AND status IN ('ready','uploaded','needs_review') ORDER BY id DESC LIMIT 1", [target_date])
        if not yt_rows:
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
        print(f"✅ Repackaged IG + FB Page from YT master #{yt['id']}!")
        return

    if db.enabled and mode == "scheduled":
        if db.execute("SELECT id FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status IN ('ready','uploaded')", [slot_key, target_date]):
            return

    if db.enabled and mode in ("new_story", "new_style", "rerender"):
        for old in db.execute("SELECT id, story_id FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status NOT IN ('voided','failed')", [slot_key, target_date]):
            db.execute("UPDATE vf_videos SET status='voided' WHERE id=?", [old["id"]])
            db.execute("UPDATE vf_posts SET status='void' WHERE video_id=?", [old["id"]])
            if mode == "new_story":
                db.execute("DELETE FROM job_feature_log WHERE video_id=?", [old["id"]])
                if old.get("story_id"):
                    db.execute("UPDATE story_memory SET status='void' WHERE id=?", [old["story_id"]])

    region, lang, account = str(slot["region"]), str(slot["lang"]), str(slot["account"])
    genre, day_lane = pick_genre_and_lane(slot_key, target_date)
    archetype = pick_hook_archetype(db, account, genre)

    vid_id = None
    if db.enabled:
        db.execute("INSERT INTO vf_videos (slot_key, target_date, status, genre) VALUES (?, ?, 'scripting', ?)", [slot_key, target_date, genre])
        vid_id = int(db.execute("SELECT id FROM vf_videos WHERE slot_key=? AND target_date=? ORDER BY id DESC LIMIT 1", [slot_key, target_date])[0]["id"])

    facts = db.execute("SELECT * FROM vf_source_facts WHERE genre = ? AND (region = ? OR region = 'ww') AND used < 50 AND length(extract) >= 450 ORDER BY used ASC, RANDOM() LIMIT 6", [genre, region]) if db.enabled else []
    if not facts and db.enabled:
        harvest_facts(db, limit_wiki=25)
        facts = db.execute("SELECT * FROM vf_source_facts ORDER BY used ASC, RANDOM() LIMIT 6")

    jobs = select_and_reserve_jobs(db, region, day_lane, account, video_id=vid_id, limit=2)
    style_id, dna = _resolve_style_world(db, style, target_date, video_id=vid_id)

    chosen_script, chosen_fact = None, None
    for cand in facts[:4]:
        try:
            sc = write_and_verify_script(router, cand, jobs, lang=lang, region=region, genre=genre, hook_archetype=archetype)
        except Exception as e:
            log.warning("Candidate '%s' script generation error (%s) — trying next fact", cand.get("title"), str(e)[:140])
            continue
        if sc["fact_check"]["unsupported"] > 2:
            continue
        th = compute_topic_hash(f"{lang}|{sc.get('primary_entity', cand['title'])}", sc.get("era_or_year", ""))
        ok_mem, _ = check_story_collision(db, th, sc.get("entity_keys") or [], sc.get("hook_line") or "")
        if not ok_mem:
            continue
        chosen_script, chosen_fact = sc, cand
        break

    if not chosen_script:
        raise RuntimeError(f"Could not produce non-duplicate fact-checked script for {slot_key}")

    story_id = None
    if db.enabled and chosen_fact:
        th = compute_topic_hash(f"{lang}|{chosen_script.get('primary_entity', chosen_fact['title'])}", chosen_script.get("era_or_year", ""))
        db.execute(
            "INSERT OR IGNORE INTO story_memory (topic_hash, entity_keys, genre, hook_archetype, hook_text, hook_sig, source_id, account, lang, video_id, featured_job_ids, status, used_on) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'rendered', ?)",
            [th, json.dumps(chosen_script.get("entity_keys") or []), genre, archetype, chosen_script.get("hook_line", ""), compute_simhash64(chosen_script.get("hook_line", "")), chosen_fact["id"], account, lang, vid_id, json.dumps([j["id"] for j in jobs]), target_date],
        )
        db.execute("UPDATE vf_source_facts SET used = used + 1 WHERE id = ?", [chosen_fact["id"]])
        srows = db.execute("SELECT id FROM story_memory WHERE topic_hash = ? LIMIT 1", [th])
        story_id = int(srows[0]["id"]) if srows else None

    scenes = build_ae_storyboard(router, chosen_script, dna, jobs, lang=lang, region=region)
    if db.enabled and vid_id:
        db.execute("UPDATE vf_videos SET status='rendering', story_id=?, style_id=?, script_json=? WHERE id=?", [story_id, style_id, json.dumps(chosen_script, ensure_ascii=False), vid_id])

    work = OUT / f"{target_date}_{slot_key}"
    out_name = f"gignilo_{slot_key}_{target_date}.mp4"
    seed = int(hashlib.md5(f"{target_date}_{slot_key}".encode()).hexdigest()[:6], 16)
    res = _render_video_bundle(db, router, lang=lang, region=region, acts=chosen_script["acts"], scenes=scenes, dna=dna, work=work, out_name=out_name, fps=fps, voice=voice, seed=seed, source_url=str(chosen_script.get("source_url") or ""), story_topic=str(chosen_script.get("source_title") or ""))

    tag = f"v-{target_date.replace('-', '')}"
    up = upload_to_media_release(res["mp4_path"], tag=tag, asset_name=out_name)
    cover_url = ""
    if res["sheet_path"].exists():
        cup = upload_to_media_release(res["sheet_path"], tag=tag, asset_name=f"cover_{slot_key}_{target_date}.jpg")
        cover_url = cup.get("download_url") or ""

    pack = generate_video_social_pack(router, chosen_script, slot_key=slot_key, lang=lang, link_code=str(slot.get("link_code") or f"{slot_key}_01"))
    final_status = "ready" if (res["qc_score"] >= 80 or res["qc_score"] < 0) else "needs_review"
    if db.enabled and vid_id:
        db.execute(
            "UPDATE vf_videos SET status=?, voice_engine=?, align_rung=1, qc_score=?, mp4_url=?, release_tag=?, asset_name=?, cover_url=?, duration_s=?, size_bytes=?, ready_at=datetime('now') WHERE id=?",
            [final_status, res["voice_engine"], res["qc_score"], up.get("api_url") or up.get("download_url") or "", tag, out_name, cover_url, res["duration_s"], res["size_bytes"], vid_id],
        )
        db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [slot_key, target_date])
        db.execute(
            "INSERT INTO vf_posts (video_id, slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, ?, 'video_post', ?, ?, ?, ?, ?, 'ready')",
            [vid_id, slot_key, target_date, pack["title"], pack["caption"], pack["pinned_comment"], pack["hashtags"], pack["tracked_url"]],
        )
    print(f"✅ PRODUCED {slot_key} ({target_date}): {out_name} | {res['duration_s']}s | Cuts={res['cuts']} | Style={dna['name']} | QC={res['qc_score']}")


def cmd_smoke_render(db: TursoDB, lang: str = "si", fps: int = 30, voice: str = "auto", style: str = "auto") -> None:
    """V14 Antigravity Bespoke Studio Showcase Render (matches video_2.mp4 tactile craft!)."""
    from factory.agent.runner import run_smoke_agent
    run_smoke_agent(db, lang=lang, style=style if style != "auto" else "tactile_editorial", fps=fps, voice=voice)
    return
    # Legacy fallback below:
    router = RelayRouter(db)
    _, dna = _resolve_style_world(db, style if style != "auto" else "ref01_dot_cursor", local_today_ist())
    sample = json.loads((ROOT / "factory" / "samples" / f"phase1_{lang}.json").read_text(encoding="utf-8"))
    region = {"si": "lk", "hi": "in", "en": "ww"}.get(lang, "ww")
    work = OUT / f"smoke_v6_{lang}"
    out_name = f"gignilo_phaseA_{lang}.mp4"
    res = _render_video_bundle(db, router, lang=lang, region=region, acts=sample["acts"], scenes=sample["scenes"], dna=dna, work=work, out_name=out_name, fps=fps, voice=voice)
    tag = f"v-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}"
    up = upload_to_media_release(res["mp4_path"], tag=tag, asset_name=out_name)
    if res["sheet_path"].exists():
        upload_to_media_release(res["sheet_path"], tag=tag, asset_name=f"qc_v7_{lang}.jpg")
    print(f"✅ PHASE A FOUNDATION COMPLETE: {out_name} | {res['duration_s']}s | Cuts={res['cuts']} | Style={dna['name']} | Voice={res['voice_engine']} | QC={res['qc_score']} | Release={up.get('uploaded')}")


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
    print(f"✅ Style DNA extracted & enabled: {dna['name']}")


def cmd_deadline_check(db: TursoDB, target_date: str) -> None:
    if not db.enabled:
        return
    missing = [sk for sk in ("tt_lk", "tt_in", "yt_gl") if not db.execute("SELECT 1 FROM vf_videos WHERE slot_key=? AND target_date=? AND status IN ('ready','uploaded')", [sk, target_date])]
    if missing:
        send_telegram_alert(f"⚠️ GIGNILO Video Factory ({target_date}): Missing slots at 05:37 IST: {', '.join(missing)}")


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="GIGNILO Auto-Video Factory V6 Director's Cut CLI")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init-db")
    sub.add_parser("harvest")
    p_smoke = sub.add_parser("smoke-render")
    p_smoke.add_argument("--lang", choices=["si", "en", "hi"], default="si")
    p_smoke.add_argument("--fps", type=int, default=30)
    p_smoke.add_argument("--voice", default="auto")
    p_smoke.add_argument("--style", default="auto")
    p_prod = sub.add_parser("produce")
    p_prod.add_argument("--slot", required=True)
    p_prod.add_argument("--date", default="")
    p_prod.add_argument("--mode", default="scheduled")
    p_prod.add_argument("--fps", type=int, default=30)
    p_prod.add_argument("--voice", default="auto")
    p_prod.add_argument("--style", default="auto")
    p_ext = sub.add_parser("extract-style")
    p_ext.add_argument("--url", required=True)
    p_ext.add_argument("--name", required=True)
    p_dl = sub.add_parser("deadline-check")
    p_dl.add_argument("--date", default="")

    args = p.parse_args()
    db = TursoDB()
    tdate = getattr(args, "date", "") or local_today_ist()
    if args.cmd == "init-db": cmd_init_db(db)
    elif args.cmd == "harvest": harvest_facts(db, limit_wiki=45)
    elif args.cmd == "smoke-render": cmd_smoke_render(db, lang=args.lang, fps=args.fps, voice=args.voice, style=args.style)
    elif args.cmd == "produce": cmd_produce_slot(db, slot_key=args.slot, target_date=tdate, mode=args.mode, fps=args.fps, voice=args.voice, style=args.style)
    elif args.cmd == "extract-style": cmd_extract_style(db, url=args.url, name=args.name)
    elif args.cmd == "deadline-check": cmd_deadline_check(db, target_date=tdate)


if __name__ == "__main__":
    main()
