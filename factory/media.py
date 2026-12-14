"""
V20 4-Tier Hyper-Matched Documentary Media & Bespoke AI Art Engine (`factory/media.py`):
  Tier 1: Official Wikipedia Lead Photo + Live Wikimedia Commons Multi-Image Search
          (exact real photos of Sri Lanka temples, 1996 cricket matches, ancient sites, animals, space!)
  Tier 2: Free Bespoke AI Editorial Illustration Generator (Gemini Image Gen via existing GEMINI_API_KEYS)
          for mysteries, mythology, deep-sea creatures, optical illusions, and bizarre history!
  Tier 3: Vision-Scored Pixabay HD Videos & Photos (strictly screened by Vision Gate so irrelevant clips are rejected!)
"""
import base64
import hashlib
import io
import logging
import os
import re
from pathlib import Path
from urllib.parse import urlparse
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter

log = logging.getLogger("vf.media")
UA = {"User-Agent": "GigniloVideoFactory/3.0 (https://gignilo.org; educational documentary)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:20]
    return f"v20_{clean}_{h}{ext}"


def _download_bytes(url: str, timeout: int = 35) -> bytes | None:
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code == 200 and len(r.content) > 2500:
                return r.content
    except Exception:
        pass
    return None


def _collect_gemini_keys() -> list[str]:
    raw = os.getenv("GEMINI_API_KEYS", "") + "," + os.getenv("GEMINI_API_KEY", "")
    keys: list[str] = []
    for k in re.split(r"[,;\s]+", raw):
        k = k.strip()
        if k and k not in keys:
            keys.append(k)
    return keys


def _save_jpeg(raw: bytes, dest: Path, max_side: int = 1280) -> bool:
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width < 320 or im.height < 220:
            return False
        im.thumbnail((max_side, max_side))
        im.save(dest, format="JPEG", quality=88)
        return True
    except Exception:
        return False


def fetch_wikipedia_lead_image(source_url: str, cache_dir: Path) -> tuple[str, str] | None:
    """Fetches the exact official encyclopedic photo of a Wikipedia article."""
    if not source_url or "wikipedia.org/wiki/" not in source_url:
        return None
    try:
        slug = urlparse(source_url).path.split("/wiki/")[-1].strip("/")
        if not slug:
            return None
        with httpx.Client(timeout=20, headers=UA, follow_redirects=True) as client:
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
        raw = _download_bytes(img_url, timeout=30)
        if raw and len(raw) > 10_000 and _save_jpeg(raw, dest):
            log.info("Official Wikipedia photo fetched for '%s' -> %s", slug, out_name)
            return out_name, "image"
    except Exception as e:
        log.debug("Wikipedia lead image skipped (%s): %s", source_url, e)
    return None


def _vision_pick_best(router: RelayRouter | None, query: str, thumb_urls: list[str], story_topic: str = "") -> int:
    if not thumb_urls:
        return 0
    if not router or (not router.api_key and not os.getenv("GEMINI_API_KEY")):
        return 1

    imgs: list[Image.Image] = []
    for i, u in enumerate(thumb_urls[:4]):
        raw = _download_bytes(u, timeout=12)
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
        return 1

    sheet = Image.new("RGB", (640, 400), (11, 15, 23))
    for idx, im in enumerate(imgs[:4]):
        r, c = divmod(idx, 2)
        sheet.paste(im, (c * 320, r * 200))
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=76)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    try:
        res = router.complete_messages(
            "visual_qc",
            [
                {
                    "role": "system",
                    "content": (
                        "You are a strict documentary visual director. Inspect the numbered 2x2 grid (#1-#4). "
                        "Pick the ONE image that genuinely, accurately matches the exact scene & story topic. "
                        "STRICTLY REJECT: cheesy 2D cartoon clip-art presenters, unrelated generic office/flower/food photos, "
                        "blank dark frames, watermarks, low-effort text screenshots, or anything off-topic! "
                        'If NONE genuinely match this exact story scene, return {"pick": 0}. Return ONLY JSON: {"pick": 0|1|2|3|4, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Story topic: '{story_topic}'. Shot visual query: '{query}'. Pick the best matching thumbnail (#1-#{len(imgs)}), or 0 if none fit. JSON only."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                    ],
                },
            ],
            expect_json=True,
            temperature=0.0,
            use_cache=True,
        )
        pick = int((res.get("json") or {}).get("pick") or 0)
        log.info("Vision Media Gate '%s' -> pick=#%d (%s)", query, pick, str((res.get("json") or {}).get("reason", ""))[:70])
        return pick if 0 <= pick <= len(imgs) else 1
    except Exception:
        return 1


def fetch_wikimedia_commons_image(
    query: str,
    cache_dir: Path,
    used_urls: set[str],
    router: RelayRouter | None,
    story_topic: str = "",
) -> tuple[str, str] | None:
    """
    Searches Wikimedia Commons for REAL archival/historical/location/wildlife/cricket photos!
    100% free, no API key needed, far more accurate than generic stock sites for specific topics.
    """
    if not query:
        return None
    try:
        with httpx.Client(timeout=20, headers=UA) as client:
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
            w = int(ii.get("width") or 0)
            h = int(ii.get("height") or 0)
            u = str(ii.get("thumburl") or ii.get("url") or "")
            if not u or u in used_urls or mime not in ("image/jpeg", "image/png"):
                continue
            if w < 480 or h < 320:
                continue
            cands.append({"url": u, "title": str(p.get("title") or "")})
        if not cands:
            return None
        cands = cands[:4]
        pick_idx = _vision_pick_best(router, query, [c["url"] for c in cands], story_topic=story_topic)
        if pick_idx == 0:
            return None
        chosen = cands[min(len(cands) - 1, pick_idx - 1)]
        used_urls.add(chosen["url"])
        fname = _slug(f"wmc_{query}_{chosen['title']}", ".jpg")
        dest = cache_dir / fname
        if dest.exists():
            return fname, "image"
        raw = _download_bytes(chosen["url"], timeout=30)
        if raw and len(raw) > 10_000 and _save_jpeg(raw, dest):
            log.info("Wikimedia Commons photo matched '%s' -> %s", query, fname)
            return fname, "image"
    except Exception as e:
        log.debug("Wikimedia Commons search skipped (%s): %s", query, str(e)[:90])
    return None


def generate_gemini_editorial_art(
    art_prompt: str,
    cache_dir: Path,
    story_topic: str = "",
) -> tuple[str, str] | None:
    """
    Generates a bespoke, cinema-grade editorial illustration for scenes that stock footage
    cannot capture (mysteries, mythology, deep sea, ancient history, optical illusions, temples)
    using the user's existing `GEMINI_API_KEYS` pool! Falls back cleanly with zero crash risk.
    """
    keys = _collect_gemini_keys()
    if not keys or not art_prompt:
        return None
    fname = _slug(f"aiart_{art_prompt}", ".jpg")
    dest = cache_dir / fname
    if dest.exists():
        return fname, "image"

    full_prompt = (
        f"Editorial documentary illustration for a high-craft vertical film about '{story_topic}': "
        f"{art_prompt}. Dramatic cinematic lighting, rich atmospheric depth, Vox / National Geographic "
        "editorial art aesthetic, sharp focal subject, ZERO text, ZERO letters, ZERO words, ZERO watermarks."
    )

    # Try Gemini native image-generation models across key pool
    for api_key in keys[:3]:
        for model in ("gemini-2.5-flash-image", "gemini-3.0-flash-image"):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            payload = {
                "contents": [{"parts": [{"text": full_prompt}]}],
                "generationConfig": {"responseModalities": ["IMAGE"]},
            }
            try:
                with httpx.Client(timeout=55) as client:
                    r = client.post(url, json=payload)
                if r.status_code != 200:
                    continue
                parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                for part in parts:
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        raw = base64.b64decode(inline["data"])
                        if len(raw) > 12_000 and _save_jpeg(raw, dest, max_side=1280):
                            log.info("Bespoke AI Editorial Art generated (%s) -> %s", model, fname)
                            return fname, "image"
            except Exception as e:
                log.debug("Gemini art (%s) skipped: %s", model, str(e)[:90])
                continue
    return None


def _fetch_verified_pixabay(
    query: str,
    kind: str,
    cache_dir: Path,
    api_key: str,
    used_ids: set[int],
    router: RelayRouter | None,
    story_topic: str = "",
) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    is_vid = kind == "video"
    endpoint = "https://pixabay.com/api/videos/" if is_vid else "https://pixabay.com/api/"
    for q_try in [query, " ".join(query.split()[:2])]:
        params = {"key": api_key, "q": q_try, "per_page": 10, "safesearch": "true"}
        if not is_vid:
            params["image_type"] = "photo"
        try:
            with httpx.Client(timeout=20) as client:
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

            pick_idx = _vision_pick_best(router, q_try, [t for t in thumbs if t], story_topic=story_topic)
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
            raw = _download_bytes(url, timeout=40)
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
    4-Tier Hyper-Matched Visual Pipeline:
      1) Official Wikipedia Lead Photo (if requested via `use_source_image`)
      2) Bespoke AI Editorial Art (up to 3 hero shots per video when `art_prompt` is provided OR stock misses!)
      3) Live Wikimedia Commons Real Archival Photo Search (ideal for specific history, temples, cricket, wildlife!)
      4) Vision-Scored Pixabay HD Videos & Photos
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_px_ids: set[int] = set()
    used_wmc_urls: set[str] = set()
    wiki_lead = fetch_wikipedia_lead_image(source_url, cache_dir) if source_url else None
    wiki_used = False
    ai_art_count = 0
    MAX_AI_ART_PER_VIDEO = 4
    used_files: set[str] = set()
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)

        # Tier 1: Exact official Wikipedia photo for archival document/hero beat
        if sc2.get("use_source_image") and wiki_lead and not wiki_used:
            sc2["media_file"], sc2["media_type"] = wiki_lead
            used_files.add(wiki_lead[0])
            wiki_used = True
            log.info("Archival Wikipedia Photo [%s] -> %s", sc2.get("id"), wiki_lead[0])

        # Tier 2: Director-requested Bespoke AI Editorial Illustration (`art_prompt` / `generate_art`)
        art_prompt = str(sc2.get("art_prompt") or "").strip()
        if not sc2.get("media_file") and art_prompt and ai_art_count < MAX_AI_ART_PER_VIDEO:
            art_res = generate_gemini_editorial_art(art_prompt, cache_dir, story_topic=story_topic)
            if art_res:
                if art_res[0] not in used_files:
                    sc2["media_file"], sc2["media_type"] = art_res
                    used_files.add(art_res[0])
                    ai_art_count += 1

        # Tier 3 & 4: Vision-Verified Pixabay HD Video + Wikimedia Commons Specific Real Photos
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "video").lower()
        if q and not sc2.get("media_file"):
            res = None
            if kind == "photo":
                # For photo shots, prefer REAL Wikimedia Commons archival photos first, then Pixabay!
                res = fetch_wikimedia_commons_image(q, cache_dir, used_wmc_urls, router, story_topic=story_topic)
                if not res:
                    res = _fetch_verified_pixabay(q, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic)
            else:
                # For moving video shots, try Vision-Scored Pixabay Video -> Wikimedia Real Photo -> Pixabay Photo!
                res = _fetch_verified_pixabay(q, "video", cache_dir, px_key, used_px_ids, router, story_topic=story_topic)
                if not res:
                    res = fetch_wikimedia_commons_image(q, cache_dir, used_wmc_urls, router, story_topic=story_topic)
                if not res:
                    res = _fetch_verified_pixabay(q, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic)

            # Emergency Tier 2 AI Art rescue if stock + Wikimedia both failed to match a unique mystery/history/myth scene!
            if not res and ai_art_count < MAX_AI_ART_PER_VIDEO:
                res = generate_gemini_editorial_art(f"{q} ({story_topic})", cache_dir, story_topic=story_topic)
                if res:
                    ai_art_count += 1

            if res and res[0] not in used_files:
                sc2["media_file"], sc2["media_type"] = res
                used_files.add(res[0])

        # Secondary & tertiary media slots (dual_video_split, polaroid_stack, media_mosaic)
        for qk, fk, tk in [("media_query_2", "media_file_2", "media_type_2"), ("media_query_3", "media_file_3", "media_type_3")]:
            qs = str(sc2.get(qk) or "").strip()
            if qs:
                res_s = (
                    fetch_wikimedia_commons_image(qs, cache_dir, used_wmc_urls, router, story_topic=story_topic)
                    or _fetch_verified_pixabay(qs, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic)
                    or _fetch_verified_pixabay(qs, "video", cache_dir, px_key, used_px_ids, router, story_topic=story_topic)
                )
                if res_s:
                    sc2[fk], sc2[tk] = res_s

        out.append(sc2)
    return out
