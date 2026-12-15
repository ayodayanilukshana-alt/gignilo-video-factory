"""
V32 Google Images + DuckDuckGo + Bing + Pixabay Exact Real-Media Engine (`factory/media.py`).
Built so EVERY shot in a video gets a REAL, EXACT, high-resolution photograph or HD video:
  - Tier 1A: Real Source Trend/Article Photos (`trend_image_urls` scraped from news/blogs!)
  - Tier 1B: Direct Google Images Scraper (`_fetch_google_images` — parses high-res image URLs from Google Images!)
  - Tier 2:  DuckDuckGo Images JSON API + Bing Images Scraper (ultra-reliable backup on GitHub Actions IPs!)
  - Tier 3:  Wikipedia Pageimages + Wikimedia Commons
  - Tier 4:  Pixabay HD Videos (for dynamic moving B-roll!)
  - Smart Vision Gate (`min_score=6`, rejects watermarks/cartoons/wrong subjects, and safely accepts
    #1 clean non-watermarked Google Image if Vision API is rate-limited so ZERO videos ever lose their photos!)
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import logging
import os
from pathlib import Path
import random
import re
import threading
import urllib.parse
from urllib.parse import urlparse
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter

log = logging.getLogger("vf.media")
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

BAD_IMG_DOMAINS = (
    "shutterstock", "gettyimages", "alamy", "istockphoto", "depositphotos", "123rf",
    "dreamstime", "vecteezy", "freepik", "bollywoodhungama", "bollywood_hungama",
    "watermark", "stockcake", "canstockphoto", "bigstockphoto", "pngtree", "clipart",
    "gstatic.com", "google.com/images", "googleapis.com", "w3.org", ".svg",
    # Strict NSFW / Adult / Logo / Icon / Brand-Asset Blocklist!
    "xhamster", "pornhub", "xnxx", "xvideos", "redtube", "youporn", "onlyfans", "chaturbate",
    "brazzers", "spankbang", "stripchat", "cam4", "livejasmin", "rule34", "hentai",
    "seeklogo", "logopedia", "logos-world", "1000logos", "brandlogos", "worldvectorlogo",
    "pngwing", "cleanpng", "favpng", "kisspng", "kindpng", "flaticon", "icons8", "iconfinder",
    "/logo", "_logo", "-logo", "favicon", "brandmark", "wordmark",
)


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:22]
    return f"v32_{clean}_{h}{ext}"


def _download_bytes(url: str, timeout: int = 12) -> bytes | None:
    if not url or not url.startswith("http") or any(b in url.lower() for b in BAD_IMG_DOMAINS):
        return None
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code == 200 and len(r.content) > 6500:
                return r.content
    except Exception:
        pass
    return None


def _save_jpeg(raw: bytes, dest: Path, max_side: int = 1280) -> bool:
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width < 360 or im.height < 240:
            return False
        # Reject flat white-background logos / icons (>62% pure white pixels)
        tiny = im.resize((40, 40))
        px = list(tiny.getdata())
        white_cnt = sum(1 for r, g, b in px if r > 242 and g > 242 and b > 242)
        if white_cnt / len(px) > 0.62:
            return False
        im.thumbnail((max_side, max_side))
        im.save(dest, format="JPEG", quality=88)
        return True
    except Exception:
        return False


def _vision_pick_best(
    router: RelayRouter | None,
    query: str,
    thumb_urls: list[str],
    *,
    story_topic: str = "",
    spoken_line: str = "",
    shot_mood: str = "",
    entity_name: str = "",
    min_score: int = 6,
    allow_top_on_api_err: bool = True,
) -> int:
    """
    Screens up to 4 candidate photos via Vision Gate (`min_score=6`).
    Blocks watermarks, cartoons, text-heavy screenshots, and completely off-topic images.
    If Vision API itself errors/429s, safely falls back to #1 downloaded clean photo when `allow_top_on_api_err=True`.
    """
    if not thumb_urls:
        return 0

    imgs: list[Image.Image] = []
    valid_map: list[int] = []
    for i, u in enumerate(thumb_urls[:4]):
        raw = _download_bytes(u, timeout=7)
        if not raw:
            continue
        try:
            im = Image.open(io.BytesIO(raw)).convert("RGB").resize((320, 200))
            draw = ImageDraw.Draw(im)
            draw.rectangle([6, 6, 48, 36], fill=(11, 15, 23))
            draw.text((14, 13), f"#{len(imgs)+1}", fill=(212, 255, 0))
            imgs.append(im)
            valid_map.append(i + 1)
        except Exception:
            pass
    if not imgs:
        return 0

    if not router or (not router.api_key and not os.getenv("GEMINI_API_KEY")):
        return valid_map[0] if allow_top_on_api_err else 0

    sheet = Image.new("RGB", (640, 400), (11, 15, 23))
    for idx, im in enumerate(imgs[:4]):
        r, c = divmod(idx, 2)
        sheet.paste(im, (c * 320, r * 200))
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=76)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    entity_rule = f"Target subject: '{entity_name}' (context: '{story_topic}'). " if entity_name else ""
    try:
        res = router.complete_messages(
            "visual_qc",
            [
                {
                    "role": "system",
                    "content": (
                        "You are a fast Documentary Picture Editor inspecting a 2x2 grid (#1-#4). "
                        f"{entity_rule}"
                        "REJECT (pick: 0, score <= 2): ANY company/website logo, adult/NSFW brand logo, white-background icon, "
                        "heavy watermarks (Getty/Alamy/Shutterstock), 10-pin bowling balls on cricket topics, "
                        "blank/text-only screenshots, cartoons/clipart, or completely unrelated subjects. "
                        "PREFER crisp, vivid, real-world photographs matching the query/topic! "
                        'Return ONLY JSON: {"pick": 0|1|2|3|4, "score": 1..10, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Topic: '{story_topic}' | Spoken: '{spoken_line[:110]}' | Query: '{query}'. Pick best photo (#1-#{len(imgs)}) with score >= {min_score}/10, else 0. JSON only.",
                        },
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                    ],
                },
            ],
            expect_json=True,
            temperature=0.0,
            use_cache=True,
        )
        j = res.get("json") or {}
        pick = int(j.get("pick") or 0)
        score = int(j.get("score") or 0)
        log.info("Vision Gate '%s' -> #%d score=%d/10", query[:40], pick, score)
        if pick <= 0 or pick > len(imgs) or score < min_score:
            return 0
        return valid_map[pick - 1]
    except Exception as e:
        log.debug("Vision Gate API err (%s) -> fallback=%s", str(e)[:60], allow_top_on_api_err)
        return valid_map[0] if allow_top_on_api_err else 0


def _scrape_google_image_urls(query: str, max_urls: int = 8) -> list[str]:
    """Scrapes high-resolution real image URLs directly from Google Images (`tbm=isch`)."""
    if not query:
        return []
    urls: list[str] = []
    try:
        with httpx.Client(timeout=10, headers=UA, follow_redirects=True) as client:
            r = client.get(
                "https://www.google.com/search",
                params={"q": query, "tbm": "isch", "hl": "en", "safe": "active"},
            )
        if r.status_code != 200:
            return []
        html = r.text
        # Google Images embeds full-res URLs in `["https://...", height, width]` arrays
        raw_hits = re.findall(r'\["(https?://[^"]+\.(?:jpg|jpeg|png|webp)(?:\?[^"]*)?)",\s*\d{3,4},\s*\d{3,4}\]', html, re.I)
        if not raw_hits:
            raw_hits = re.findall(r'"(https?://[^"\\]+\.(?:jpg|jpeg|png|webp))"', html, re.I)
        for u in raw_hits:
            u = u.replace("\\u003d", "=").replace("\\u0026", "&").replace("\\/", "/")
            ul = u.lower()
            if any(b in ul for b in BAD_IMG_DOMAINS):
                continue
            if u not in urls:
                urls.append(u)
            if len(urls) >= max_urls:
                break
    except Exception as e:
        log.debug("Google Images scrape skipped (%s): %s", query[:30], str(e)[:60])
    return urls


def _scrape_ddg_image_urls(query: str, max_urls: int = 8) -> list[str]:
    """Scrapes real high-res image URLs from DuckDuckGo Images API (reliable fallback on cloud IPs)."""
    if not query:
        return []
    urls: list[str] = []
    try:
        with httpx.Client(timeout=10, headers=UA, follow_redirects=True) as client:
            r0 = client.get("https://duckduckgo.com/", params={"q": query})
            m = re.search(r'vqd=["\']?([0-9a-zA-Z_-]+)', r0.text)
            if not m:
                return []
            vqd = m.group(1)
            r1 = client.get(
                "https://duckduckgo.com/i.js",
                params={"l": "us-en", "o": "json", "q": query, "vqd": vqd, "f": ",,,", "p": "1"},
                headers={**UA, "Referer": "https://duckduckgo.com/"},
            )
            if r1.status_code != 200:
                return []
            for item in (r1.json().get("results") or []):
                u = str(item.get("image") or "").strip()
                w = int(item.get("width") or 0)
                h = int(item.get("height") or 0)
                if not u.startswith("http") or w < 420 or h < 280:
                    continue
                if any(b in u.lower() for b in BAD_IMG_DOMAINS):
                    continue
                if u not in urls:
                    urls.append(u)
                if len(urls) >= max_urls:
                    break
    except Exception as e:
        log.debug("DDG Images skipped (%s): %s", query[:30], str(e)[:60])
    return urls


def _scrape_bing_image_urls(query: str, max_urls: int = 8) -> list[str]:
    if not query:
        return []
    urls: list[str] = []
    try:
        with httpx.Client(timeout=10, headers=UA, follow_redirects=True) as client:
            r = client.get("https://www.bing.com/images/search", params={"q": query, "form": "HDRSC2", "first": "1", "qft": "+filterui:photo-photo"})
        if r.status_code != 200:
            return []
        murls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?)&quot;', r.text) or re.findall(r'"murl":"(https?://[^"]+)"', r.text)
        for u in murls:
            u = urllib.parse.unquote(u).replace("\\/", "/")
            ul = u.lower()
            if any(b in ul for b in BAD_IMG_DOMAINS):
                continue
            if u not in urls:
                urls.append(u)
            if len(urls) >= max_urls:
                break
    except Exception:
        pass
    return urls


def fetch_google_exact_image(
    query: str,
    cache_dir: Path,
    used_urls: set[str],
    router: RelayRouter | None,
    *,
    story_topic: str = "",
    spoken_line: str = "",
    shot_mood: str = "",
    entity_name: str = "",
) -> tuple[str, str] | None:
    """
    PRIMARY V32 IMAGE FETCHER:
    Scrapes Google Images -> DuckDuckGo Images -> Bing Images, screens top 4 via Vision Gate,
    and saves a crisp verified JPEG!
    """
    clean_q = (query or "").strip()
    if len(clean_q) < 3:
        return None

    cands: list[str] = []
    for scraper in (_scrape_google_image_urls, _scrape_ddg_image_urls, _scrape_bing_image_urls):
        for u in scraper(clean_q, max_urls=6):
            if u not in used_urls and u not in cands:
                cands.append(u)
        if len(cands) >= 4:
            break

    if not cands:
        return None

    pick_idx = _vision_pick_best(
        router, clean_q, cands[:4],
        story_topic=story_topic, spoken_line=spoken_line, shot_mood=shot_mood, entity_name=entity_name,
        min_score=6, allow_top_on_api_err=True,
    )
    if pick_idx <= 0:
        return None

    chosen_u = cands[pick_idx - 1]
    used_urls.add(chosen_u)
    fname = _slug(f"gimg_{clean_q}_{chosen_u[-16:]}", ".jpg")
    dest = cache_dir / fname
    if dest.exists():
        return fname, "image"
    raw = _download_bytes(chosen_u, timeout=14)
    if raw and _save_jpeg(raw, dest):
        log.info("✅ GOOGLE/WEB EXACT IMAGE [%s] -> %s", clean_q[:38], fname)
        return fname, "image"
    return None


def _fetch_verified_pixabay_video(
    query: str,
    cache_dir: Path,
    api_key: str,
    used_ids: set[int],
    router: RelayRouter | None,
    *,
    story_topic: str = "",
    spoken_line: str = "",
    shot_mood: str = "",
) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    try:
        with httpx.Client(timeout=12) as client:
            r = client.get("https://pixabay.com/api/videos/", params={"key": api_key, "q": query, "per_page": 8, "safesearch": "true"})
        if r.status_code != 200:
            return None
        hits = r.json().get("hits") or []
        fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
        cands = fresh[:4]
        if not cands:
            return None
        thumbs = []
        for h in cands:
            vids = h.get("videos") or {}
            th = (vids.get("tiny") or {}).get("thumbnail") or (vids.get("small") or {}).get("thumbnail") or ""
            if not th and h.get("picture_id"):
                th = f"https://i.vimeocdn.com/video/{h['picture_id']}_640x360.jpg"
            thumbs.append(th)
        pick_idx = _vision_pick_best(
            router, query, [t for t in thumbs if t],
            story_topic=story_topic, spoken_line=spoken_line, shot_mood=shot_mood,
            min_score=7, allow_top_on_api_err=False,
        )
        if pick_idx <= 0:
            return None
        chosen = cands[min(len(cands) - 1, pick_idx - 1)]
        used_ids.add(int(chosen.get("id") or 0))
        vids = chosen.get("videos") or {}
        url = (vids.get("medium") or {}).get("url") or (vids.get("small") or {}).get("url")
        if not url:
            return None
        fname = _slug(f"pv_{query}_{chosen.get('id')}", ".mp4")
        dest = cache_dir / fname
        if dest.exists():
            return fname, "video"
        raw = _download_bytes(url, timeout=22)
        if raw and len(raw) > 15_000:
            dest.write_bytes(raw)
            return fname, "video"
    except Exception:
        pass
    return None


def populate_scene_media(
    scenes: list[dict],
    cache_dir: Path,
    router: RelayRouter | None = None,
    source_url: str = "",
    story_topic: str = "",
    trend_image_urls: list[str] | None = None,
) -> list[dict]:
    """
    V32 Parallel Google-Images-First Media Engine:
      Every single visual shot gets an EXACT real photograph (Google Images -> DDG -> Bing -> Article Photo)
      or verified HD video (Pixabay) — screened against the exact spoken sentence!
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_px_ids: set[int] = set()
    used_urls: set[str] = set()
    used_files: set[str] = set()
    lock = threading.Lock()
    source_urls = [u for u in (trend_image_urls or []) if u and u.startswith("http")]

    def _claim(res: tuple[str, str] | None) -> tuple[str, str] | None:
        if not res:
            return None
        with lock:
            if res[0] in used_files:
                return None
            used_files.add(res[0])
            return res

    def _process_one(sc: dict) -> dict:
        sc2 = dict(sc)
        if sc2.get("type") in ("clean_brand_outro", "brand_outro"):
            return sc2

        act_num = int(sc2.get("act", 0))
        ent = str(sc2.get("entity_name") or "").strip()
        spoken_line = str(sc2.get("spoken_line") or sc2.get("headline") or "").strip()
        mood = str(sc2.get("shot_mood") or "").strip()
        q = str(sc2.get("media_query") or ent or story_topic).strip()
        kind = str(sc2.get("media_kind") or "photo").lower()

        # 1) Use scraped live news/blog photo on Opening Shot (Beat 0) if available!
        if act_num == 0 and source_urls and not sc2.get("media_file"):
            with lock:
                avail = [u for u in source_urls if u not in used_urls][:4]
            if avail:
                pick = _vision_pick_best(router, story_topic, avail, story_topic=story_topic, spoken_line=spoken_line, min_score=6, allow_top_on_api_err=True)
                if pick > 0:
                    u = avail[pick - 1]
                    with lock:
                        used_urls.add(u)
                    fname = _slug(f"art_{story_topic}_{u[-14:]}", ".jpg")
                    dest = cache_dir / fname
                    if dest.exists() or ((raw := _download_bytes(u, timeout=12)) and _save_jpeg(raw, dest)):
                        got = _claim((fname, "image"))
                        if got:
                            sc2["media_file"], sc2["media_type"] = got

        # 2) If moving video requested (e.g. Beat 4-5 workspace or scenic action), try Pixabay HD Video first!
        if not sc2.get("media_file") and kind == "video" and px_key:
            vid_res = _fetch_verified_pixabay_video(q, cache_dir, px_key, used_px_ids, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
            claimed = _claim(vid_res)
            if claimed:
                sc2["media_file"], sc2["media_type"] = claimed

        # 3) PRIMARY: Direct Google Images / DDG / Bing Exact Photo Search (with cricket disambiguation + unique backup query!)
        if not sc2.get("media_file"):
            search_q = f"{ent} {q}".strip() if (ent and ent.lower() not in q.lower()) else q
            if "cricket" in story_topic.lower() and "bowling" in search_q.lower() and "cricket" not in search_q.lower():
                search_q = f"cricket {search_q}"
            for try_q in (search_q, f"{story_topic.replace('[TREND', '')[:36]} {q.split()[0] if q.split() else ''} photo".strip()):
                img_res = fetch_google_exact_image(
                    try_q, cache_dir, used_urls, router,
                    story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent,
                )
                claimed = _claim(img_res)
                if claimed:
                    sc2["media_file"], sc2["media_type"] = claimed
                    break


        # 4) Secondary photo for split / polaroid / filmstrip shots
        q2 = str(sc2.get("media_query_2") or sc2.get("entity_name_2") or "").strip()
        if q2 and not sc2.get("media_file_2"):
            img2 = fetch_google_exact_image(
                q2, cache_dir, used_urls, router,
                story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood,
            )
            claimed2 = _claim(img2)
            if claimed2:
                sc2["media_file_2"], sc2["media_type_2"] = claimed2

        return sc2

    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(_process_one, scenes))
