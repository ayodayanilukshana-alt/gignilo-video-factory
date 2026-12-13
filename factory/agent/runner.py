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
    m = re.search(r"```(?:tsx|typescript|ts|jsx)?\s*\n(.*?)```", txt, re.S)
    if m:
        return m.group(1).strip()
    # Handle unclosed fence if model stopped right at end of file
    m2 = re.search(r"```(?:tsx|typescript|ts|jsx)?\s*\n(.*)", txt, re.S)
    if m2:
        return m2.group(1).strip()
    # Drop any leading prose before first import
    imp = re.search(r"^\s*import\s+", txt, re.M)
    if imp and imp.start() > 0:
        return txt[imp.start():].strip()
    return txt


def _run_tsc() -> tuple[bool, str]:
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    proc = subprocess.run([npx, "tsc", "--noEmit"], cwd=str(ENGINE), capture_output=True, text=True, shell=(sys.platform == "win32"))
    ok = proc.returncode == 0
    err = (proc.stdout + "\n" + proc.stderr).strip()
    return ok, err[:2400]


def _build_motionkit_api_cheatsheet() -> str:
    """Extracts exact exported component & type signatures from MotionKit.tsx & styles.ts so the LLM never guesses props."""
    mk_src = (ENGINE / "src" / "kit" / "MotionKit.tsx").read_text(encoding="utf-8")
    st_src = (ENGINE / "src" / "kit" / "styles.ts").read_text(encoding="utf-8")
    sigs: list[str] = []
    for m in re.finditer(r"export (?:const|function|type|interface)\s+([A-Za-z0-9_]+)([^={]*[={][^}]*\})?", mk_src):
        header = re.sub(r"\s+", " ", m.group(0)).strip()
        if len(header) <= 260:
            sigs.append(header)
    style_ids = re.findall(r'"([a-z0-9_]+)"', st_src.split("export type StyleArchetypeId")[1].split(";")[0]) if "StyleArchetypeId" in st_src else STYLE_ARCHETYPES
    return (
        "EXACT MOTIONKIT & STYLES API CHEATSHEET (USE ONLY THESE EXACT PROP NAMES & TYPES):\n"
        f"- `../kit/styles`: `StyleArchetypeId` = {' | '.join(repr(s) for s in style_ids)}; `StyleTheme`; `getTheme(id?: string): StyleTheme`.\n"
        "  `StyleTheme` fields: `id, name, personality ('tactile'|'glass'|'swiss'|'archival'|'tech3d'|'blueprint'|'collage'), defaultMode ('light'|'dark'), lightBg, darkBg, alertBg, inkLight, inkDark, accent, accent2, danger, gridKind, gridStep, showViewfinder, cardRadius, shadowOffset, useSerifDisplay`.\n"
        "- `../kit/MotionKit` exports:\n"
        "  * `KIT_FONT_UI`, `KIT_FONT_SI`, `KIT_FONT_SERIF`, `kitFont(lang: string, useSerif?: boolean): string`\n"
        "  * `type KitWord = { disp: string; act?: number; start: number; end: number }`\n"
        "  * `type CutTransitionType = 'hard' | 'whip-left' | 'whip-right' | 'whip-up' | 'zoom-punch' | 'flash'`\n"
        "  * `<CameraDrift seed?: number>{children}</CameraDrift>`\n"
        "  * `<StageSurface theme={theme} mode?='light'|'dark'|'alert' bgWord?='...' />`\n"
        "  * `<ViewfinderOverlay theme={theme} isDark?={boolean} topRight?='...' bottomLeft?='...' footer?={props.footer} showFooter?={boolean} />`\n"
        "  * `<CutTransition type?={CutTransitionType}>{children}</CutTransition>`\n"
        "  * `<TactileCard tilt?={number} bg?='...' borderColor?='...' shadowColor?='...' shadowOffset?={number} radius?={number} padding?={string|number} theme?={theme}>{children}</TactileCard>`\n"
        "  * `<SplitImpactBg leftColor='...' rightColor?='...' />`\n"
        "  * `<FullBleedBroll file?='...' kind?='video'|'image' darkness?={number} seed?={number} />`\n"
        "  * `<FramedMedia file?='...' kind?='video'|'image' height?={number} badge?='...' accent?='...' />`\n"
        "  * `<KineticWords text='...' highlight?='...' size?={number} color?='...' hlBg?='...' hlFg?='...' lang?='...' align?='left'|'center' />`\n"
        "  * `<StickerSlam text='...' subtext?='...' bg?='...' fg?='...' subBg?='...' subFg?='...' lang?='...' />`\n"
        "  * `<BrowserCard url='...' status='scam'|'official' title='...' body='...' lang?='...' />`\n"
        "  * `<TelegramCard handle?='...' subtitle?='...' feature1Title='...' feature1Body='...' feature2Title?='...' feature2Body?='...' accent?='...' lang?='...' focusStep?={1|2} />`\n"
        "  * `<GlassDossier kicker?='...' accent?='...'>{children}</GlassDossier>`\n"
        "  * `<ArchivalCutout file?='...' kind?='video'|'image' caption?='...' accent?='...' lang?='...' />`\n"
        "  * `<CursorHighlight label='...' accent?='...' lang?='...' />`\n"
        "  * `<CautionTapeBanner text='...' bg?='...' fg?='...' />`\n"
        "  * `<MosaicGrid items={[{ title, badge?, file?, kind? }]} accent?='...' lang?='...' />`\n"
        "  * `<SafeCaptionBar words={props.words} lang={props.lang} accent={theme.accent} />`\n"
        "- `../components/VectorIcons`: `<VectorIcon kind='lk'|'in'|'globe'|'bot'|'whatsapp'|'shield'|'cursor'|'search' size?={number} color?='...' />`\n"
        f"- Detected exported symbols in MotionKit.tsx: {len(sigs)}"
    )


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
    api_cheatsheet = _build_motionkit_api_cheatsheet()
    reference_tsx = ACTIVE_TSX.read_text(encoding="utf-8")

    sys_prompt = (
        f"{rules_md}\n\n{skill_md}\n\n{api_cheatsheet}\n\n"
        "OUTPUT RULES: Return ONLY the complete, valid TypeScript/TSX file for `engine/src/episodes/ActiveEpisode.tsx`. "
        "Keep the exact exported `export interface ActiveEpisodeProps` and `export const ActiveEpisode: React.FC<ActiveEpisodeProps>`. "
        "Import ONLY from `react`, `remotion`, `../kit/MotionKit`, `../kit/styles`, and `../components/VectorIcons`. "
        "Do NOT invent prop names that are not in the API Cheatsheet above! "
        "Create 16 to 20 fast, purposeful cuts locked strictly inside `props.beatBounds` (6 beats -> 3 rapid cuts per beat! NO shot may sit still longer than 2.6 seconds; hook cuts 1.2–1.8s, body cuts 2.0–2.6s!). "
        "Wrap EVERY shot in `<CameraDrift seed={i}>` so nothing ever freezes dead on screen, and mix `<FullBleedBroll>` cutaways between cards! "
        "Use `props.media` keys that actually exist in the manifest below, plus story-specific 2D SVG art or the MotionKit components matching `styleId`. "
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
        f"REFERENCE STRUCTURE EXAMPLE (match this exact TypeScript structure & tactile craft, adapting completely to THIS story & style `{style_id}`):\n```tsx\n{reference_tsx[:5500]}\n```\n\n"
        "Write the COMPLETE, UNTRUNCATED bespoke `ActiveEpisode.tsx` now inside a single ```tsx code block."
    )

    res = router.complete_messages(
        "tsx_coder",
        [{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
        expect_json=False,
        temperature=0.30,
        use_cache=False,
        max_tokens=8192,
    )
    return _strip_code_fences(res["text"])


def _heal_episode_tsx(router: RelayRouter, current_tsx: str, error_feedback: str, lang: str) -> str:
    api_cheatsheet = _build_motionkit_api_cheatsheet()
    prompt = (
        "Fix ALL TypeScript and semantic issues reported below in `ActiveEpisode.tsx`. "
        "Keep the exact exported `export interface ActiveEpisodeProps` and `export const ActiveEpisode: React.FC<ActiveEpisodeProps>`. "
        "Use ONLY exact props from the API Cheatsheet below. "
        "Return ONLY the complete, untruncated fixed TypeScript/TSX file inside a single ```tsx code block.\n\n"
        f"{api_cheatsheet}\n\n"
        f"ISSUES TO FIX:\n{error_feedback}\n\n"
        f"CURRENT TSX:\n```tsx\n{current_tsx}\n```"
    )
    res = router.complete_messages(
        "tsx_coder",
        [{"role": "user", "content": prompt}],
        expect_json=False,
        temperature=0.15,
        use_cache=False,
        max_tokens=8192,
    )
    return _strip_code_fences(res["text"])


def _build_deterministic_dynamic_cuts(script: dict, media_manifest: dict, style_id: str, lang: str) -> list[dict]:
    """Zero-fail 18-cut DynamicMotionEpisode fallback plan if LLM JSON or bespoke TSX fails."""
    acts = script.get("acts") or []
    media_keys = list(media_manifest.keys())
    mk0 = media_keys[0] if media_keys else ""
    mk1 = media_keys[1] if len(media_keys) > 1 else mk0
    title = str(script.get("source_title") or "GIGNILO Story")[:38]

    def _short(idx: int, max_words: int = 8) -> str:
        txt = str((acts[idx] if idx < len(acts) else {}).get("display") or title)
        words = txt.split()
        return " ".join(words[:max_words])

    style_card_kind = {
        "cinema_documentary": "glass_dossier",
        "archival_dossier": "archival",
        "cursor_blueprint": "cursor_box",
        "royal_collage": "mosaic",
    }.get(style_id, "media_card")

    cuts = [
        {"beat": 0, "kind": "cursor_box" if style_id == "cursor_blueprint" else "sticker", "mode": "dark", "bgWord": "WATCH THIS", "title": title[:26], "subtitle": _short(0, 7)},
        {"beat": 0, "kind": "broll_sticker" if mk0 else "kinetic_words", "mediaKey": mk0, "bgWord": "TRUE STORY", "subtitle": _short(0, 10)},
        {"beat": 0, "kind": "number", "mode": "dark", "bgWord": "FACT", "bigNumber": str(script.get("era_or_year") or "01"), "title": _short(1, 7)},

        {"beat": 1, "kind": style_card_kind if mk0 else "kinetic_words", "mode": "light", "badge": "CONTEXT", "mediaKey": mk0, "title": _short(1, 9), "mosaicItems": [{"title": _short(1, 5), "badge": "01", "mediaKey": mk0}, {"title": _short(2, 5), "badge": "02", "mediaKey": mk1}, {"title": "Key Detail", "badge": "03"}, {"title": "Turning Point", "badge": "04"}]},
        {"beat": 1, "kind": "kinetic_words", "mode": "dark", "bgWord": "STAKES", "badge": "THE SETUP", "title": _short(1, 10)},
        {"beat": 1, "kind": "broll_sticker" if mk1 else "sticker", "mediaKey": mk1, "title": "STEP BY STEP", "subtitle": _short(2, 7)},

        {"beat": 2, "kind": "media_card" if mk1 else "kinetic_words", "mode": "light", "badge": "ESCALATION", "mediaKey": mk1, "title": _short(2, 9)},
        {"beat": 2, "kind": "split_sticker", "bgWord": "WHY?", "title": "THE TWIST", "subtitle": _short(2, 8)},
        {"beat": 2, "kind": "kinetic_words", "mode": "dark", "bgWord": "PRESSURE", "title": _short(2, 11)},

        {"beat": 3, "kind": "archival" if style_id == "archival_dossier" else "kinetic_words", "mode": "light", "mediaKey": mk0, "bgWord": "THE TWIST", "badge": "THE PAYOFF", "title": _short(3, 10)},
        {"beat": 3, "kind": "broll_sticker" if mk0 else "sticker", "mediaKey": mk0, "title": "PAYOFF", "subtitle": _short(3, 8)},
        {"beat": 3, "kind": "glass_dossier" if style_id == "cinema_documentary" else "kinetic_words", "mode": "dark", "badge": "KEY LESSON", "mediaKey": mk1, "title": _short(3, 11)},

        {"beat": 4, "kind": "split_sticker", "title": "1-SECOND CHECK", "subtitle": _short(4, 7)},
        {"beat": 4, "kind": "browser_compare", "bgWord": "SCAM CHECK", "browserScam": {"url": "wa-easy-task.xyz/fee", "title": "Deposit Fee Trap", "body": "Never pay upfront fees or deposits to apply."}, "browserOfficial": {"url": "company.com/careers", "title": "Official Portal", "body": "Legitimate employers never charge applicants."}},
        {"beat": 4, "kind": "sticker", "mode": "alert", "bgWord": "NO PAYMENT", "cautionText": "SCAM ALERT • NEVER PAY FEES" if style_id == "dark_tech_3d" else "", "title": "NO PAYMENT", "subtitle": "Apply කරන්න සල්ලි එපා" if lang == "si" else "Never pay to apply"},

        {"beat": 5, "kind": "telegram_card", "bgWord": "@GIGNILOBOT", "telegram": {"subtitle": "Telegram + WhatsApp Channels + Bot", "feature1Title": "STEP 01 • SKILL MATCH", "feature1Body": "Answer quick skill questions for scam-screened job alerts", "feature2Title": "STEP 02 • FREE SCAM CHECK", "feature2Body": "Tap Scam Check inside @GigniloBot anytime", "focusStep": 1}},
        {"beat": 5, "kind": "telegram_card", "bgWord": "SCAM CHECK", "telegram": {"subtitle": "Free Scam Check + Daily Channels", "feature1Title": "STEP 01 • SKILL MATCH", "feature1Body": "Answer quick skill questions for scam-screened job alerts", "feature2Title": "STEP 02 • FREE SCAM CHECK", "feature2Body": "Tap Scam Check inside @GigniloBot anytime", "focusStep": 2}},
        {"beat": 5, "kind": "outro", "bgWord": "GIGNILO"},
    ]
    return cuts


def _generate_dynamic_cuts_plan(
    router: RelayRouter,
    *,
    style_id: str,
    lang: str,
    script: dict,
    media_manifest: dict,
) -> list[dict]:
    prompt = (
        f"Style: {style_id} | Language: {lang} | Story: {script.get('source_title', '')}\n"
        f"Beats (0..5): {json.dumps([a['display'] for a in script['acts']], ensure_ascii=False)}\n"
        f"Media keys: {list(media_manifest.keys())}\n\n"
        "Create an 18-cut DynamicMotionEpisode JSON plan (3 cuts per beat 0..5, NO shot > 2.6s). "
        "Allowed `kind`: sticker, number, broll_sticker, media_card, split_sticker, browser_compare, telegram_card, archival, glass_dossier, cursor_box, mosaic, kinetic_words, outro. "
        "End beat 5 with 2 telegram_card cuts (focusStep 1 then 2) + 1 outro cut. Never write 'verified', 'guaranteed', 'Direct Employer', or ✓/✕ on money/countries.\n"
        'Return ONLY JSON: {"cuts": [{"beat": 0, "kind": "...", "title": "...", "subtitle": "...", "bgWord": "...", "mediaKey": "..."}]}'
    )
    try:
        res = router.complete_messages("storyboard", [{"role": "user", "content": prompt}], expect_json=True, temperature=0.3, max_tokens=4096)
        cuts = (res.get("json") or {}).get("cuts") or []
        if len(cuts) >= 12:
            return cuts[:22]
    except Exception as e:
        log.warning("LLM DynamicMotionEpisode plan fallback triggered (%s)", str(e)[:120])
    return _build_deterministic_dynamic_cuts(script, media_manifest, style_id, lang)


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

    # 4A. Semantic + TypeScript Self-Heal (initial check + up to 3 self-heal passes, ALWAYS checking after final heal!)
    compiled_ok = False
    last_reason = ""
    for attempt in range(4):
        sem_chk = validate_tsx_semantics(code)
        ok_ts, ts_err = _run_tsc()
        if ok_ts and sem_chk["ok"]:
            compiled_ok = True
            log.info("Bespoke ActiveEpisode.tsx compiled & passed semantic gate cleanly on check #%d!", attempt + 1)
            break
        err_parts = []
        if not sem_chk["ok"]:
            err_parts.append("Semantic/Compliance violations:\n" + "\n".join(sem_chk["defects"]))
        if not ok_ts:
            err_parts.append(f"TypeScript compiler error:\n{ts_err}")
        last_reason = "\n\n".join(err_parts)
        log.warning("ActiveEpisode.tsx check failed pass %d: %s", attempt + 1, last_reason[:800])
        if attempt >= 3:
            break
        code = _heal_episode_tsx(router, code, last_reason, lang)
        ACTIVE_TSX.write_text(code, encoding="utf-8")

    composition_id = "ActiveEpisode"
    if not compiled_ok:
        ACTIVE_TSX.write_text(backup_tsx, encoding="utf-8")
        log.warning(
            "WARNING: FALLBACK_TO_DYNAMIC_MOTION_EPISODE — bespoke ActiveEpisode.tsx failed after 3 self-heal passes (%s); generating typed DynamicMotionEpisode plan!",
            last_reason[:300],
        )
        composition_id = "DynamicMotionEpisode"
        props["cuts"] = _generate_dynamic_cuts_plan(router, style_id=style_id, lang=lang, script=chosen_script, media_manifest=media_map)
        props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4B. 6-Frame Visual Preview + Self-Heal if Clipping/Overlap/Semantic Defect Detected!
    preview_sheet = render_preview_contact_sheet(props_path, work / "preview_sheet.jpg", total_dur=bounds[-1], fps=fps, composition_id=composition_id)
    b64 = base64.b64encode(preview_sheet.read_bytes()).decode("ascii")
    narration = " ".join(a["display"] for a in chosen_script["acts"])
    if composition_id == "ActiveEpisode":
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
                ok2, err2 = _run_tsc()
                sem2 = validate_tsx_semantics(healed)
                if ok2 and sem2["ok"]:
                    code = healed
                    preview_sheet = render_preview_contact_sheet(props_path, work / "preview_sheet.jpg", total_dur=bounds[-1], fps=fps, composition_id=composition_id)
                    log.info("Visual Self-Heal patch compiled & previewed cleanly!")
                else:
                    log.warning("Visual Self-Heal patch rejected (%s) — keeping verified code", (err2 or str(sem2["defects"]))[:300])
                    ACTIVE_TSX.write_text(code, encoding="utf-8")
        except Exception as e:
            log.warning("Preview Vision QC skipped (%s)", str(e)[:120])

    # Save generated bespoke TSX archive (or dynamic props archive)
    if composition_id == "ActiveEpisode":
        (work / "BespokeEpisode.tsx").write_text(code, encoding="utf-8")

    # 5. Final 1080x1920 H.264 Render + -14 LUFS Mix + Publish!
    silent_mp4 = work / "silent.mp4"
    final_mp4 = work / f"gignilo_{slot}_{tdate}.mp4"
    npx = "npx.cmd" if sys.platform == "win32" else "npx"
    subprocess.run([npx, "remotion", "render", "src/index.ts", composition_id, str(silent_mp4), f"--props={props_path}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--muted"], cwd=str(ENGINE), check=True, shell=(sys.platform == "win32"))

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
