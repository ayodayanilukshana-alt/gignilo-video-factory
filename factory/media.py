"""
V30 Exact Real-Image & HD Video Engine (`factory/media.py`).
Eliminates wrong images permanently (NO racehorses on Tarrare, NO China maps, NO hurricanes on money scenes!):
  - Tier 1A: Real Source Trend Photos (`trend_image_urls` extracted from today's YouTube/Google/News trend!)
  - Tier 1B: Disambiguated Wikipedia Entity Photo (`entity_name` + `story_topic` context -> Vision Gate >= 8/10!)
  - Tier 2: Live Web Image Search (`_fetch_verified_web_images` via Bing Image results — zero API key!
            Finds exact real photos for TODAY'S trending people/matches/movies/places — Vision Gate >= 8/10!)
  - Tier 3: Vision-Screened Source Wikipedia Article Gallery (EVERY gallery image is Vision-checked —
            scanned book pages, maps, and off-topic paintings are strictly rejected!)
  - Tier 4: Strict Per-Sentence Vision-Scored (`>= 8/10`) Pixabay HD Videos & Wikimedia Commons!
  - ZERO blind `return 1` on Vision failure (ALWAYS returns 0 if unverified)!
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import logging
import os
from pathlib import Path
import re
import threading
import urllib.parse
from urllib.parse import urlparse
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter

log = logging.getLogger("vf.media")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"}

BAD_IMG_DOMAINS = (
    "shutterstock", "gettyimages", "alamy", "istockphoto", "depositphotos", "123rf",
    "dreamstime", "vecteezy", "freepik", "bollywoodhungama", "bollywood_hungama",
    "watermark", "stockcake", "canstockphoto", "bigstockphoto", "pngtree", "clipart",
)


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:22]
    return f"v30_{clean}_{h}{ext}"


def _download_bytes(url: str, timeout: int = 16) -> bytes | None:
    if not url or any(b in url.lower() for b in BAD_IMG_DOMAINS):
        return None
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code == 200 and len(r.content) > 6000:
                return r.content
    except Exception:
        pass
    return None


def _save_jpeg(raw: bytes, dest: Path, max_side: int = 1280) -> bool:
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width < 360 or im.height < 240:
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
    min_score: int = 8,
) -> int:
    """
    STRICT Per-Sentence Context Vision Gate (`>= 8/10` required, ZERO blind `return 1`!).
    Checks the exact `spoken_line` + `story_topic` + `entity_name` so racehorses, China maps,
    scanned book pages, hurricanes on money scenes, or stock charts on internet scenes NEVER pass!
    """
    if not thumb_urls:
        return 0
    if not router or (not router.api_key and not os.getenv("GEMINI_API_KEY")):
        return 0

    imgs: list[Image.Image] = []
    valid_map: list[int] = []
    for i, u in enumerate(thumb_urls[:4]):
        raw = _download_bytes(u, timeout=8)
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

    sheet = Image.new("RGB", (640, 400), (11, 15, 23))
    for idx, im in enumerate(imgs[:4]):
        r, c = divmod(idx, 2)
        sheet.paste(im, (c * 320, r * 200))
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=78)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    entity_rule = f"EXACT ENTITY LOCK: Must genuinely depict '{entity_name}' in context of '{story_topic}' (score 1 if wrong person, animal/horse with same name, or unrelated!). " if entity_name else ""
    mood_rule = f"MOOD LOCK: '{shot_mood}'. Reject smiling/cheesy stock on serious/mystery/loss lines! " if shot_mood else ""

    try:
        res = router.complete_messages(
            "visual_qc",
            [
                {
                    "role": "system",
                    "content": (
                        "You are a ruthless Documentary Fact & Picture Editor checking a numbered 2x2 grid (#1-#4). "
                        f"{entity_rule}{mood_rule}"
                        "IMMEDIATELY REJECT (pick: 0, score <= 3) ANY OF THESE:\n"
                        "- Watermarks, agency logos (Getty/Alamy/Shutterstock/Bollywood Hungama), or website banners\n"
                        "- Scanned text/book pages, black-and-white maps/diagrams, or documents full of small text\n"
                        "- Wrong subject/homonym (e.g. a racehorse when the story is about a human, a map of China on a French story, a hurricane satellite photo on a money/business line, a stock-trading chart on cellular internet, a Christmas mall on cables, a coffee cup on an army scene!)\n"
                        "- Cartoons, clip-art, blurry thumbnails, or generic unrelated scenes.\n"
                        'Return ONLY JSON: {"pick": 0|1|2|3|4, "score": 1..10, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                f"Story Topic: '{story_topic}'\n"
                                f"Exact Spoken Line Right Now: '{spoken_line}'\n"
                                f"Target Entity: '{entity_name}' | Search Query: '{query}'\n"
                                f"Pick ONE crystal-clear real photo/frame (#1-#{len(imgs)}) that DIRECTLY matches this exact spoken moment with score >= {min_score}/10, else pick: 0. JSON only."
                            ),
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
        reason = str(j.get("reason") or "")[:65]
        log.info("Vision Exact-Match '%s' (ent='%s') -> #%d score=%d/10 (%s)", query[:40], entity_name, pick, score, reason)
        if pick <= 0 or pick > len(imgs) or score < min_score:
            return 0
        return valid_map[pick - 1]
    except Exception as e:
        log.debug("Vision Gate error -> strict reject (0): %s", str(e)[:80])
        return 0


def _fetch_verified_web_images(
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
    TIER 2 LIVE WEB REAL-PHOTO SEARCH (Zero API Key!):
    Finds exact real high-res photographs for TODAY'S trending events, Sri Lankan/Indian cricketers,
    viral YouTube/Facebook moments, movies, places & historical events — screened via strict >=8/10 Vision Gate!
    """
    clean_q = (query or "").strip()
    if len(clean_q) < 3:
        return None
    try:
        search_url = "https://www.bing.com/images/search"
        with httpx.Client(timeout=12, headers=UA, follow_redirects=True) as client:
            r = client.get(search_url, params={"q": clean_q, "form": "HDRSC2", "first": "1", "qft": "+filterui:photo-photo"})
        if r.status_code != 200:
            return None
        # Extract full-res `murl` image URLs from Bing's JSON attributes
        murls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?)&quot;', r.text)
        if not murls:
            murls = re.findall(r'"murl":"(https?://[^"]+)"', r.text)
        cands: list[str] = []
        for u in murls:
            u = urllib.parse.unquote(u).replace("\\/", "/")
            ul = u.lower()
            if u in used_urls or any(b in ul for b in BAD_IMG_DOMAINS):
                continue
            if not any(ext in ul for ext in (".jpg", ".jpeg", ".png", ".webp")):
                continue
            cands.append(u)
            if len(cands) >= 4:
                break
        if not cands:
            return None

        pick_idx = _vision_pick_best(
            router, clean_q, cands,
            story_topic=story_topic, spoken_line=spoken_line, shot_mood=shot_mood, entity_name=entity_name, min_score=8,
        )
        if pick_idx == 0:
            return None
        chosen_u = cands[pick_idx - 1]
        used_urls.add(chosen_u)
        fname = _slug(f"web_{clean_q}_{chosen_u[-18:]}", ".jpg")
        dest = cache_dir / fname
        if dest.exists():
            return fname, "image"
        raw = _download_bytes(chosen_u, timeout=16)
        if raw and _save_jpeg(raw, dest):
            log.info("✅ EXACT WEB PHOTO VERIFIED (%s) -> %s", clean_q[:38], fname)
            return fname, "image"
    except Exception as e:
        log.debug("Web image search skipped (%s): %s", clean_q[:35], str(e)[:70])
    return None


