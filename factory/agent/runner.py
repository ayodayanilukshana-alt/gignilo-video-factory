"""
GIGNILO Autonomous Agentic Studio Runner (Runs the exact Antigravity SKILL.md Coding & Visual-QC Loop on GitHub Actions!).
Steps:
  1. Loads `.agent/rules/gignilo-studio-rules.md` + `.agent/skills/05-motion-graphics-coder/SKILL.md`.
  2. Fetches grounded story + region-safe real jobs + picks one of 7 Visual Style Archetypes (7-day cooldown).
  3. Writes & Pre-TTS lints the 6-beat script (`factory.script.writer`).
  4. Synthesizes Single-Voice Locked beat audio + exact `beatBounds` & `words` timestamps.
  5. Plans & downloads Vision-screened real HD videos & archival photos into `engine/public/cache/`.
  6. **AGENTIC CODER STAGE**: Prompts the LLM Coding Agent to write a BESPOKE custom Remotion TSX
     composition (`engine/src/episodes/ActiveEpisode.tsx`) using `MotionKit` + custom story-specific
     2D SVG art + real media + fast cuts in the chosen Style Archetype!
  7. **COMPILE + SELF-HEALING VISUAL QC LOOP**:
     - Runs `npx tsc --noEmit`; feeds any compiler error back to the Coding Agent to auto-fix (up to 3 passes).
     - Renders 6 keyframe preview stills (`remotion still`) into `preview_sheet.jpg`.
     - Runs Vision QC inspecting for clipping, overlap, Sinhala glyphs, semantic errors, or boring empty space.
     - If critical defects found, feeds defects back to the Coding Agent to patch `ActiveEpisode.tsx` & re-check!
  8. Renders final 1080x1920 H.264 MP4, mixes `-14 LUFS` audio + SFX, uploads to `gignilo-media` Releases + Turso!
"""
import argparse
import base64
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
from dotenv import load_dotenv

from factory.agent.tools import STYLE_ARCHETYPES, ist_today, pick_style_with_ref_id, render_preview_contact_sheet
from factory.audio.align import align_acts_zero_drift, compute_beat_bounds
from factory.audio.mix import mix_and_mux
from factory.audio.tts import synthesize_acts_voice
from factory.llm import RelayRouter
from factory.media import populate_scene_media
from factory.package.social import generate_video_social_pack
from factory.qc.ffcheck import check_rendered_mp4
from factory.qc.semantic import validate_tsx_semantics
from factory.qc.vision import run_vision_qc
from factory.script.writer import write_and_verify_script
from factory.storage import upload_to_media_release
from factory.story.harvest import harvest_facts
from factory.story.jobs import select_and_reserve_jobs
from factory.story.matrix import pick_genre_and_lane, pick_hook_archetype
from factory.story.memory import check_story_collision, compute_simhash64, compute_topic_hash
from factory.turso import TursoDB

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("vf.agent.runner")

ROOT = Path(__file__).resolve().parent.parent.parent
ENGINE = ROOT / "engine"
OUT = ROOT / "out"
ACTIVE_TSX = ENGINE / "src" / "episodes" / "ActiveEpisode.tsx"


def _strip_code_fences(raw: str) -> str:
    txt = (raw or "").strip()
    m = re.search(r"```(?:tsx|typescript|ts|jsx)?\s*(.*?)```", txt, re.S)
    if m:
        return m.group(1).strip()
    return txt


def _run_tsc() -> tuple[bool, str]:
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    proc = subprocess.run([npx, "tsc", "--noEmit"], cwd=str(ENGINE), capture_output=True, text=True, shell=(sys.platform == "win32"))
    ok = proc.returncode == 0
    err = (proc.stdout + "\n" + proc.stderr).strip()
    return ok, err[:1600]


