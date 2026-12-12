"""
Phase 2 — Multi-Platform Social Pack, WhatsApp Broadcast & X Thread Generator (Blueprint Section 4 & 8).
Writes ready-to-copy rows directly into Turso `vf_posts` for the Cloudflare Admin Panel Video Studio tab!
"""
import json
import logging
from factory.llm import RelayRouter
from factory.turso import TursoDB

log = logging.getLogger("vf.package.social")

BASE_GO_URL = "https://gignilo-admin.pages.dev/go"


def generate_video_social_pack(
    router: RelayRouter,
    script: dict,
    *,
    slot_key: str,
    lang: str,
    link_code: str,
) -> dict:
    tracked_url = f"{BASE_GO_URL}/{link_code}"
    stage = "captions_si" if lang == "si" else "captions_en_hi"
    src_line = f"Source: {script.get('source_title', 'Public Archive')} ({script.get('source_host', '')})"
    prompt = (
        f"Create a high-CTR social upload pack for slot `{slot_key}` (language: `{lang}`).\n"
        f"HOOK: {script.get('hook_line', '')}\n"
        f"STORY SUMMARY: {' '.join(a.get('display', '') for a in (script.get('acts') or []))[:900]}\n"
        f"SOURCE ATTRIBUTION: {src_line}\n"
        f"TRACKED LINK: {tracked_url}\n\n"
        "RULES: Include 'Pay & eligibility vary — never pay to apply' in caption. "
        "Include source attribution + tracked link + Telegram channels & @GigniloBot note in pinned_comment. "
        "Never write 'verified' or 'guaranteed'.\n"
        'Return ONLY JSON: {"title": "...", "caption": "...", "pinned_comment": "...", "hashtags": "#tag1 #tag2 ... (6-8 tags)"}'
    )
    res = router.complete_messages(
        stage,
        [{"role": "system", "content": "You write crisp, honest social media upload metadata. Return ONLY JSON."}, {"role": "user", "content": prompt}],
        expect_json=True,
        temperature=0.45,
        use_cache=True,
    )
    pack = res.get("json") or {}
    return {
        "title": str(pack.get("title") or script.get("hook_line") or "GIGNILO Daily Story")[:120],
        "caption": str(pack.get("caption") or f"{script.get('hook_line', '')}\n\nPay & eligibility vary — never pay to apply."),
        "pinned_comment": str(pack.get("pinned_comment") or f"{src_line}\nFree Telegram Channels + @GigniloBot: {tracked_url}"),
        "hashtags": str(pack.get("hashtags") or "#GIGNILO #RemoteJobs #OnlineEarning #Freelance"),
        "tracked_url": tracked_url,
    }


def generate_daily_text_packs(router: RelayRouter, db: TursoDB, target_date: str, lk_jobs: list[dict], gl_jobs: list[dict]) -> dict:
    """Generates daily WhatsApp Channel Broadcast (`wa_lk`), Native Sinhala FB Group Post (`fb_group`), and 5-Tweet X Thread (`x_gl`)."""
    out = {}

    # 1) WhatsApp Channel Broadcast (EN + Sinhala mix)
    wa_url = f"{BASE_GO_URL}/wa_lk_01"
    wa_prompt = (
        f"Write a crisp, scannable WhatsApp Channel broadcast for Sri Lanka & Asia using ONLY these real jobs:\n"
        f"{json.dumps(lk_jobs[:5], ensure_ascii=False)}\n"
        f"Mix clean English job titles with friendly Colombo Sinhala intro/outro. "
        f"End with 'Never pay to apply' and link: {wa_url}\n"
        'Return ONLY JSON: {"body": "..."}'
    )
    wa_res = router.complete_messages("text_packs", [{"role": "user", "content": wa_prompt}], expect_json=True, temperature=0.4)
    wa_body = (wa_res.get("json") or {}).get("body") or f"Today's Top Screened Openings:\n{wa_url}"
    out["wa_lk"] = wa_body

    # 2) X Daily Thread (4-5 Crisp Global English Tweets)
    x_url = "https://t.me/GigniloBot?start=x_gl_01"
    x_prompt = (
        f"Write a sharp 4-5 tweet Global English thread for @gignilo sharing today's real screened remote roles & bounties:\n"
        f"{json.dumps(gl_jobs[:5], ensure_ascii=False)}\n"
        f"No hype, no 'verified/guaranteed'. Final tweet links to {x_url}.\n"
        'Return ONLY JSON: {"tweets": ["1/ ...", "2/ ...", "3/ ...", "4/ ..."]}'
    )
    x_res = router.complete_messages("text_packs", [{"role": "user", "content": x_prompt}], expect_json=True, temperature=0.4)
    tweets = (x_res.get("json") or {}).get("tweets") or [f"Today's screened remote roles open to Asia & Worldwide: {x_url}"]
    out["x_gl"] = tweets

    # 3) Native Sinhala Facebook Group Card Post (`fb_group`)
    fb_url = f"{BASE_GO_URL}/fb_lk_02"
    fb_prompt = (
        f"Write a friendly, helpful native Sinhala Facebook Group post for 'GIGNILO Earners Sri Lanka' summarizing these real screened jobs:\n"
        f"{json.dumps(lk_jobs[:4], ensure_ascii=False)}\n"
        f"Natural spoken Colombo Sinhala, remind never to pay any deposit, link: {fb_url}\n"
        'Return ONLY JSON: {"title": "...", "body": "..."}'
    )
    fb_res = router.complete_messages("captions_si", [{"role": "user", "content": fb_prompt}], expect_json=True, temperature=0.45)
    fb_j = fb_res.get("json") or {}
    out["fb_group"] = fb_j

    if db.enabled:
        for slot_k, kind, title, body, url in [
            ("wa_lk", "wa_block", f"WhatsApp Broadcast ({target_date})", wa_body, wa_url),
            ("x_gl", "x_thread", f"X Daily Thread ({target_date})", json.dumps(tweets, ensure_ascii=False), x_url),
            ("fb_group", "fb_group_card", str(fb_j.get("title") or f"FB Group Post ({target_date})"), str(fb_j.get("body") or wa_body), fb_url),
        ]:
            db.execute("UPDATE vf_posts SET status = 'void' WHERE slot_key = ? AND target_date = ?", [slot_k, target_date])
            db.execute(
                "INSERT INTO vf_posts (slot_key, target_date, kind, title, body, tracked_url, status) VALUES (?, ?, ?, ?, ?, ?, 'ready')",
                [slot_k, target_date, kind, title, body, url],
            )
    return out