def fetch_entity_photo(
    entity_name: str,
    cache_dir: Path,
    used_files: set[str],
    router: RelayRouter | None,
    *,
    story_topic: str = "",
    spoken_line: str = "",
    shot_mood: str = "",
) -> tuple[str, str] | None:
    """Disambiguated Wikipedia Entity Photo lookup (avoids homonyms like Tarrare the horse!)."""
    clean_ent = (entity_name or "").strip()
    if len(clean_ent) < 3:
        return None
    # Add short context keywords from story_topic to disambiguate homonyms!
    ctx_words = [w for w in re.findall(r"[A-Za-z]{4,}", story_topic) if w.lower() not in clean_ent.lower() and w.lower() not in ("trend", "story", "viral", "today")][:2]
    search_q = f"{clean_ent} {' '.join(ctx_words)}".strip()
    try:
        with httpx.Client(timeout=14, headers=UA, follow_redirects=True) as client:
            r = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": search_q,
                    "gsrnamespace": "0",
                    "gsrlimit": "4",
                    "prop": "pageimages|description",
                    "piprop": "thumbnail|original",
                    "pithumbsize": "1000",
                    "format": "json",
                },
            )
        if r.status_code == 200:
            pages = (r.json().get("query") or {}).get("pages") or {}
            cands = []
            for p in sorted(pages.values(), key=lambda x: int(x.get("index") or 99)):
                title_p = str(p.get("title") or "")
                desc_p = str(p.get("description") or "").lower()
                # Skip obvious wrong homonyms (e.g. racehorse / album / film when topic isn't horse/album!)
                if any(h in desc_p for h in ("racehorse", "thoroughbred", "horse")) and "horse" not in story_topic.lower():
                    continue
                u = (p.get("thumbnail") or {}).get("source") or (p.get("original") or {}).get("source") or ""
                if not u or u.lower().endswith((".svg", ".gif", ".tif", ".tiff")):
                    continue
                cands.append({"title": title_p, "url": u})
            if cands:
                pick = _vision_pick_best(
                    router, search_q, [c["url"] for c in cands[:4]],
                    story_topic=story_topic, spoken_line=spoken_line, shot_mood=shot_mood, entity_name=clean_ent, min_score=8,
                )
                if pick > 0:
                    chosen = cands[pick - 1]
                    fname = _slug(f"ent_{chosen['title']}", ".jpg")
                    if fname not in used_files:
                        dest = cache_dir / fname
                        if dest.exists() or ((raw := _download_bytes(chosen["url"], timeout=20)) and _save_jpeg(raw, dest)):
                            log.info("✅ EXACT WIKI ENTITY PHOTO: '%s' -> %s", clean_ent, fname)
                            return fname, "image"
    except Exception:
        pass
    return None


