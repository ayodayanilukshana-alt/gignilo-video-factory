"""
GIGNILO V15 Permanent Tactile Motion Studio Runner.
Zero fragile raw-TSX crashes! Zero robotic edge-tts voice!
Runs end-to-end on GitHub Actions or local CLI:
  1) Picks grounded story from Turso + region-safe real jobs + atomic 7-style archetype rotation.
  2) Writes & Pre-TTS lints the 6-beat high-retention script (`writer.py` + `linters.py`).
  3) Synthesizes 1 SINGLE continuous HUMAN voice WAV (Gemini Multi-Key Pool -> Chirp 3 HD -> ElevenLabs;
     NEVER silently ships robotic edge-tts!).
  4) Plans 14–16 fast tactile cuts via `studio_director.py` (with Sinhala Lock & Semantic Guard).
  5) Fetches official Wikipedia archival photo + Vision-screened Pixabay HD videos & photos.
  6) Aligns single continuous human WAV cleanly via FFmpeg `silencedetect` + spoken syllable weights.
  7) Renders `MotionStudio` at 1080x1920 H.264, mixes `-14 LUFS` audio + SFX, FFprobe + Vision QC,
     uploads MP4 + cover to private `gignilo-media` Releases, and saves Turso upload pack!
"""
import argparse
import datetime
import json
import logging
from pathlib import Path
import subprocess
import sys
from dotenv import load_dotenv

STYLE_ARCHETYPES = [f"style_{i:03d}" for i in range(1, 121)]
NAMED_STYLE_ALIASES = {
    "tactile_editorial": "style_001",
    "cinema_documentary": "style_020",
    "swiss_kinetic": "style_033",
    "archival_dossier": "style_099",
    "dark_tech_3d": "style_053",
    "cursor_blueprint": "style_004",
    "royal_collage": "style_070",
}


def ist_today() -> str:
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
from factory.audio.align import align_acts_zero_drift
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_acts_voice
from factory.director.studio_director import FORMAT_ARCHETYPES, plan_studio_shots
from factory.llm import RelayRouter
from factory.media import populate_scene_media
from factory.package.social import generate_video_social_pack
from factory.qc.ffcheck import check_rendered_mp4
from factory.qc.vision import run_vision_qc
from factory.script.writer import write_and_verify_script
from factory.storage import upload_to_media_release
from factory.story.harvest import harvest_facts
from factory.story.jobs import select_and_reserve_jobs
from factory.story.matrix import pick_genre_and_lane, pick_hook_archetype
from factory.story.memory import check_story_collision, compute_simhash64, compute_topic_hash
from factory.turso import TursoDB

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
log = logging.getLogger("vf.studio.v15")

ROOT = Path(__file__).resolve().parent.parent.parent
ENGINE = ROOT / "engine"
OUT = ROOT / "out"


def _pick_rotated_style(db: TursoDB, requested: str, slot: str, tdate: str) -> str:
    """
    120-Style Non-Repeating Rotator!
    Uses a prime stride (37 is coprime to 120!) across (video_count + date + slot) so EVERY single
    video gets a visibly different Color World + Surface Texture + Card Personality for 120 consecutive renders!
    """
    if requested and requested != "auto":
        if requested in STYLE_ARCHETYPES:
            return requested
        if requested in NAMED_STYLE_ALIASES:
            return NAMED_STYLE_ALIASES[requested]
    total_vids = 0
    if db.enabled:
        try:
            rows = db.execute("SELECT COUNT(*) AS c FROM vf_videos")
            if rows:
                total_vids = int(rows[0]["c"] or 0)
        except Exception:
            pass
    day_ord = datetime.date.fromisoformat(tdate).toordinal() if len(tdate) == 10 else 1
    slot_off = {"tt_lk": 0, "tt_lk_pm": 19, "yt_in": 41, "yt_in_pm": 67, "yt_gl": 83, "tt_gl": 101, "ig_in": 113}.get(slot, 7)
    idx = ((total_vids * 37) + (day_ord * 13) + slot_off) % 120
    chosen = STYLE_ARCHETYPES[idx]
    log.info("120-Style Rotator picked %s (total_vids=%d, slot=%s)", chosen, total_vids, slot)
    return chosen


