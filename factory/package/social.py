"""
V16.1 Resilient Social Upload Pack Generator (`factory/package/social.py`).
Fixes the post-render `captions_si` HTTP 400 crash permanently:
  1) Tries the primary LLM stage (`captions_si` / `captions_en_hi`), then automatically falls back
     to `text_packs` (DeepSeek) if the primary stage returns HTTP 400/429/503.
  2) If ALL LLM stages fail, builds a clean, compliant deterministic social pack (Title, Caption,
     Pinned Comment with source attribution & tracked link, Hashtags) so a completed MP4 render
     NEVER crashes at the finish line!
"""
import json
import logging
import os
from factory.llm import RelayRouter
from factory.turso import TursoDB

log = logging.getLogger("vf.package.social")

VIDEO_PACK_SYSTEM = """You are a viral social-media copywriter for GIGNILO (free scam-screened job network: Telegram Channels, WhatsApp Channel, and @GigniloBot).
Write platform-native upload copy for the rendered video:
- `title`: punchy, curiosity-driven (<=70 chars)
- `caption`: 2-3 crisp lines + soft CTA to bio link (NO "verified", "100%", "guaranteed", or "තහවුරු කළ")
- `pinned_comment`: helpful first comment with source credit + bio link / @GigniloBot Scam Check note + "Never pay to apply"
- `hashtags`: 4-6 relevant hashtags space-separated
Return ONLY valid JSON:
{"title": "...", "caption": "...", "pinned_comment": "...", "hashtags": "..."}
"""

TEXT_PACK_SYSTEM = """You write concise, scannable daily job digest posts for GIGNILO's owned channels (WhatsApp Channel, Facebook Group SL, X Thread).
Never promise guaranteed income or use "verified". Always include "Never pay to apply".
Return ONLY valid JSON:
{"wa_lk": "...", "fb_group": "...", "x_gl": "..."}
"""


def _tracked_url(link_code: str) -> str:
    base = os.getenv("GIGNILO_GO_BASE", "https://gignilo.org/go").rstrip("/")
    return f"{base}/{link_code}"


def _fallback_video_pack(script: dict, *, slot_key: str, lang: str, link_code: str) -> dict:
    url = _tracked_url(link_code)
    hook = str(script.get("hook_line") or script.get("source_title") or "GIGNILO Documentary").strip()
    src = str(script.get("source_title") or "").strip()
    src_host = str(script.get("source_host") or "Wikipedia").strip()

    if lang == "si":
        title = hook[:68]
        caption = (
            f"{hook}\n\n"
            "Scam-screen කරපු ඇත්ත remote jobs, local jobs සහ gigs දිනපතාම නොමිලේ ගන්න bio link එකෙන් "
            "GIGNILO Telegram & WhatsApp channels වලට join වෙන්න. ඕනෑම සැක job offer එකක් @GigniloBot එකෙන් නොමිලේ Scam Check කරගන්න."
        )
        pinned = (
            f"Free Telegram + WhatsApp Channels & @GigniloBot Scam Check: {url}\n"
            f"Source: {src} ({src_host}) • Pay & eligibility vary • Never pay to apply."
        )
        hashtags = "#SriLanka #RemoteJobs #GIGNILO #ScamAlert #OnlineJobsSL"
    elif lang == "hi":
        title = hook[:68]
        caption = (
            f"{hook}\n\n"
            "Rozana scam-screened remote jobs, WFH aur freelance gigs free mein paane ke liye bio link se "
            "GIGNILO Telegram channels join karo aur @GigniloBot par free Scam Check use karo."
        )
        pinned = (
            f"Free GIGNILO Channels & @GigniloBot Scam Check: {url}\n"
            f"Source: {src} ({src_host}) • Pay & eligibility vary • Never pay to apply."
        )
        hashtags = "#WorkFromHomeIndia #RemoteJobs #GIGNILO #JobScamAlert #CareerTips"
    else:
        title = hook[:68]
        caption = (
            f"{hook}\n\n"
            "Join GIGNILO's free Telegram & WhatsApp channels via the bio link for daily scam-screened remote jobs, "
            "gigs, and bounties — and run a free Scam Check anytime on @GigniloBot."
        )
        pinned = (
            f"Free GIGNILO Channels & @GigniloBot Scam Check: {url}\n"
            f"Source: {src} ({src_host}) • Pay & eligibility vary • Never pay to apply."
        )
        hashtags = "#RemoteJobs #CareerTips #ScamAlert #GIGNILO #Documentary"

    return {
        "title": title,
        "caption": caption,
        "pinned_comment": pinned,
        "hashtags": hashtags,
        "tracked_url": url,
    }