def _collect_wikipedia_gallery_urls(source_url: str) -> list[str]:
    """Returns candidate real photo URLs from the source Wikipedia page (to be Vision-screened before use!)."""
    if not source_url or "wikipedia.org/wiki/" not in source_url:
        return []
    urls: list[str] = []
    try:
        slug = urlparse(source_url).path.split("/wiki/")[-1].strip("/")
        if not slug:
            return []
        with httpx.Client(timeout=14, headers=UA, follow_redirects=True) as client:
            r1 = client.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}")
            if r1.status_code == 200:
                d = r1.json()
                u0 = ((d.get("originalimage") or {}).get("source")) or ((d.get("thumbnail") or {}).get("source")) or ""
                if u0 and not u0.lower().endswith((".svg", ".gif", ".tif", ".tiff")):
                    urls.append(u0)
            r2 = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "titles": slug.replace("_", " "),
                    "generator": "images",
                    "gimlimit": "12",
                    "prop": "imageinfo",
                    "iiprop": "url|size|mime",
                    "iiurlwidth": "960",
                    "format": "json",
                },
            )
            if r2.status_code == 200:
                pages = (r2.json().get("query") or {}).get("pages") or {}
                for p in pages.values():
                    t_low = str(p.get("title") or "").lower()
                    if any(sk in t_low for sk in ("icon", "logo", "flag", "map", "diagram", "journal", "page", "book", "text", "coat_of_arms", "signature", "bollywood")):
                        continue
                    ii = (p.get("imageinfo") or [{}])[0]
                    mime = str(ii.get("mime") or "")
                    w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
                    u = str(ii.get("thumburl") or ii.get("url") or "")
                    if u and u not in urls and mime in ("image/jpeg", "image/png") and w >= 500 and h >= 340:
                        urls.append(u)
    except Exception:
        pass
    return urls[:8]