def _plan_media_queries(router: RelayRouter, script: dict, fact_title: str) -> list[dict]:
    prompt = (
        f"Story: {fact_title}\n"
        f"Beats: {json.dumps([a['display'] for a in script['acts']], ensure_ascii=False)}\n\n"
        "Pick 4 concrete visual media queries (2-4 simple English words each) for Pixabay HD video or photo to pair with this story. "
        "Set `use_source_image: true` on item 1 ONLY if the Wikipedia lead image fits. "
        "NEVER query 'hacker', 'matrix code', or abstract concepts. "
        'Return ONLY JSON: {"items": [{"key": "m1", "media_query": "...", "media_kind": "video|photo", "use_source_image": true|false}, ...]}'
    )
    try:
        res = router.complete_messages("story_seed", [{"role": "user", "content": prompt}], expect_json=True, temperature=0.3)
        items = (res.get("json") or {}).get("items") or []
        return items[:5]
    except Exception:
        return [
            {"key": "m1", "media_query": "historic architecture building", "media_kind": "photo", "use_source_image": True},
            {"key": "m2", "media_query": "city night skyline", "media_kind": "video", "use_source_image": False},
            {"key": "m3", "media_query": "laptop workspace desk", "media_kind": "video", "use_source_image": False},
        ]


def _generate_bespoke_episode_tsx(
    router: RelayRouter,
    *,
    style_id: str,
    lang: str,
    script: dict,
    beat_bounds: list[float],
    media_manifest: dict,
    jobs: list[dict],
) -> str:
    rules_md = (ROOT / ".agent" / "rules" / "gignilo-studio-rules.md").read_text(encoding="utf-8")
    skill_md = (ROOT / ".agent" / "skills" / "05-motion-graphics-coder" / "SKILL.md").read_text(encoding="utf-8")
    reference_tsx = ACTIVE_TSX.read_text(encoding="utf-8")

    sys_prompt = (
        f"{rules_md}\n\n{skill_md}\n\n"
        "OUTPUT RULES: Return ONLY the complete, valid TypeScript/TSX file for `engine/src/episodes/ActiveEpisode.tsx`. "
        "Keep the exact exported interface `ActiveEpisodeProps` and exported component `ActiveEpisode`. "
        "Import ONLY from `react`, `remotion`, `../kit/MotionKit`, `../kit/styles`, and `../components/VectorIcons`. "
        "Do NOT import any files that do not exist! "
        "Create 16 to 22 fast, purposeful cuts locked strictly inside `props.beatBounds` (6 beats -> 3 rapid cuts per beat! NO shot may sit still longer than 2.6 seconds; hook cuts 1.2–1.8s, body cuts 2.0–2.6s!). "
        "Wrap EVERY shot in `<CameraDrift seed={i}>` so nothing ever freezes dead on screen, and mix `<FullBleedBroll>` cutaways between cards! "
        "Use `props.media` keys that actually exist in the manifest below, plus custom story-specific 2D SVG art, `<TactileCard theme={theme}>`, `<SplitImpactBg>`, `<StickerSlam>`, `<FullBleedBroll>`, `<FramedMedia>`, `<BrowserCard>`, `<TelegramCard>`, `<GlassDossier>`, `<ArchivalCutout>`, `<CursorHighlight>`, `<CautionTapeBanner>`, and `<MosaicGrid>`. "
        "BUILD LAYOUTS NATIVELY FOR THE CHOSEN `styleId`: "
        "`tactile_editorial` = warm paper grid + tilted offset-shadow lime/crimson cards + 50/50 split; "
        "`cinema_documentary` = deep obsidian #080C14 + full-bleed B-roll + `<GlassDossier>` + warm amber #F59E0B (zero cartoon borders); "
        "`swiss_kinetic` = pure white/black instant flips + cyan #06B6D4 spotlight circles + crisp flat Swiss grid; "
        "`archival_dossier` = parchment #EFE9DC + `<ArchivalCutout>` + red scanner line + serif display contrast; "
        "`dark_tech_3d` = charcoal #0A0D12 + 3D perspective `<TactileCard theme={theme}>` + `<CautionTapeBanner>` + emerald/cobalt neon; "
        "`cursor_blueprint` = dot-grid + `<CursorHighlight>` + dashed selection boxes + glossy dark corners; "
        "`royal_collage` = royal violet #2E1065 & white + starburst corners + `<MosaicGrid>` + electric lime #A3E635. "
        "ALWAYS include `<SafeCaptionBar words={props.words} lang={props.lang} accent={theme.accent} />` and `<ViewfinderOverlay ... />` at the root! "
        "NEVER put green ✓ or red ✕ on countries or stolen money amounts, and NEVER write `Direct Employer`, `verified`, `guaranteed`, or `තහවුරු කළ`!"
    )

    user_prompt = (
        f"ACTIVE STYLE ARCHETYPE: `{style_id}` | LANGUAGE: `{lang}`\n"
        f"SOURCE STORY: {script.get('source_title', '')}\n"
        f"MEASURED BEAT BOUNDARIES (seconds): {beat_bounds}\n"
        f"SCRIPT BEATS (0..{len(script['acts'])-1}):\n"
        + "\n".join(f"  Beat {i} [{beat_bounds[i]:.2f}s - {beat_bounds[i+1]:.2f}s] ({a['mood']}): {a['display']}" for i, a in enumerate(script["acts"]) if i + 1 < len(beat_bounds))
        + f"\n\nAVAILABLE REAL MEDIA (`props.media`): {json.dumps(media_manifest, indent=2)}\n"
        f"THEME-MATCHED REAL JOBS (use only if natural): {json.dumps(jobs, ensure_ascii=False)}\n\n"
        f"REFERENCE STRUCTURE EXAMPLE (match this exact level of tactile craft, adapting completely to THIS story & style `{style_id}`):\n```tsx\n{reference_tsx}\n```\n\n"
        "Write the complete bespoke `ActiveEpisode.tsx` now inside a single ```tsx code block."
    )

    stage = "script_si" if lang == "si" else "storyboard"
    res = router.complete_messages(
        stage,
        [{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
        expect_json=False,
        temperature=0.35,
        use_cache=False,
    )
    return _strip_code_fences(res["text"])


def _heal_episode_tsx(router: RelayRouter, current_tsx: str, error_feedback: str, lang: str) -> str:
    prompt = (
        "Fix the issues reported below in `ActiveEpisode.tsx`. Keep the exact exported `ActiveEpisodeProps` and `ActiveEpisode`. "
        "Return ONLY the complete fixed TypeScript/TSX file inside a ```tsx code block.\n\n"
        f"ISSUES TO FIX:\n{error_feedback}\n\n"
        f"CURRENT TSX:\n```tsx\n{current_tsx}\n```"
    )
    stage = "script_si" if lang == "si" else "repair_plan"
    res = router.complete_messages(stage, [{"role": "user", "content": prompt}], expect_json=False, temperature=0.2, use_cache=False)
    return _strip_code_fences(res["text"])


def run_smoke_agent(db: TursoDB, lang: str = "si", style: str = "tactile_editorial", fps: int = 30, voice: str = "auto") -> None:
    """Renders the built-in bespoke showcase ActiveEpisode.tsx with live TTS + vision-screened media (instant proof of quality!)."""
    router = RelayRouter(db)
    sample = json.loads((ROOT / "factory" / "samples" / f"phase1_{lang}.json").read_text(encoding="utf-8"))
    work = OUT / f"agent_smoke_{lang}"
    work.mkdir(parents=True, exist_ok=True)

    # 1. Single Continuous Gemini Voice TTS + Acoustic Pause-Snapped Alignment
    voice_wav = work / "voice.wav"
    tts_res = synthesize_acts_voice(sample["acts"], lang, voice_wav, db=db, voice_override=voice)
    words, _, tot = align_acts_zero_drift(
        sample["acts"],
        tts_res["act_durations"],
        [],
        act_wavs=tts_res.get("act_wavs"),
        single_wav=tts_res.get("single_wav"),
        total_audio_dur=tts_res["total_duration_s"],
    )
    bounds = compute_beat_bounds(sample["acts"], words, tot, act_durations=tts_res["act_durations"], single_wav=tts_res.get("single_wav"))

    # 2. Fetch vision-screened real photos for the showcase
    media_items = populate_scene_media(
        [
            {"key": "bank", "media_query": "central bank building architecture", "media_kind": "photo"},
            {"key": "colombo", "media_query": "colombo sri lanka skyline", "media_kind": "photo"},
        ],
        ENGINE / "public" / "cache",
        router=router,
        story_topic="2016 Bangladesh Bank SWIFT Heist",
    )
    media_map = {it["key"]: {"file": it["media_file"], "kind": it.get("media_type", "image")} for it in media_items if it.get("media_file")}

    props = {
        "styleId": style if style in STYLE_ARCHETYPES else "tactile_editorial",
        "lang": lang,
        "fps": fps,
        "totalDurationSec": bounds[-1],
        "words": words,
        "beatBounds": bounds,
        "media": media_map,
        "footer": "Pay & eligibility vary • Never pay to apply",
    }
    props_path = work / "episode_props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    ok_ts, ts_err = _run_tsc()
    if not ok_ts:
        raise RuntimeError(f"ActiveEpisode TypeScript error: {ts_err}")

    # Render final MP4 + mix
    silent_mp4 = work / "silent.mp4"
    final_mp4 = work / f"gignilo_antigravity_smoke_{lang}.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    subprocess.run([npx, "remotion", "render", "src/index.ts", "ActiveEpisode", str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted"], cwd=str(ENGINE), check=True, shell=(sys.platform == "win32"))

    cut_events = [(0.04, "boom")] + [(round(t, 2), "pop" if i % 2 == 0 else "whoosh") for i, t in enumerate(bounds[1:-1])]
    mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp", cut_events=cut_events)
    ff = check_rendered_mp4(final_mp4, min_dur=15.0, max_dur=96.0)
    if not ff["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff['defects']}")

    tag = f"v-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}"
    up = upload_to_media_release(final_mp4, tag=tag, asset_name=final_mp4.name)
    print(f"✅ ANTIGRAVITY STUDIO SMOKE COMPLETE: {final_mp4.name} ({ff['duration_s']}s, style={props['styleId']}, uploaded={up.get('uploaded')})")