def _render_motion_studio_bundle(
    db: TursoDB,
    router: RelayRouter,
    *,
    lang: str,
    style_id: str,
    acts: list[dict],
    shots: list[dict],
    work: Path,
    out_name: str,
    fps: int = 30,
    voice: str = "auto",
    source_url: str = "",
    story_topic: str = "",
    allow_edge_fallback: bool | None = None,
    format_id: str = "cinema_vox",
    anim_style: str = "snappy_whip",
    custom_palette: dict | None = None,
) -> dict:
    work.mkdir(parents=True, exist_ok=True)

    # 1. Single Continuous HUMAN Voice WAV (Multi-Key Gemini -> Chirp 3 HD -> ElevenLabs!)
    voice_wav = work / "voice.wav"
    tts_res = synthesize_acts_voice(
        acts,
        lang,
        voice_wav,
        db=db,
        voice_override=voice,
        allow_edge_fallback=allow_edge_fallback,
    )
    log.info("HUMAN TTS OK: engine=%s voice=%s total=%.2fs", tts_res["engine"], tts_res["voice"], tts_res["total_duration_s"])

    # 2. Fetch Official Wikipedia Archival Photo + Vision-Screened Pixabay HD Videos & Photos
    shots_ready = populate_scene_media(
        shots,
        ENGINE / "public" / "cache",
        router=router,
        source_url=source_url,
        story_topic=story_topic,
    )
    # Anti-Empty-Box Guard: NEVER render a blank dark rectangle if Pixabay Vision Gate rejected all clips!
    for i_m, sh in enumerate(shots_ready):
        st = sh.get("type")
        if st in ("media_card", "full_broll", "media_mosaic", "dual_video_split", "polaroid_stack") and not sh.get("media_file"):
            sh["type"] = "quote_spotlight" if i_m % 2 == 0 else "kinetic_marquee"
            log.info("Anti-Empty-Box Guard [%s]: no verified media -> cleanly converted %s to %s", sh.get("id"), st, sh["type"])

    # 3. Continuous-WAV Acoustic-Pause Alignment (zero cumulative drift!)
    aligned_words, timed_shots, total_dur = align_acts_zero_drift(
        acts,
        tts_res.get("act_durations") or [],
        shots_ready,
        single_wav=tts_res.get("single_wav"),
        total_audio_dur=tts_res["total_duration_s"],
    )

    cut_events: list[tuple[float, str]] = [(0.04, "boom")]
    for idx, sh in enumerate(timed_shots):
        if idx > 0:
            sfx = sh.get("sfx") or ("click" if sh["type"] in ("browser_compare", "doc_highlight", "brand_outro") else "pop" if idx % 2 == 0 else "whoosh")
            if sfx != "none":
                cut_events.append((round(float(sh.get("start_s", 0.0)), 2), sfx))

    props = {
        "styleId": style_id,
        "formatId": format_id,
        "animStyle": anim_style,
        "customPalette": custom_palette,
        "lang": lang,
        "fps": fps,
        "totalDurationSec": total_dur,
        "shots": timed_shots,
        "words": aligned_words,
        "footer": "Pay & eligibility vary • Never pay to apply",
    }
    props_path = work / "studio_props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    silent_mp4 = work / "silent.mp4"
    import os as _os
    conc = str(max(2, min(4, _os.cpu_count() or 4)))
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    subprocess.run(
        [npx, "remotion", "render", "src/index.ts", "MotionStudio", str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=20", f"--concurrency={conc}", "--pixel-format=yuv420p", "--muted"],
        cwd=str(ENGINE),
        check=True,
        shell=(sys.platform == "win32"),
    )

    final_mp4 = work / out_name
    mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp", cut_events=cut_events)

    ff = check_rendered_mp4(final_mp4, min_dur=18.0, max_dur=96.0)
    if not ff["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff['defects']}")

    narration_txt = " ".join(str(a.get("display") or "") for a in acts)
    vqc = run_vision_qc(router, final_mp4, lang, work, narration=narration_txt)

    return {
        "mp4_path": final_mp4,
        "sheet_path": work / "qc_frames" / "contact_sheet.jpg",
        "duration_s": ff["duration_s"],
        "size_bytes": ff["size_bytes"],
        "voice_engine": f"{tts_res['engine']}:{tts_res['voice']}",
        "qc_score": vqc["score"],
        "cuts": len(timed_shots),
    }


def _build_smoke_shots(lang: str) -> list[dict]:
    is_si = lang == "si"
    is_hi = lang == "hi"
    return [
        {"id": "s01", "act": 0, "weight": 0.9, "type": "sticker_hook", "mode": "light", "transition": "hard", "sfx": "boom", "bg_word": "ONE LETTER", "badge": "FEB 2016", "headline": "ONE WRONG LETTER", "subtext": "ඩොලර් මිලියන 20ක් බේරුණා!" if is_si else ("Ek typo ne $20M bachaye!" if is_hi else "$20M saved by one typo!")},
        {"id": "s02", "act": 0, "weight": 1.1, "type": "stat_slam", "mode": "dark", "transition": "zoom-punch", "sfx": "pop", "bg_word": "$20 MILLION", "badge": "SAVED", "stat_value": "$20M", "stat_label": "එක වැරදි අකුරකින් බේරුණු මුදල" if is_si else ("Ek galat spelling se bache paise" if is_hi else "Saved by a single wrong letter")},
        {"id": "s03", "act": 1, "weight": 1.0, "type": "media_card", "mode": "light", "transition": "whip-left", "sfx": "whoosh", "bg_word": "SWIFT HACK", "badge": "FEB 2016 • HEIST", "media_query": "central bank architecture building", "media_kind": "photo", "headline": "බංග්ලාදේශ බැංකු SWIFT හැක් එක" if is_si else ("Bangladesh Bank SWIFT Hack" if is_hi else "Bangladesh Bank SWIFT Breach"), "highlight": "SWIFT"},
        {"id": "s04", "act": 1, "weight": 1.0, "type": "route_map", "mode": "dark", "transition": "flash", "sfx": "pop", "bg_word": "$81M ROUTE", "route_title": "FEB 2016 • WIRE ROUTE", "headline": "ඩොලර් මිලියන 81ක් ඇද්ද හැටි" if is_si else ("$81M kaise transfer hue" if is_hi else "How $81M Moved Overnight"), "nodes": [{"label": "DHAKA", "sub": "Origin", "tone": "neutral"}, {"label": "NEW YORK", "sub": "Fed Reserve", "tone": "neutral"}, {"label": "MANILA", "sub": "$81M Lost", "tone": "danger"}, {"label": "COLOMBO", "sub": "$20M Stopped", "tone": "accent"}]},
        {"id": "s05", "act": 2, "weight": 1.0, "type": "full_broll", "mode": "dark", "transition": "whip-up", "sfx": "whoosh", "badge": "NEXT TARGET", "media_query": "colombo city night skyline", "media_kind": "video", "headline": "ලංකාවේ NGO එකකට $20M" if is_si else ("Agla target $20M NGO transfer" if is_hi else "Next Target: $20M Wire to Sri Lanka"), "highlight": "$20M"},
        {"id": "s06", "act": 2, "weight": 0.9, "type": "split_impact", "mode": "light", "transition": "whip-right", "sfx": "boom", "headline": "ONE TINY ERROR", "subtext": "ඒත් එක පොඩි දෙයක් වැරදුණා" if is_si else ("Lekin ek chhoti galti ho gayi" if is_hi else "Then one tiny mistake hit")},
        {"id": "s07", "act": 3, "weight": 1.15, "type": "magnifier_scan", "clue": "Shalika Fandation", "mode": "light", "transition": "whip-left", "sfx": "click", "bg_word": "FANDATION", "doc_header": "SWIFT WIRE INSTRUCTION", "doc_excerpt": "Beneficiary: Shalika Fandation — Wire halted for manual review.", "doc_highlight": "Fandation", "subtext": "Foundation → Fandation අකුරෙන් transfer එකම නැවතුණා!" if is_si else ("Foundation ki jagah Fandation type hua!" if is_hi else "Misspelling Foundation as Fandation froze the transfer.")},
        {"id": "s08", "act": 3, "weight": 0.85, "type": "sticker_hook", "mode": "dark", "transition": "zoom-punch", "sfx": "pop", "bg_word": "HALTED", "badge": "1-SECOND CHECK", "headline": "TRANSFER HALTED", "subtext": "තත්පරයක Check එකක්!" if is_si else ("Ek second ka check!" if is_hi else "One second saved $20M!")},
        {"id": "s09", "act": 4, "weight": 1.1, "type": "browser_compare", "mode": "alert", "transition": "whip-up", "sfx": "click", "bg_word": "SCAM CHECK"},
        {"id": "s10", "act": 4, "weight": 1.0, "type": "shield_filter", "mode": "dark", "transition": "whip-left", "sfx": "boom", "bg_word": "GIGNILO", "badge": "GIGNILO • FREE JOB NETWORK"},
        {"id": "s11", "act": 5, "weight": 1.05, "type": "bot_card", "mode": "dark", "transition": "flash", "sfx": "pop", "bg_word": "@GIGNILOBOT"},
        {"id": "s12", "act": 5, "weight": 0.95, "type": "brand_outro", "mode": "dark", "transition": "zoom-punch", "sfx": "click", "bg_word": "GIGNILO"},
    ]


def run_smoke_agent(db: TursoDB, lang: str = "si", style: str = "tactile_editorial", fps: int = 30, voice: str = "auto", allow_edge_fallback: bool | None = None) -> None:
    router = RelayRouter(db)
    sample = json.loads((ROOT / "factory" / "samples" / f"phase1_{lang}.json").read_text(encoding="utf-8"))
    style_id = _pick_rotated_style(db, style, f"smoke_{lang}", ist_today())
    work = OUT / f"v15_smoke_{lang}_{style_id}"
    out_name = f"gignilo_v15_smoke_{lang}.mp4"

    res = _render_motion_studio_bundle(
        db,
        router,
        lang=lang,
        style_id=style_id,
        acts=sample["acts"],
        shots=_build_smoke_shots(lang),
        work=work,
        out_name=out_name,
        fps=fps,
        voice=voice,
        story_topic="2016 Bangladesh Bank SWIFT Heist",
        allow_edge_fallback=allow_edge_fallback,
    )
    tag = f"v-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}"
    up = upload_to_media_release(res["mp4_path"], tag=tag, asset_name=out_name)
    if res["sheet_path"].exists():
        upload_to_media_release(res["sheet_path"], tag=tag, asset_name=f"qc_v15_{lang}.jpg")
    print(f"✅ V15 STUDIO SMOKE COMPLETE: {out_name} | {res['duration_s']}s | Cuts={res['cuts']} | Style={style_id} | Voice={res['voice_engine']} | QC={res['qc_score']} | Uploaded={up.get('uploaded')}")


def run_autonomous_agent_episode(db: TursoDB, slot: str, style: str = "auto", fps: int = 30, voice: str = "auto", allow_edge_fallback: bool | None = None, fmt: str = "auto", skip_if_ready: bool = False) -> dict:
    if slot == "tt_in":
        slot = "yt_in"
    router = RelayRouter(db)
    tdate = ist_today()
    if skip_if_ready and db.enabled:
        existing = db.execute("SELECT id, asset_name FROM vf_videos WHERE slot_key = ? AND target_date = ? AND status IN ('ready','uploaded') LIMIT 1", [slot, tdate])
        if existing:
            log.info("Slot '%s' already ready/uploaded for %s (video #%s) — skipping!", slot, tdate, existing[0]["id"])
            return {"slot": slot, "skipped": True, "video_id": existing[0]["id"], "asset_name": existing[0].get("asset_name", "")}
    region = "lk" if "lk" in slot else ("in" if "in" in slot else "ww")
    lang = "si" if region == "lk" else ("hi" if region == "in" else "en")
    genre, lane = pick_genre_and_lane(slot, tdate)
    hook_arch = pick_hook_archetype(db, slot, genre)
    style_id = _pick_rotated_style(db, style, slot, tdate)
    # Rotate across all 6 completely different structural Video Formats (prime-stride over total renders + slot)!
    tot_v = 0
    if db.enabled:
        try:
            rr = db.execute("SELECT COUNT(*) AS c FROM vf_videos")
            tot_v = int(rr[0]["c"] or 0) if rr else 0
        except Exception:
            pass
    slot_f_off = {"tt_lk": 0, "tt_lk_pm": 2, "yt_in": 1, "yt_in_pm": 4, "yt_gl": 3, "tt_gl": 5, "ig_in": 2}.get(slot, 0)
    format_id = fmt if fmt in FORMAT_ARCHETYPES else FORMAT_ARCHETYPES[(tot_v + slot_f_off) % len(FORMAT_ARCHETYPES)]
    log.info("V17 Creative Direction: format=%s | base_style=%s | slot=%s", format_id, style_id, slot)

    # 1. V22 Country-Matched Live Trends + AI Viral Entertainment Story Selector!
    facts = []
    if db.enabled:
        # Step A: Pull fresh LIVE REGIONAL TRENDS strictly for THIS country first (SL -> LK, India -> IN, Global -> WW)!
        local_trends = db.execute(
            "SELECT * FROM vf_source_facts WHERE title LIKE '[TREND]%' AND region = ? AND used <= 0 AND length(extract) >= 450 ORDER BY used ASC, id DESC LIMIT 4",
            [region],
        )
        local_stories = db.execute(
            "SELECT * FROM vf_source_facts WHERE region = ? AND used < 30 AND length(extract) >= 450 ORDER BY used ASC, RANDOM() LIMIT 4",
            [region],
        )
        genre_stories = db.execute(
            "SELECT * FROM vf_source_facts WHERE genre = ? AND (region = ? OR region = 'ww') AND used < 30 AND length(extract) >= 450 ORDER BY (region = ?) DESC, used ASC, RANDOM() LIMIT 5",
            [genre, region, region],
        )
        if len(local_trends) == 0 or len(genre_stories) < 3:
            log.info("V22 Trend Radar: discovering fresh live %s trends & '%s' viral stories...", region.upper(), genre)
            harvest_facts(db, limit_wiki=16, region=region, genre_hint=genre, include_trends=(len(local_trends) == 0))
            local_trends = db.execute(
                "SELECT * FROM vf_source_facts WHERE title LIKE '[TREND]%' AND region = ? AND used <= 0 AND length(extract) >= 450 ORDER BY used ASC, id DESC LIMIT 4",
                [region],
            )
            local_stories = db.execute(
                "SELECT * FROM vf_source_facts WHERE region = ? AND used < 30 AND length(extract) >= 450 ORDER BY used ASC, RANDOM() LIMIT 4",
                [region],
            )
            genre_stories = db.execute(
                "SELECT * FROM vf_source_facts WHERE genre = ? AND (region = ? OR region = 'ww') AND used < 30 AND length(extract) >= 450 ORDER BY (region = ?) DESC, used ASC, RANDOM() LIMIT 5",
                [genre, region, region],
            )

        seen_ids: set = set()
        pool: list[dict] = []
        for row in (local_trends[:3] + local_stories[:3] + genre_stories[:5]):
            if row["id"] not in seen_ids:
                seen_ids.add(row["id"])
                pool.append(row)

        # Step B: AI Viral Entertainment Gate — pick the #1 MOST VIRAL, ENTERTAINING, RELATABLE story for THIS country!
        if len(pool) >= 2:
            try:
                country_name = {"lk": "Sri Lanka (TikTok/Shorts audience)", "in": "India (YouTube Shorts/Reels audience)", "ww": "Global English (TikTok/Shorts audience)"}[region]
                cand_lines = "\n".join(
                    f"{idx}: [{c.get('region','ww').upper()} | {c.get('genre','')}] {c.get('title','')} — {str(c.get('extract',''))[:140]}"
                    for idx, c in enumerate(pool[:8])
                )
                pick_res = router.complete_messages(
                    "storyboard",
                    [
                        {
                            "role": "system",
                            "content": (
                                "You are a Viral TikTok/Shorts Programming Director. Pick the ONE candidate index that will get the "
                                "HIGHEST views, shares, and watch-time for the target country RIGHT NOW. "
                                "STRONGLY PREFER: fresh [TREND] topics matching the country, exciting cricket/sports moments, shocking mysteries, "
                                "bizarre true history, mind-blowing science/nature, true crime, or local heritage/temples. "
                                "REJECT dry textbook genealogy, obscure academic articles, or boring mythology nobody cares about! "
                                'Return ONLY JSON: {"best_idx": 0, "reason": "short"}'
                            ),
                        },
                        {"role": "user", "content": f"TARGET AUDIENCE: {country_name}\n\nCANDIDATES:\n{cand_lines}\n\nWhich single index (0..{min(7, len(pool)-1)}) is MOST viral & entertaining? JSON only."},
                    ],
                    expect_json=True,
                    temperature=0.2,
                    use_cache=False,
                )
                b_idx = int((pick_res.get("json") or {}).get("best_idx", 0))
                if 0 <= b_idx < len(pool):
                    best = pool.pop(b_idx)
                    pool.insert(0, best)
                    log.info("V22 AI Viral Selector picked [%s]: '%s' (%s)", region.upper(), best.get("title"), str((pick_res.get("json") or {}).get("reason", ""))[:70])
            except Exception as e:
                log.debug("AI Viral Selector skipped: %s", str(e)[:90])
        facts = pool
        if not facts:
            facts = db.execute("SELECT * FROM vf_source_facts WHERE used < 50 AND length(extract) >= 450 ORDER BY used ASC, RANDOM() LIMIT 6")
    jobs = select_and_reserve_jobs(db, region, lane, slot, limit=2) if db.enabled else []

    chosen_script, chosen_fact = None, None
    for cand in facts[:4]:
        try:
            sc = write_and_verify_script(router, cand, jobs, lang=lang, region=region, genre=genre, hook_archetype=hook_arch)
        except Exception as e:
            log.warning("Candidate '%s' skipped: %s", cand.get("title"), str(e)[:120])
            continue
        th = compute_topic_hash(f"{lang}|{sc.get('primary_entity', cand['title'])}", sc.get("era_or_year", ""))
        ok_mem, _ = check_story_collision(db, th, sc.get("entity_keys") or [], sc.get("hook_line") or "")
        if ok_mem:
            chosen_script, chosen_fact = sc, cand
            break
    if not chosen_script or not chosen_fact:
        raise RuntimeError(f"No valid script produced for {slot}")

    # 2. AI Creative Director plans unique Format + Story-Matched Palette + 15-17 diverse cuts!
    shots, creative_meta = plan_studio_shots(router, chosen_script, style_id, jobs, lang=lang, region=region, format_id=format_id)

    work = OUT / f"v15_{tdate}_{slot}"
    out_name = f"gignilo_{slot}_{tdate}.mp4"
    res = _render_motion_studio_bundle(
        db,
        router,
        lang=lang,
        style_id=style_id,
        acts=chosen_script["acts"],
        shots=shots,
        work=work,
        out_name=out_name,
        fps=fps,
        voice=voice,
        source_url=str(chosen_fact.get("url") or ""),
        story_topic=str(chosen_fact.get("title") or ""),
        allow_edge_fallback=allow_edge_fallback,
        format_id=creative_meta["format_id"],
        anim_style=creative_meta["anim_style"],
        custom_palette=creative_meta.get("custom_palette"),
    )

    tag = f"v-{tdate.replace('-', '')}"
    up = upload_to_media_release(res["mp4_path"], tag=tag, asset_name=out_name)
    cover_url = ""
    if res["sheet_path"].exists():
        cup = upload_to_media_release(res["sheet_path"], tag=tag, asset_name=f"cover_{slot}_{tdate}.jpg")
        cover_url = cup.get("download_url") or ""

    pack = generate_video_social_pack(router, chosen_script, slot_key=slot, lang=lang, link_code=f"{slot}_01")
    if db.enabled:
        th = compute_topic_hash(f"{lang}|{chosen_script.get('primary_entity', chosen_fact['title'])}", chosen_script.get("era_or_year", ""))
        db.execute(
            "INSERT OR IGNORE INTO story_memory (topic_hash, entity_keys, genre, hook_archetype, hook_text, hook_sig, source_id, account, lang, featured_job_ids, status, used_on) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'rendered', ?)",
            [th, json.dumps(chosen_script.get("entity_keys") or []), genre, hook_arch, chosen_script.get("hook_line", ""), compute_simhash64(chosen_script.get("hook_line", "")), chosen_fact["id"], slot, lang, json.dumps([j["id"] for j in jobs]), tdate],
        )
        db.execute("UPDATE vf_source_facts SET used = CASE WHEN used < 0 THEN 1 ELSE used + 1 END WHERE id = ?", [chosen_fact["id"]])
        db.execute("UPDATE vf_videos SET status='voided' WHERE slot_key=? AND target_date=? AND status NOT IN ('voided','failed')", [slot, tdate])
        script_meta = dict(chosen_script)
        script_meta["_studio"] = {"format_id": creative_meta["format_id"], "style_id": style_id, "cuts": res["cuts"]}
        db.execute(
            "INSERT INTO vf_videos (slot_key, target_date, status, genre, script_json, voice_engine, qc_score, mp4_url, release_tag, asset_name, cover_url, duration_s, size_bytes, ready_at) VALUES (?, ?, 'ready', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))",
            [slot, tdate, f"{genre} • {creative_meta['format_id']}", json.dumps(script_meta, ensure_ascii=False), res["voice_engine"], res["qc_score"], up.get("api_url") or up.get("download_url") or "", tag, out_name, cover_url, res["duration_s"], res["size_bytes"]],
        )
        vrows = db.execute("SELECT id FROM vf_videos WHERE slot_key=? AND target_date=? AND status='ready' ORDER BY id DESC LIMIT 1", [slot, tdate])
        vid_id = int(vrows[0]["id"]) if vrows else None
        db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [slot, tdate])
        db.execute(
            "INSERT INTO vf_posts (video_id, slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, ?, 'video_post', ?, ?, ?, ?, ?, 'ready')",
            [vid_id, slot, tdate, pack["title"], pack["caption"], pack["pinned_comment"], pack["hashtags"], pack["tracked_url"]],
        )

    print(f"✅ V19 STUDIO LIVE COMPLETE: {out_name} | {res['duration_s']}s | Cuts={res['cuts']} | Format={creative_meta['format_id']} | Style={style_id} | Voice={res['voice_engine']} | QC={res['qc_score']} | Uploaded={up.get('uploaded')}")
    return {"slot": slot, "skipped": False, "asset_name": out_name, "duration_s": res["duration_s"], "format_id": creative_meta["format_id"], "style_id": style_id, "qc_score": res["qc_score"]}


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="GIGNILO V15 Permanent Tactile Motion Studio")
    p.add_argument("--mode", choices=["smoke_agent", "produce_agent"], default="smoke_agent")
    p.add_argument("--slot", default="tt_lk")
    p.add_argument("--lang", choices=["si", "hi", "en"], default="si")
    p.add_argument("--style", default="auto")
    p.add_argument("--format", default="auto")
    p.add_argument("--voice", default="auto")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--allow-edge-fallback", action="store_true")
    p.add_argument("--skip-if-ready", action="store_true")
    args = p.parse_args()

    db = TursoDB()
    allow_edge = True if args.allow_edge_fallback else None
    if args.mode == "smoke_agent":
        run_smoke_agent(db, lang=args.lang, style=args.style, fps=args.fps, voice=args.voice, allow_edge_fallback=allow_edge)
    else:
        run_autonomous_agent_episode(db, slot=args.slot, style=args.style, fps=args.fps, voice=args.voice, allow_edge_fallback=allow_edge, fmt=args.format, skip_if_ready=args.skip_if_ready)


if __name__ == "__main__":
    main()