def fetch_wikimedia_commons_image(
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
    if not query:
        return None
    try:
        with httpx.Client(timeout=14, headers=UA) as client:
            r = client.get(
                "https://commons.wikimedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": f"{query} filetype:bitmap",
                    "gsrnamespace": "6",
                    "gsrlimit": "8",
                    "prop": "imageinfo",
                    "iiprop": "url|size|mime",
                    "iiurlwidth": "960",
                    "format": "json",
                },
            )
        if r.status_code != 200:
            return None
        pages = (r.json().get("query") or {}).get("pages") or {}
        cands = []
        for p in pages.values():
            t_low = str(p.get("title") or "").lower()
            if any(sk in t_low for sk in ("map", "diagram", "chart", "book", "page", "bollywood", "logo", "flag_of")):
                continue
            ii = (p.get("imageinfo") or [{}])[0]
            mime = str(ii.get("mime") or "")
            w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
            u = str(ii.get("thumburl") or ii.get("url") or "")
            if not u or u in used_urls or mime not in ("image/jpeg", "image/png") or w < 480 or h < 320:
                continue
            cands.append({"url": u, "title": str(p.get("title") or "")})
        if not cands:
            return None
        cands = cands[:4]
        pick_idx = _vision_pick_best(
            router, query, [c["url"] for c in cands],
            story_topic=story_topic, spoken_line=spoken_line, shot_mood=shot_mood, entity_name=entity_name, min_score=8,
        )
        if pick_idx == 0:
            return None
        chosen = cands[pick_idx - 1]
        used_urls.add(chosen["url"])
        fname = _slug(f"wmc_{query}_{chosen['title']}", ".jpg")
        dest = cache_dir / fname
        if dest.exists():
            return fname, "image"
        raw = _download_bytes(chosen["url"], timeout=20)
        if raw and _save_jpeg(raw, dest):
            return fname, "image"
    except Exception:
        pass
    return None


