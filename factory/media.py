"""
Curated Mixed-Media Documentary Fetcher (Photos + Short HD Videos for Framed Windows ONLY).
- Supports explicit `wiki_file` / `media_url` for exact historical/science authenticity.
- Supports `media_query` with `media_kind` ("video" | "photo") using Pixabay + Wikimedia Commons fallback.
- Rejects tiny thumbnails and avoids duplicate clips across scenes!
"""
import hashlib
import logging
import os
from pathlib import Path
import httpx

log = logging.getLogger("vf.media")
UA = {"User-Agent": "GigniloVideoFactory/2.5 (https://gignilo.org; educational documentary)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:20]
    return f"mm_{clean}_{h}{ext}"


def _download(url: str, dest: Path, min_bytes: int = 12_000) -> bool:
    try:
        with httpx.Client(timeout=35, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code != 200 or len(r.content) < min_bytes:
                return False
            dest.write_bytes(r.content)
            return True
    except Exception as e:
        log.debug("Download failed (%s): %s", url[:60], e)
        return False


def _fetch_pixabay_video(query: str, cache_dir: Path, api_key: str, used_ids: set[int]) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get("https://pixabay.com/api/videos/", params={"key": api_key, "q": query, "per_page": 10, "safesearch": "true"})
            if r.status_code != 200:
                return None
            hits = r.json().get("hits") or []
            if not hits:
                return None
            fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
            pick = next((h for h in fresh if int(h.get("duration") or 0) >= 4), fresh[0])
            used_ids.add(int(pick.get("id") or 0))
            vids = pick.get("videos") or {}
            url = (vids.get("medium") or {}).get("url") or (vids.get("small") or {}).get("url")
            if not url:
                return None
            fname = _slug(f"pv_{query}_{pick.get('id')}", ".mp4")
            dest = cache_dir / fname
            if dest.exists() or _download(url, dest, min_bytes=25_000):
                return fname, "video"
    except Exception as e:
        log.debug("Pixabay video error (%s): %s", query, e)
    return None


def _fetch_pixabay_photo(query: str, cache_dir: Path, api_key: str, used_ids: set[int]) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get("https://pixabay.com/api/", params={"key": api_key, "q": query, "image_type": "photo", "per_page": 10, "safesearch": "true"})
            if r.status_code != 200:
                return None
            hits = r.json().get("hits") or []
            if not hits:
                return None
            fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
            pick = fresh[0]
            used_ids.add(int(pick.get("id") or 0))
            url = pick.get("largeImageURL") or pick.get("webformatURL")
            if not url:
                return None
            fname = _slug(f"pp_{query}_{pick.get('id')}", ".jpg")
            dest = cache_dir / fname
            if dest.exists() or _download(url, dest, min_bytes=15_000):
                return fname, "image"
    except Exception as e:
        log.debug("Pixabay photo error (%s): %s", query, e)
    return None


def _fetch_wikimedia_photo(query: str, cache_dir: Path) -> tuple[str, str] | None:
    if not query:
        return None
    try:
        with httpx.Client(timeout=20, headers=UA) as client:
            r = client.get(
                "https://commons.wikimedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": query,
                    "gsrnamespace": 6,
                    "gsrlimit": 6,
                    "prop": "imageinfo",
                    "iiprop": "url|mime|size",
                    "iiurlwidth": 1200,
                    "format": "json",
                },
            )
            if r.status_code != 200:
                return None
            pages = (r.json().get("query") or {}).get("pages") or {}
            for pg in pages.values():
                info = (pg.get("imageinfo") or [{}])[0]
                mime = str(info.get("mime") or "")
                w = int(info.get("width") or 0)
                if ("jpeg" not in mime and "png" not in mime) or w < 600:
                    continue
                url = info.get("thumburl") or info.get("url")
                if not url:
                    continue
                ext = ".png" if "png" in mime else ".jpg"
                fname = _slug(f"wiki_{query}_{pg.get('pageid')}", ext)
                dest = cache_dir / fname
                if dest.exists() or _download(url, dest, min_bytes=15_000):
                    return fname, "image"
    except Exception as e:
        log.debug("Wikimedia error (%s): %s", query, e)
    return None


def populate_scene_media(scenes: list[dict], cache_dir: Path) -> list[dict]:
    """Fetches topic-matched documentary photos/videos strictly for scenes that have a framed media window."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_ids: set[int] = set()
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "photo").lower()

        if q:
            res = None
            if kind == "video":
                res = _fetch_pixabay_video(q, cache_dir, px_key, used_ids) or _fetch_pixabay_photo(q, cache_dir, px_key, used_ids) or _fetch_wikimedia_photo(q, cache_dir)
            elif kind == "wiki":
                res = _fetch_wikimedia_photo(q, cache_dir) or _fetch_pixabay_photo(q, cache_dir, px_key, used_ids)
            else:
                res = _fetch_pixabay_photo(q, cache_dir, px_key, used_ids) or _fetch_wikimedia_photo(q, cache_dir) or _fetch_pixabay_video(q, cache_dir, px_key, used_ids)
            if res:
                sc2["media_file"], sc2["media_type"] = res
                log.info("Framed Media [%s] '%s' -> %s (%s)", sc2.get("id"), q, res[0], res[1])

        q2 = str(sc2.get("media_query_2") or "").strip()
        if q2:
            res2 = _fetch_pixabay_photo(q2, cache_dir, px_key, used_ids) or _fetch_wikimedia_photo(q2, cache_dir) or _fetch_pixabay_video(q2, cache_dir, px_key, used_ids)
            if res2:
                sc2["media_file_2"], sc2["media_type_2"] = res2
                log.info("Framed Media2 [%s] '%s' -> %s (%s)", sc2.get("id"), q2, res2[0], res2[1])

        out.append(sc2)
    return out