def generate_video_social_pack(
    router: RelayRouter,
    script: dict,
    *,
    slot_key: str,
    lang: str,
    link_code: str,
) -> dict:
    url = _tracked_url(link_code)
    hook = str(script.get("hook_line") or script.get("source_title") or "").strip()
    summary = " ".join(str(a.get("display") or "") for a in (script.get("acts") or [])[:4])[:500]
    src = f"{script.get('source_title', '')} ({script.get('source_host', '')})".strip()

    user_prompt = (
        f"SLOT: {slot_key} | LANG: {lang} | TRACKED_URL: {url}\n"
        f"HOOK: {hook}\n"
        f"SOURCE: {src}\n"
        f"SUMMARY: {summary}\n\n"
        "Write the JSON upload pack now."
    )

    stages = ["captions_si", "text_packs"] if lang == "si" else ["captions_en_hi", "text_packs"]
    for st in stages:
        try:
            res = router.complete_messages(
                st,
                [{"role": "system", "content": VIDEO_PACK_SYSTEM}, {"role": "user", "content": user_prompt}],
                expect_json=True,
                temperature=0.4,
                use_cache=False,
            )
            data = res.get("json") or {}
            if data.get("title") and data.get("caption"):
                return {
                    "title": str(data.get("title") or hook)[:90],
                    "caption": str(data.get("caption") or ""),
                    "pinned_comment": str(data.get("pinned_comment") or f"Link: {url} • Never pay to apply."),
                    "hashtags": str(data.get("hashtags") or "#GIGNILO #RemoteJobs"),
                    "tracked_url": url,
                }
        except Exception as e:
            log.warning("Social pack stage '%s' failed (%s) — trying fallback", st, str(e)[:120])

    log.warning("All LLM stages failed for social pack (%s) — using clean deterministic fallback!", slot_key)
    return _fallback_video_pack(script, slot_key=slot_key, lang=lang, link_code=link_code)


def generate_daily_text_packs(
    router: RelayRouter,
    db: TursoDB,
    target_date: str,
    lk_jobs: list[dict],
    gl_jobs: list[dict],
) -> dict:
    prompt = (
        f"DATE: {target_date}\n"
        f"SRI LANKA JOBS: {json.dumps(lk_jobs[:5], ensure_ascii=False)}\n"
        f"GLOBAL JOBS: {json.dumps(gl_jobs[:5], ensure_ascii=False)}\n"
        "Write concise daily digest posts for wa_lk (EN+Sinhala), fb_group (Sinhala), and x_gl (EN thread)."
    )
    packs = {}
    try:
        res = router.complete_messages(
            "text_packs",
            [{"role": "system", "content": TEXT_PACK_SYSTEM}, {"role": "user", "content": prompt}],
            expect_json=True,
            temperature=0.4,
            use_cache=False,
        )
        packs = res.get("json") or {}
    except Exception as e:
        log.warning("Daily text packs LLM failed (%s) — using fallback", str(e)[:120])
        packs = {
            "wa_lk": f"GIGNILO Daily Screened Jobs ({target_date})\nCheck @GigniloBot for today's remote & SL openings. Never pay to apply.",
            "fb_group": f"GIGNILO Sri Lanka ({target_date}) — අද දවසේ scam-screen කරපු remote jobs සහ gigs @GigniloBot හරහා බලාගන්න.",
            "x_gl": f"Today's scam-screened remote openings ({target_date}) are live on @GigniloBot. Never pay to apply.",
        }

    if db.enabled:
        for sk, lc in [("wa_lk", "wa_lk_01"), ("fb_group", "fb_lk_02"), ("x_gl", "x_gl_01")]:
            body = str(packs.get(sk) or "").strip()
            if not body:
                continue
            db.execute("UPDATE vf_posts SET status='void' WHERE slot_key=? AND target_date=?", [sk, target_date])
            db.execute(
                "INSERT INTO vf_posts (slot_key, target_date, kind, title, caption, pinned_comment, hashtags, tracked_url, status) VALUES (?, ?, 'text_post', ?, ?, '', '#GIGNILO', ?, 'ready')",
                [sk, target_date, f"Daily Digest {target_date}", body, _tracked_url(lc)],
            )
    return packs
