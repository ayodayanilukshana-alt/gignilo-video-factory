"""
V19 Overnight Daily Autopilot Orchestrator (`python -m factory.agent.autopilot`).
Fault-isolated: if any single slot hits a transient error, all remaining slots, repackaging,
text packs, and the daily Telegram summary STILL complete cleanly!
"""
import argparse
import json
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

from factory.agent.runner import ist_today, run_autonomous_agent_episode
from factory.llm import RelayRouter
from factory.package.social import generate_daily_text_packs, generate_video_social_pack
from factory.storage import send_telegram_alert
from factory.story.harvest import harvest_facts
from factory.story.jobs import select_and_reserve_jobs
from factory.turso import TursoDB

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
log = logging.getLogger("vf.autopilot")

ROOT = Path(__file__).resolve().parent.parent.parent

SLATES = {
    "wave1": ["tt_lk", "yt_in", "yt_gl", "tt_gl"],
    "wave1_plus_pm": ["tt_lk", "tt_lk_pm", "yt_in", "yt_in_pm", "yt_gl", "tt_gl"],
    "text_and_package": [],
}


def ensure_migrations_and_vault(db: TursoDB) -> None:
    if not db.enabled:
        return
    for mig in (
        "005_fix_style_palettes.sql",
        "006_upgrade_story_vault.sql",
        "007_vault_v13_upgrade.sql",
        "008_phase_a_slots.sql",
        "009_autopilot_and_links.sql",
    ):
        p = ROOT / "cloud" / mig
        if p.exists():
            try:
                db.apply_sql_file(p)
            except Exception as e:
                log.debug("Migration %s note: %s", mig, str(e)[:120])

    # Always scan live regional trends (SL / India / Global / Cricket) overnight + auto-replenish 14-category vault!
    try:
        rows = db.execute("SELECT COUNT(*) AS c FROM vf_source_facts WHERE used = 0 AND length(extract) >= 450")
        unused = int(rows[0]["c"] or 0) if rows else 0
        wiki_batch = 36 if unused < 25 else 8
        log.info("V20 Auto-Discovery: unused=%d -> scanning live SL/IN/WW trends + +%d fresh Wikipedia stories", unused, wiki_batch)
        harvest_facts(db, limit_wiki=wiki_batch, include_trends=True)
    except Exception as e:
        log.warning("Auto-harvest check skipped: %s", str(e)[:120])


def run_repackaging(db: TursoDB, router: RelayRouter, tdate: str) -> list[str]:
    done: list[str] = []
    if not db.enabled:
        return done
    pairs = [
        ("yt_gl", "en", [("ig_gl", "ig_gl_01"), ("fb_page", "fb_lk_01")]),
        ("yt_in", "hi", [("ig_in", "ig_in_01")]),
    ]
    for master_slot, lang, targets in pairs:
        rows = db.execute(
            "SELECT id, script_json, mp4_url, cover_url, asset_name, release_tag FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status IN ('ready','uploaded') ORDER BY id DESC LIMIT 1",
            [master_slot, tdate],
        )
        if not rows:
            continue
        master = rows[0]
        try:
            script = json.loads(master.get("script_json") or "{}")
        except Exception:
            script = {}
        for sub_slot, link_code in targets:
            try:
                pack = generate_video_social_pack(router, script, slot_key=sub_slot, lang=lang, link_code=link_code)
                db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [sub_slot, tdate])
                db.execute(
                    "INSERT INTO vf_posts (video_id, slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, ?, 'video_post', ?, ?, ?, ?, ?, 'ready')",
                    [master["id"], sub_slot, tdate, pack["title"], pack["caption"], pack["pinned_comment"], pack["hashtags"], pack["tracked_url"]],
                )
                done.append(sub_slot)
                log.info("Repackaged %s from master %s (#%s)", sub_slot, master_slot, master["id"])
            except Exception as e:
                log.warning("Repackage %s failed: %s", sub_slot, str(e)[:140])
    return done


def run_text_digests(db: TursoDB, router: RelayRouter, tdate: str) -> list[str]:
    try:
        lk_jobs = select_and_reserve_jobs(db, "lk", 2, "text_lk", limit=5) if db.enabled else []
        gl_jobs = select_and_reserve_jobs(db, "ww", 3, "text_gl", limit=5) if db.enabled else []
        generate_daily_text_packs(router, db, tdate, lk_jobs, gl_jobs)
        return ["wa_lk", "fb_group", "x_gl"]
    except Exception as e:
        log.warning("Daily text digests failed: %s", str(e)[:140])
        return []