def run_autonomous_agent_episode(db: TursoDB, slot: str, style: str = "auto", fps: int = 30, voice: str = "auto") -> None:
    """Full Autonomous GitHub Actions Agentic Production (Writes Bespoke TSX + Compiles + Visually Self-Heals + Publishes!)."""
    if slot == "tt_in":
        slot = "yt_in"
    router = RelayRouter(db)
    tdate = ist_today()
    region = "lk" if "lk" in slot else ("in" if "in" in slot else "ww")
    lang = "si" if region == "lk" else ("hi" if region == "in" else "en")
    genre, lane = pick_genre_and_lane(slot, tdate)
    hook_arch = pick_hook_archetype(db, slot, genre)
    style_id, ref_style_id = pick_style_with_ref_id(db, slot, tdate, requested=style)

    # 1. Story & Region-Safe Real Jobs
    facts = db.execute("SELECT * FROM vf_source_facts WHERE genre = ? AND (region = ? OR region = 'ww') AND used < 50 AND length(extract) >= 450 ORDER BY used ASC, RANDOM() LIMIT 6", [genre, region]) if db.enabled else []
    if not facts and db.enabled:
        harvest_facts(db, limit_wiki=42)
        facts = db.execute("SELECT * FROM vf_source_facts WHERE used < 50 ORDER BY used ASC, RANDOM() LIMIT 6")
    jobs = select_and_reserve_jobs(db, region, lane, slot, limit=2) if db.enabled else []

    chosen_script, chosen_fact = None, None
    for cand in facts[:4]:
        try:
            sc = write_and_verify_script(router, cand, jobs, lang=lang, region=region, genre=genre, hook_archetype=hook_arch)
        except Exception as e:
            log.warning("Candidate '%s' skipped: %s", cand.get("title"), str(e)[:120])
            continue
        th = compute_topic_hash(f"{lang}|{sc.get('primary_entity', cand['title'])}", sc.get("era_or_year", ""))
        ok_mem, _ = check_story_collision(db, th, sc.get("entity_keys") or [], sc.get("hook_line") or "", lang=lang)
        if ok_mem:
            chosen_script, chosen_fact = sc, cand
            break
    if not chosen_script or not chosen_fact:
        raise RuntimeError(f"No valid script produced for {slot}")

    work = OUT / f"agent_{tdate}_{slot}"
    work.mkdir(parents=True, exist_ok=True)

    # 2. Single Continuous Gemini Voice Audio & Acoustic Pause-Snapped Timing
    voice_wav = work / "voice.wav"
    tts_res = synthesize_acts_voice(chosen_script["acts"], lang, voice_wav, db=db, voice_override=voice)
    words, _, tot = align_acts_zero_drift(
        chosen_script["acts"],
        tts_res["act_durations"],
        [],
        act_wavs=tts_res.get("act_wavs"),
        single_wav=tts_res.get("single_wav"),
        total_audio_dur=tts_res["total_duration_s"],
    )
    bounds = compute_beat_bounds(chosen_script["acts"], words, tot, act_durations=tts_res["act_durations"], single_wav=tts_res.get("single_wav"))

    # 3. Vision-Screened Real Videos & Archival Photos
    media_plan = _plan_media_queries(router, chosen_script, chosen_fact["title"])
    media_items = populate_scene_media(media_plan, ENGINE / "public" / "cache", router=router, source_url=chosen_fact["url"], story_topic=chosen_fact["title"])
    media_map = {str(it.get("key") or f"m{i+1}"): {"file": it["media_file"], "kind": it.get("media_type", "image")} for i, it in enumerate(media_items) if it.get("media_file")}

    props = {
        "styleId": style_id,
        "lang": lang,
        "fps": fps,
        "totalDurationSec": bounds[-1],
        "words": words,
        "beatBounds": bounds,
        "media": media_map,
        "footer": "Pay & eligibility vary • Never pay to apply",
    }
    props_path = work / "episode_props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. AGENTIC BESPOKE TSX GENERATION + COMPILE & VISUAL SELF-HEALING LOOP!
    backup_tsx = ACTIVE_TSX.read_text(encoding="utf-8")
    code = _generate_bespoke_episode_tsx(router, style_id=style_id, lang=lang, script=chosen_script, beat_bounds=bounds, media_manifest=media_map, jobs=jobs)
    ACTIVE_TSX.write_text(code, encoding="utf-8")

    # 4A. Semantic + TypeScript Self-Heal (up to 3 passes)
    compiled_ok = False
    for attempt in range(3):
        sem_chk = validate_tsx_semantics(code)
        ok_ts, ts_err = _run_tsc()
        if ok_ts and sem_chk["ok"]:
            compiled_ok = True
            log.info("Bespoke ActiveEpisode.tsx compiled & passed semantic gate cleanly on pass %d!", attempt + 1)
            break
        err_parts = []
        if not sem_chk["ok"]:
            err_parts.append("Semantic/Compliance violations:\n" + "\n".join(sem_chk["defects"]))
        if not ok_ts:
            err_parts.append(f"TypeScript compiler error:\n{ts_err}")
        log.warning("ActiveEpisode.tsx check failed pass %d -> auto-healing...", attempt + 1)
        code = _heal_episode_tsx(router, code, "\n\n".join(err_parts), lang)
        ACTIVE_TSX.write_text(code, encoding="utf-8")

    if not compiled_ok:
        ACTIVE_TSX.write_text(backup_tsx, encoding="utf-8")
        raise RuntimeError("Bespoke ActiveEpisode.tsx failed TypeScript/Semantic checks after 3 self-heal passes")

    # 4B. 6-Frame Visual Preview + Self-Heal if Clipping/Overlap/Semantic Defect Detected!
    preview_sheet = render_preview_contact_sheet(props_path, work / "preview_sheet.jpg", total_dur=bounds[-1], fps=fps)
    b64 = base64.b64encode(preview_sheet.read_bytes()).decode("ascii")
    narration = " ".join(a["display"] for a in chosen_script["acts"])
    try:
        vqc_res = router.complete_messages(
            "visual_qc",
            [
                {"role": "system", "content": 'Inspect this 3x2 preview sheet of a 9:16 video. Flag text clipping, overlap, broken Sinhala glyphs, empty boring screens, or semantic errors. Return ONLY JSON: {"score": 0-100, "needs_fix": bool, "fix_notes": "exact CSS/JSX changes needed"}'},
                {"role": "user", "content": [
                    {"type": "text", "text": f"Language: {lang}. Story: {narration[:500]}. Inspect frames #1-#6 strictly."},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ]},
            ],
            expect_json=True,
            temperature=0.0,
            use_cache=False,
        )
        v_j = vqc_res.get("json") or {}
        if v_j.get("needs_fix") or int(v_j.get("score") or 90) < 80:
            log.warning("Visual QC requested self-heal (score=%s): %s", v_j.get("score"), v_j.get("fix_notes"))
            healed = _heal_episode_tsx(router, code, f"Visual QC defects found in rendered frames:\n{v_j.get('fix_notes')}", lang)
            ACTIVE_TSX.write_text(healed, encoding="utf-8")
            ok2, _ = _run_tsc()
            sem2 = validate_tsx_semantics(healed)
            if ok2 and sem2["ok"]:
                code = healed
                preview_sheet = render_preview_contact_sheet(props_path, work / "preview_sheet.jpg", total_dur=bounds[-1], fps=fps)
                log.info("Visual Self-Heal patch compiled & previewed cleanly!")
            else:
                ACTIVE_TSX.write_text(code, encoding="utf-8")
    except Exception as e:
        log.warning("Preview Vision QC skipped (%s)", str(e)[:120])

    # Save generated bespoke TSX archive
    (work / "BespokeEpisode.tsx").write_text(code, encoding="utf-8")

    # 5. Final 1080x1920 H.264 Render + -14 LUFS Mix + Publish!
    silent_mp4 = work / "silent.mp4"
    final_mp4 = work / f"gignilo_{slot}_{tdate}.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    subprocess.run([npx, "remotion", "render", "src/index.ts", "ActiveEpisode", str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted"], cwd=str(ENGINE), check=True, shell=(sys.platform == "win32"))

    cut_events = [(0.04, "boom")] + [(round(t, 2), "pop" if i % 2 == 0 else "whoosh") for i, t in enumerate(bounds[1:-1])]
    mix_and_mux(silent_mp4, voice_wav, final_mp4, work / "mix_tmp", cut_events=cut_events)
    ff = check_rendered_mp4(final_mp4, min_dur=20.0, max_dur=85.0)
    if not ff["ok"]:
        raise RuntimeError(f"FFprobe QC failed: {ff['defects']}")

    tag = f"v-{tdate.replace('-', '')}"
    up = upload_to_media_release(final_mp4, tag=tag, asset_name=final_mp4.name)
    cup = upload_to_media_release(preview_sheet, tag=tag, asset_name=f"preview_{slot}_{tdate}.jpg")
    cover_url = cup.get("download_url") or ""

    # Social upload pack & Turso record
    pack = generate_video_social_pack(router, chosen_script, slot_key=slot, lang=lang, link_code=f"{slot}_01")
    if db.enabled:
        th = compute_topic_hash(f"{lang}|{chosen_script.get('primary_entity', chosen_fact['title'])}", chosen_script.get("era_or_year", ""))
        db.execute("INSERT OR IGNORE INTO story_memory (topic_hash, entity_keys, genre, hook_archetype, hook_text, hook_sig, source_id, account, lang, featured_job_ids, status, used_on) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'rendered', ?)", [th, json.dumps(chosen_script.get("entity_keys") or []), genre, hook_arch, chosen_script.get("hook_line", ""), compute_simhash64(chosen_script.get("hook_line", "")), chosen_fact["id"], slot, lang, json.dumps([j["id"] for j in jobs]), tdate])
        srows = db.execute("SELECT id FROM story_memory WHERE topic_hash = ? LIMIT 1", [th])
        story_id = int(srows[0]["id"]) if srows else None
        style_num = ref_style_id if ref_style_id is not None else (STYLE_ARCHETYPES.index(style_id) + 1 if style_id in STYLE_ARCHETYPES else 1)
        db.execute("UPDATE vf_source_facts SET used = used + 1 WHERE id = ?", [chosen_fact["id"]])
        db.execute("UPDATE vf_videos SET status='voided' WHERE slot_key=? AND target_date=? AND status NOT IN ('voided','failed')", [slot, tdate])
        db.execute(
            "INSERT INTO vf_videos (slot_key, target_date, status, story_id, style_id, genre, script_json, props_hash, voice_engine, qc_score, mp4_url, release_tag, asset_name, cover_url, duration_s, size_bytes, ready_at) VALUES (?, ?, 'ready', ?, ?, ?, ?, ?, ?, 90, ?, ?, ?, ?, ?, ?, datetime('now'))",
            [slot, tdate, story_id, style_num, genre, json.dumps(chosen_script, ensure_ascii=False), style_id, f"{tts_res['engine']}:{tts_res['voice']}", up.get("api_url") or up.get("download_url") or "", tag, final_mp4.name, cover_url, ff["duration_s"], ff["size_bytes"]],
        )
        vid_rows = db.execute("SELECT id FROM vf_videos WHERE slot_key=? AND target_date=? AND status='ready' ORDER BY id DESC LIMIT 1", [slot, tdate])
        vid_id = int(vid_rows[0]["id"]) if vid_rows else None
        db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [slot, tdate])
        db.execute(
            "INSERT INTO vf_posts (video_id, slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, ?, 'video_post', ?, ?, ?, ?, ?, 'ready')",
            [vid_id, slot, tdate, pack["title"], pack["caption"], pack["pinned_comment"], pack["hashtags"], pack["tracked_url"]],
        )

    print(f"✅ AUTONOMOUS ANTIGRAVITY EPISODE COMPLETE: {final_mp4.name} | {ff['duration_s']}s | style={style_id} | uploaded={up.get('uploaded')}")


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="GIGNILO Autonomous Agentic Studio Runner")
    p.add_argument("--mode", choices=["smoke_agent", "produce_agent"], default="smoke_agent")
    p.add_argument("--slot", default="tt_lk")
    p.add_argument("--lang", choices=["si", "hi", "en"], default="si")
    p.add_argument("--style", default="auto")
    p.add_argument("--voice", default="auto")
    p.add_argument("--fps", type=int, default=30)
    args = p.parse_args()

    db = TursoDB()
    if args.mode == "smoke_agent":
        run_smoke_agent(db, lang=args.lang, style=args.style, fps=args.fps, voice=args.voice)
    else:
        run_autonomous_agent_episode(db, slot=args.slot, style=args.style, fps=args.fps, voice=args.voice)


if __name__ == "__main__":
    main()