def _fetch_verified_pixabay(
    query: str,
    kind: str,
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
    is_vid = kind == "video"
    endpoint = "https://pixabay.com/api/videos/" if is_vid else "https://pixabay.com/api/"
    for q_try in [query, " ".join(query.split()[:3])]:
        params = {"key": api_key, "q": q_try, "per_page": 10, "safesearch": "true"}
        if not is_vid:
            params["image_type"] = "photo"
        try:
            with httpx.Client(timeout=14) as client:
                r = client.get(endpoint, params=params)
            if r.status_code != 200:
                continue
            hits = r.json().get("hits") or []
            fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
            cands = fresh[:4]
            if not cands:
                continue

            thumbs = []
            for h in cands:
                if is_vid:
                    vids = h.get("videos") or {}
                    th = (vids.get("tiny") or {}).get("thumbnail") or (vids.get("small") or {}).get("thumbnail") or ""
                    if not th and h.get("picture_id"):
                        th = f"https://i.vimeocdn.com/video/{h['picture_id']}_640x360.jpg"
                    thumbs.append(th)
                else:
                    thumbs.append(h.get("previewURL") or h.get("webformatURL") or "")

            pick_idx = _vision_pick_best(
                router, q_try, [t for t in thumbs if t],
                story_topic=story_topic, spoken_line=spoken_line, shot_mood=shot_mood, min_score=8,
            )
            if pick_idx == 0:
                continue
            chosen = cands[min(len(cands) - 1, pick_idx - 1)]
            used_ids.add(int(chosen.get("id") or 0))

            if is_vid:
                vids = chosen.get("videos") or {}
                url = (vids.get("medium") or {}).get("url") or (vids.get("small") or {}).get("url")
                ext, mtype = ".mp4", "video"
            else:
                url = chosen.get("largeImageURL") or chosen.get("webformatURL")
                ext, mtype = ".jpg", "image"
            if not url:
                continue
            fname = _slug(f"{'pv' if is_vid else 'pp'}_{q_try}_{chosen.get('id')}", ext)
            dest = cache_dir / fname
            if dest.exists():
                return fname, mtype
            raw = _download_bytes(url, timeout=26)
            if raw and len(raw) > 15_000:
                dest.write_bytes(raw)
                return fname, mtype
        except Exception:
            continue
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
    V30 Parallel Exact-Image Pipeline:
      1) Today's Live Trend Real Photos (`trend_image_urls` — Vision-screened!)
      2) Disambiguated Wikipedia Entity Photo (`fetch_entity_photo` — Vision >= 8/10)
      3) Live Web Real-Photo Search (`_fetch_verified_web_images` — exact photos for TODAY'S trends & people — Vision >= 8/10!)
      4) Vision-Screened Wikipedia Article Gallery (ZERO unscreened China maps/book pages!)
      5) Vision-Screened (`>= 8/10`) Pixabay HD Videos & Wikimedia Commons!
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_px_ids: set[int] = set()
    used_web_urls: set[str] = set()
    used_files: set[str] = set()
    lock = threading.Lock()

    # Pre-collect source trend photos + source Wikipedia candidate URLs (ALL will be Vision-screened!)
    source_pool_urls = [u for u in (trend_image_urls or []) if u and u.startswith("http")]
    source_pool_urls.extend(_collect_wikipedia_gallery_urls(source_url))

    def _claim(res: tuple[str, str] | None) -> tuple[str, str] | None:
        if not res:
            return None
        with lock:
            if res[0] in used_files:
                return None
            used_files.add(res[0])
            return res

    def _try_source_pool(spoken_line: str, mood: str, ent: str) -> tuple[str, str] | None:
        with lock:
            avail = [u for u in source_pool_urls if u not in used_web_urls][:4]
        if not avail:
            return None
        pick = _vision_pick_best(
            router, ent or story_topic, avail,
            story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent, min_score=8,
        )
        if pick <= 0:
            return None
        u = avail[pick - 1]
        with lock:
            used_web_urls.add(u)
        fname = _slug(f"src_{story_topic}_{u[-18:]}", ".jpg")
        dest = cache_dir / fname
        if dest.exists() or ((raw := _download_bytes(u, timeout=16)) and _save_jpeg(raw, dest)):
            return _claim((fname, "image"))
        return None

    V26_MEDIA_TYPES = {
        "full_broll", "dual_video_split", "polaroid_stack", "media_card",
        "media_mosaic", "doc_highlight", "social_post_card", "clapper_filmstrip",
    }

    def _process_one(sc: dict) -> dict:
        sc2 = dict(sc)
        if sc2.get("type") not in V26_MEDIA_TYPES:
            return sc2

        act_num = int(sc2.get("act", 0))
        ent = str(sc2.get("entity_name") or "").strip()
        spoken_line = str(sc2.get("spoken_line") or sc2.get("headline") or "").strip()
        mood = str(sc2.get("shot_mood") or "").strip()
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "video").lower()

        # Tier 1A: Today's Live Trend Photo / Source Gallery Photo (Vision-Screened >= 8/10!)
        if act_num < 4 and (sc2.get("use_source_image") or act_num == 0) and not sc2.get("media_file"):
            got = _try_source_pool(spoken_line, mood, ent)
            if got:
                sc2["media_file"], sc2["media_type"] = got

        # Tier 1B: Exact Disambiguated Entity Photo (Wikipedia -> Live Web Exact Search -> Wikimedia)
        if ent and not sc2.get("media_file"):
            ent_res = (
                fetch_entity_photo(ent, cache_dir, used_files, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                or _fetch_verified_web_images(f"{ent} {story_topic.replace('[TREND', '')[:30]}", cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent)
                or fetch_wikimedia_commons_image(ent, cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent)
            )
            claimed = _claim(ent_res)
            if claimed:
                sc2["media_file"], sc2["media_type"] = claimed

        # Tier 2 & 3: Strict >= 8/10 Vision-Screened Real Photos & HD Videos (ZERO wrong/off-topic stock!)
        if q and not sc2.get("media_file"):
            res = None
            if kind == "photo" or sc2.get("type") in ("polaroid_stack", "doc_highlight", "clapper_filmstrip"):
                res = (
                    _fetch_verified_web_images(q, cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent)
                    or fetch_wikimedia_commons_image(q, cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent)
                    or _fetch_verified_pixabay(q, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                )
            else:
                res = (
                    _fetch_verified_pixabay(q, "video", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                    or _fetch_verified_web_images(q, cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood, entity_name=ent)
                    or _fetch_verified_pixabay(q, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                )
            claimed = _claim(res)
            if claimed:
                sc2["media_file"], sc2["media_type"] = claimed

        # Secondary & tertiary media slots (STRICT distinct >= 8/10 verified real photos only!)
        for qk, ek, fk, tk in [
            ("media_query_2", "entity_name_2", "media_file_2", "media_type_2"),
            ("media_query_3", "entity_name_3", "media_file_3", "media_type_3"),
        ]:
            ent_s = str(sc2.get(ek) or "").strip()
            qs = str(sc2.get(qk) or "").strip()
            claimed_s = None
            if ent_s:
                claimed_s = _claim(fetch_entity_photo(ent_s, cache_dir, used_files, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood))
            if not claimed_s and qs:
                res_s = (
                    _fetch_verified_web_images(qs, cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                    or fetch_wikimedia_commons_image(qs, cache_dir, used_web_urls, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                    or _fetch_verified_pixabay(qs, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, spoken_line=spoken_line, shot_mood=mood)
                )
                claimed_s = _claim(res_s)
            if claimed_s:
                sc2[fk], sc2[tk] = claimed_s

        return sc2

    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(_process_one, scenes))
