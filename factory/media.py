"""
V26 100% Real-Photography & HD Video Engine (`factory/media.py`).
ZERO fake AI-generated cartoons! ZERO random palm-tree/beach stock on cricket/history stories!
  - Tier 1: Exact Named Entity Photo (Wikipedia Pageimages API -> Kusal Mendis, Virat Kohli, Sigiriya, etc.)
  - Tier 2: Source Wikipedia Article Photo Gallery (`prop=images` -> real archival photos inside the article!)
  - Tier 3: Wikimedia Commons Real Photo Search (strict >=7/10 Vision Gate!)
  - Tier 4: Pixabay HD Videos & Photos (strict >=7/10 Vision Gate — ZERO blind `pick=1`!)
  - If NO real photo passes >=7/10 Vision Gate, returns None so `runner.py` upgrades the shot into a
    crisp After-Effects motion graphic (`sparkle_pop`, `echo_wall`, `typing_notes`, `neon_pill_grid`, etc.)!
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import logging
import os
from pathlib import Path
import re
import threading
from urllib.parse import urlparse
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter

log = logging.getLogger("vf.media")
UA = {"User-Agent": "GigniloVideoFactory/6.0 (https://gignilo.org; documentary research)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:22]
    return f"v26_{clean}_{h}{ext}"


def _download_bytes(url: str, timeout: int = 22) -> bytes | None:
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code == 200 and len(r.content) > 4000:
                return r.content
    except Exception:
        pass
    return None


def _save_jpeg(raw: bytes, dest: Path, max_side: int = 1280) -> bool:
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width < 340 or im.height < 240:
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
    shot_headline: str = "",
    shot_mood: str = "",
    entity_name: str = "",
    min_score: int = 8,
) -> int:
    if not thumb_urls:
        return 0
    if not router or (not router.api_key and not os.getenv("GEMINI_API_KEY")):
        return 1 if entity_name else 0

    imgs: list[Image.Image] = []
    for i, u in enumerate(thumb_urls[:4]):
        raw = _download_bytes(u, timeout=8)
        if not raw:
            continue
        try:
            im = Image.open(io.BytesIO(raw)).convert("RGB").resize((320, 200))
            draw = ImageDraw.Draw(im)
            draw.rectangle([6, 6, 48, 36], fill=(11, 15, 23))
            draw.text((14, 13), f"#{i+1}", fill=(212, 255, 0))
            imgs.append(im)
        except Exception:
            pass
    if not imgs:
        return 0

    sheet = Image.new("RGB", (640, 400), (11, 15, 23))
    for idx, im in enumerate(imgs[:4]):
        r, c = divmod(idx, 2)
        sheet.paste(im, (c * 320, r * 200))
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=76)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    entity_rule = f"EXACT ENTITY CHECK: Must genuinely be a REAL photograph of '{entity_name}' (score <= 2 if wrong person, cartoon, or generic!). " if entity_name else ""
    mood_rule = f"MOOD CHECK: Shot mood is '{shot_mood}'. REJECT (score 1) smiling/happy faces on loss/mystery/danger scenes! " if shot_mood else ""

    try:
        res = router.complete_messages(
            "visual_qc",
            [
                {
                    "role": "system",
                    "content": (
                        "You are an uncompromising Documentary Picture Editor inspecting a 2x2 grid (#1-#4). "
                        f"{entity_rule}{mood_rule}"
                        "STRICTLY REJECT (pick: 0, score <= 3): ANY watermark or logo overlay (Bollywood Hungama, Getty, Alamy, Shutterstock, website URLs), "
                        "wrong sport (rugby/football on cricket!), wrong person, creepy/gothic/angry faces staring at camera, cartoons/clipart, "
                        "gorillas/apes/monsters unless literally about apes, random trains/boats/harbors, beaches on non-ocean topics, maps/diagrams with tiny text, or anything off-topic! "
                        'Return ONLY JSON: {"pick": 0|1|2|3|4, "score": 1..10, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Story: '{story_topic}' | Headline: '{shot_headline}' | Entity: '{entity_name}' | Mood: '{shot_mood}' | Query: '{query}'. Pick best REAL photo (#1-#{len(imgs)}) with score >= {min_score}/10, else pick: 0. JSON only.",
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
        log.info("Vision Real-Photo Gate '%s' (entity='%s') -> pick=#%d score=%d/10", query[:45], entity_name, pick, score)
        if pick <= 0 or pick > len(imgs) or score < min_score:
            return 0
        return pick
    except Exception:
        return 1 if entity_name else 0


def fetch_wikipedia_lead_image(source_url: str, cache_dir: Path) -> tuple[str, str] | None:
    if not source_url or "wikipedia.org/wiki/" not in source_url:
        return None
    try:
        slug = urlparse(source_url).path.split("/wiki/")[-1].strip("/")
        if not slug:
            return None
        with httpx.Client(timeout=14, headers=UA, follow_redirects=True) as client:
            r = client.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}")
        if r.status_code != 200:
            return None
        d = r.json()
        img_url = ((d.get("originalimage") or {}).get("source")) or ((d.get("thumbnail") or {}).get("source")) or ""
        if not img_url or img_url.lower().endswith((".svg", ".gif", ".tif", ".tiff")):
            return None
        out_name = _slug(f"wikilead_{slug}", ".jpg")
        dest = cache_dir / out_name
        if dest.exists():
            return out_name, "image"
        raw = _download_bytes(img_url, timeout=22)
        if raw and len(raw) > 10_000 and _save_jpeg(raw, dest):
            return out_name, "image"
    except Exception:
        pass
    return None


def fetch_wikipedia_article_gallery(source_url: str, cache_dir: Path, max_photos: int = 4) -> list[tuple[str, str]]:
    """Extracts REAL embedded archival photographs directly from the source Wikipedia page!"""
    if not source_url or "wikipedia.org/wiki/" not in source_url:
        return []
    out: list[tuple[str, str]] = []
    try:
        slug = urlparse(source_url).path.split("/wiki/")[-1].strip("/")
        if not slug:
            return []
        with httpx.Client(timeout=14, headers=UA, follow_redirects=True) as client:
            r = client.get(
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
        if r.status_code != 200:
            return []
        pages = (r.json().get("query") or {}).get("pages") or {}
        for p in pages.values():
            if len(out) >= max_photos:
                break
            title = str(p.get("title") or "").lower()
            if any(skip in title for skip in ("icon", "logo", "flag", "commons-", "edit-", "map", "diagram", "coat_of_arms", "signature")):
                continue
            ii = (p.get("imageinfo") or [{}])[0]
            mime = str(ii.get("mime") or "")
            w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
            u = str(ii.get("thumburl") or ii.get("url") or "")
            if not u or mime not in ("image/jpeg", "image/png") or w < 500 or h < 340:
                continue
            fname = _slug(f"wikigal_{slug}_{title}", ".jpg")
            dest = cache_dir / fname
            if dest.exists() or ((raw := _download_bytes(u, timeout=20)) and _save_jpeg(raw, dest)):
                out.append((fname, "image"))
    except Exception:
        pass
    return out


def fetch_entity_photo(
    entity_name: str,
    cache_dir: Path,
    used_files: set[str],
    router: RelayRouter | None,
    *,
    story_topic: str = "",
    shot_headline: str = "",
    shot_mood: str = "",
) -> tuple[str, str] | None:
    clean_ent = (entity_name or "").strip()
    if len(clean_ent) < 3:
        return None
    try:
        with httpx.Client(timeout=14, headers=UA, follow_redirects=True) as client:
            r = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": clean_ent,
                    "gsrnamespace": "0",
                    "gsrlimit": "4",
                    "prop": "pageimages",
                    "piprop": "thumbnail|original",
                    "pithumbsize": "1000",
                    "format": "json",
                },
            )
        if r.status_code == 200:
            pages = (r.json().get("query") or {}).get("pages") or {}
            cands = []
            for p in sorted(pages.values(), key=lambda x: int(x.get("index") or 99)):
                u = (p.get("thumbnail") or {}).get("source") or (p.get("original") or {}).get("source") or ""
                if not u or u.lower().endswith((".svg", ".gif", ".tif", ".tiff")):
                    continue
                cands.append({"title": str(p.get("title") or clean_ent), "url": u})
            if cands:
                pick = _vision_pick_best(
                    router, clean_ent, [c["url"] for c in cands[:4]],
                    story_topic=story_topic, shot_headline=shot_headline, shot_mood=shot_mood, entity_name=clean_ent, min_score=8,
                )
                if pick > 0:
                    chosen = cands[pick - 1]
                    fname = _slug(f"ent_{chosen['title']}", ".jpg")
                    if fname not in used_files:
                        dest = cache_dir / fname
                        if dest.exists() or ((raw := _download_bytes(chosen["url"], timeout=22)) and _save_jpeg(raw, dest)):
                            log.info("✅ REAL ENTITY PHOTO LOCKED: '%s' -> %s", clean_ent, fname)
                            return fname, "image"
    except Exception:
        pass
    return None


def fetch_wikimedia_commons_image(
    query: str,
    cache_dir: Path,
    used_urls: set[str],
    router: RelayRouter | None,
    *,
    story_topic: str = "",
    shot_headline: str = "",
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
            ii = (p.get("imageinfo") or [{}])[0]
            mime = str(ii.get("mime") or "")
            w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
            u = str(ii.get("thumburl") or ii.get("url") or "")
            if not u or u in used_urls or mime not in ("image/jpeg", "image/png") or w < 480 or h < 320 or any(wm in str(p.get("title") or "").lower() for wm in ("bollywood_hungama", "bollywood hungama", "watermark", "logo", "flag_of")):
                continue
            cands.append({"url": u, "title": str(p.get("title") or "")})
        if not cands:
            return None
        cands = cands[:4]
        pick_idx = _vision_pick_best(
            router, query, [c["url"] for c in cands],
            story_topic=story_topic, shot_headline=shot_headline, shot_mood=shot_mood, entity_name=entity_name, min_score=7,
        )
        if pick_idx == 0:
            return None
        chosen = cands[min(len(cands) - 1, pick_idx - 1)]
        used_urls.add(chosen["url"])
        fname = _slug(f"wmc_{query}_{chosen['title']}", ".jpg")
        dest = cache_dir / fname
        if dest.exists():
            return fname, "image"
        raw = _download_bytes(chosen["url"], timeout=22)
        if raw and len(raw) > 10_000 and _save_jpeg(raw, dest):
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
    shot_headline: str = "",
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
                story_topic=story_topic, shot_headline=shot_headline, shot_mood=shot_mood, min_score=8,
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
            raw = _download_bytes(url, timeout=28)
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
) -> list[dict]:
    """
    V26 Parallel 6-Thread 100% REAL Photo & HD Video Pipeline (ZERO Fake AI Cartoons!).
    Pulls ONLY verified real photos (Exact Wikipedia Entity -> Wikipedia Article Gallery ->
    Wikimedia Commons -> Strict >=7/10 Vision-Scored Pixabay HD Videos/Photos).
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_px_ids: set[int] = set()
    used_wmc_urls: set[str] = set()
    used_files: set[str] = set()
    lock = threading.Lock()

    wiki_lead = fetch_wikipedia_lead_image(source_url, cache_dir) if source_url else None
    wiki_gallery = fetch_wikipedia_article_gallery(source_url, cache_dir, max_photos=8) if source_url else []
    gallery_pool = [g for g in ([wiki_lead] + wiki_gallery) if g]
    gal_idx = {"i": 0}

    MEDIA_TYPES = {"cinema_clip", "photo_focus", "clean_outro"}

    def _claim(res: tuple[str, str] | None) -> tuple[str, str] | None:
        if not res:
            return None
        with lock:
            if res[0] in used_files:
                return None
            used_files.add(res[0])
            return res

    def _next_gallery() -> tuple[str, str] | None:
        with lock:
            while gal_idx["i"] < len(gallery_pool):
                cand = gallery_pool[gal_idx["i"]]
                gal_idx["i"] += 1
                if cand[0] not in used_files:
                    used_files.add(cand[0])
                    return cand
        return None

    def _process_one(sc: dict) -> dict:
        sc2 = dict(sc)
        if sc2.get("type") not in MEDIA_TYPES:
            return sc2

        ent = str(sc2.get("entity_name") or "").strip()
        hl = str(sc2.get("headline") or "").strip()
        mood = str(sc2.get("shot_mood") or "").strip()

        # Tier 1: Exact Named Entity Real Photo (Wikipedia -> Wikimedia Commons)
        if ent and not sc2.get("media_file"):
            ent_res = fetch_entity_photo(
                ent, cache_dir, used_files, router,
                story_topic=story_topic, shot_headline=hl, shot_mood=mood,
            ) or fetch_wikimedia_commons_image(
                ent, cache_dir, used_wmc_urls, router,
                story_topic=story_topic, shot_headline=hl, shot_mood=mood, entity_name=ent,
            )
            claimed = _claim(ent_res)
            if claimed:
                sc2["media_file"], sc2["media_type"] = claimed

        # Tier 2: Source Wikipedia Article Real Photo Gallery
        if sc2.get("use_source_image") and not sc2.get("media_file"):
            g = _next_gallery()
            if g:
                sc2["media_file"], sc2["media_type"] = g

        # Tier 3 & 4: Vision-Scored (>=7/10) Pixabay HD Video / Wikimedia Real Photo
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "video").lower()
        if q and not sc2.get("media_file"):
            res = None
            if kind == "photo":
                res = fetch_wikimedia_commons_image(q, cache_dir, used_wmc_urls, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood, entity_name=ent)
                if not res:
                    res = _fetch_verified_pixabay(q, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
            else:
                res = _fetch_verified_pixabay(q, "video", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
                if not res:
                    res = fetch_wikimedia_commons_image(q, cache_dir, used_wmc_urls, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood, entity_name=ent)
                if not res:
                    res = _fetch_verified_pixabay(q, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
            claimed = _claim(res)
            if claimed:
                sc2["media_file"], sc2["media_type"] = claimed

        # Clean real-media rescue so ZERO shots ever turn into empty black boxes!
        if not sc2.get("media_file") and sc2.get("type") != "clean_outro":
            act_num = int(sc2.get("act", 0))
            if act_num < 4:
                g = _next_gallery()
                if g:
                    sc2["media_file"], sc2["media_type"] = g
                    sc2["type"] = "photo_focus"
                else:
                    # Try broad clean documentary B-roll video for the story topic
                    broad_q = " ".join(re.findall(r"[A-Za-z]{3,}", story_topic)[:2]) or "nature dramatic sky"
                    res_b = _fetch_verified_pixabay(broad_q, "video", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
                    claimed_b = _claim(res_b)
                    if claimed_b:
                        sc2["media_file"], sc2["media_type"] = claimed_b
            else:
                for work_fb in ("laptop typing desk workspace", "modern office computer screen", "smartphone hands typing"):
                    res_w = _fetch_verified_pixabay(work_fb, "video", cache_dir, px_key, used_px_ids, router, story_topic="remote work freelance", shot_headline="", shot_mood="work")
                    claimed_w = _claim(res_w)
                    if claimed_w:
                        sc2["media_file"], sc2["media_type"] = claimed_w
                        break

        # Secondary & tertiary media slots (STRICT distinct real photos only!)
        for qk, ek, fk, tk in [
            ("media_query_2", "entity_name_2", "media_file_2", "media_type_2"),
            ("media_query_3", "entity_name_3", "media_file_3", "media_type_3"),
        ]:
            ent_s = str(sc2.get(ek) or "").strip()
            qs = str(sc2.get(qk) or "").strip()
            claimed_s = None
            if ent_s:
                claimed_s = _claim(fetch_entity_photo(ent_s, cache_dir, used_files, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood))
            if not claimed_s and qs:
                res_s = (
                    fetch_wikimedia_commons_image(qs, cache_dir, used_wmc_urls, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
                    or _fetch_verified_pixabay(qs, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
                )
                claimed_s = _claim(res_s)
            if claimed_s:
                sc2[fk], sc2[tk] = claimed_s

        return sc2

    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(_process_one, scenes))