def run_daily_autopilot(
    slate: str = "wave1",
    fps: int = 30,
    voice: str = "auto",
    force_rerender: bool = False,
) -> dict:
    db = TursoDB()
    router = RelayRouter(db)
    tdate = ist_today()

    ensure_migrations_and_vault(db)

    video_slots = SLATES.get(slate, SLATES["wave1"])
    ok_slots: list[str] = []
    failed_slots: list[str] = []
    lines: list[str] = [f"🎬 *GIGNILO Daily Studio Slate Ready* (`{tdate}` | `{slate}`)"]

    for slot in video_slots:
        try:
            res = run_autonomous_agent_episode(
                db,
                slot=slot,
                style="auto",
                fps=fps,
                voice=voice,
                fmt="auto",
                skip_if_ready=(not force_rerender),
            )
            ok_slots.append(slot)
            if res.get("skipped"):
                lines.append(f"• `{slot}`: already ready ({res.get('asset_name', '')})")
            else:
                lines.append(f"• `{slot}` ✅ `{res.get('duration_s')}s` | `{res.get('format_id')}` | QC `{res.get('qc_score')}`")
        except Exception as e:
            failed_slots.append(f"{slot}:{str(e)[:110]}")
            log.error("Autopilot slot '%s' failed: %s", slot, e)
            lines.append(f"• `{slot}` ❌ {str(e)[:90]}")

    repacked = run_repackaging(db, router, tdate)
    if repacked:
        ok_slots.extend(repacked)
        lines.append(f"• Repackaged: `{', '.join(repacked)}` ✅")

    text_done = run_text_digests(db, router, tdate)
    if text_done:
        ok_slots.extend(text_done)
        lines.append(f"• Text Digests: `{', '.join(text_done)}` ✅")

    studio_url = os.getenv("STUDIO_PANEL_URL", "").strip()
    if studio_url:
        lines.append(f"\nOpen Studio Panel: {studio_url}")
    summary = "\n".join(lines)

    if db.enabled:
        try:
            db.execute(
                "INSERT INTO vf_daily_runs (target_date, slate_mode, slots_ok, slots_failed, summary) VALUES (?, ?, ?, ?, ?)",
                [tdate, slate, json.dumps(ok_slots), json.dumps(failed_slots), summary],
            )
        except Exception:
            pass

    try:
        send_telegram_alert(summary)
    except Exception as e:
        log.warning("Telegram summary alert skipped: %s", str(e)[:100])

    print(summary)
    if video_slots and len(failed_slots) == len(video_slots):
        raise RuntimeError(f"All video slots failed in autopilot run: {failed_slots}")
    return {"target_date": tdate, "ok": ok_slots, "failed": failed_slots}


def run_prepare_only() -> None:
    """Runs DB migrations (005-009) & auto-harvests vault ONCE before parallel matrix fan-out."""
    db = TursoDB()
    ensure_migrations_and_vault(db)
    print("✅ Prepare phase complete (migrations & story vault verified).")


def run_finalize_only(slate: str = "wave1") -> dict:
    """Runs IG/FB repackaging + WA/FB/X text digests + logs daily summary + sends Telegram alert."""
    db = TursoDB()
    router = RelayRouter(db)
    tdate = ist_today()

    video_slots = SLATES.get(slate, SLATES["wave1"])
    ok_slots: list[str] = []
    failed_slots: list[str] = []
    lines: list[str] = [f"🎬 *GIGNILO Daily Studio Slate Ready* (`{tdate}` | `{slate}`)"]

    if db.enabled and video_slots:
        for slot in video_slots:
            rows = db.execute(
                "SELECT asset_name, duration_s, genre, qc_score FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status IN ('ready','uploaded') ORDER BY id DESC LIMIT 1",
                [slot, tdate],
            )
            if rows:
                r = rows[0]
                ok_slots.append(slot)
                lines.append(f"• `{slot}` ✅ `{r.get('duration_s')}s` | `{r.get('genre')}` | QC `{r.get('qc_score')}`")
            else:
                failed_slots.append(slot)
                lines.append(f"• `{slot}` ⚠️ not ready")

    repacked = run_repackaging(db, router, tdate)
    if repacked:
        ok_slots.extend(repacked)
        lines.append(f"• Repackaged: `{', '.join(repacked)}` ✅")

    text_done = run_text_digests(db, router, tdate)
    if text_done:
        ok_slots.extend(text_done)
        lines.append(f"• Text Digests: `{', '.join(text_done)}` ✅")

    studio_url = os.getenv("STUDIO_PANEL_URL", "").strip()
    if studio_url:
        lines.append(f"\nOpen Studio Panel: {studio_url}")
    summary = "\n".join(lines)

    if db.enabled:
        try:
            db.execute(
                "INSERT INTO vf_daily_runs (target_date, slate_mode, slots_ok, slots_failed, summary) VALUES (?, ?, ?, ?, ?)",
                [tdate, slate, json.dumps(ok_slots), json.dumps(failed_slots), summary],
            )
        except Exception:
            pass

    try:
        send_telegram_alert(summary)
    except Exception as e:
        log.warning("Telegram summary alert skipped: %s", str(e)[:100])

    print(summary)
    return {"target_date": tdate, "ok": ok_slots, "failed": failed_slots}


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="GIGNILO V19.1 Parallel Daily Autopilot")
    p.add_argument("--slate", choices=["wave1", "wave1_plus_pm", "text_and_package"], default="wave1")
    p.add_argument("--phase", choices=["all", "prepare", "finalize"], default="all")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--voice", default="auto")
    p.add_argument("--force", action="store_true")
    args = p.parse_args()
    if args.phase == "prepare":
        run_prepare_only()
    elif args.phase == "finalize":
        run_finalize_only(slate=args.slate)
    else:
        run_daily_autopilot(slate=args.slate, fps=args.fps, voice=args.voice, force_rerender=args.force)


if __name__ == "__main__":
    main()
