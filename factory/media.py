import hashlib
import logging
import os
from pathlib import Path
import httpx

log = logging.getLogger("vf.media")


def _slug(q: str, tag: str) -> str:
    h = hashlib.sha1(f"{q}|{tag}".encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in q.lower()).strip("_")[:22]
    return f"{clean}_{h}"


def _download(url: str, dest: Path) -> bool:
    try:
        with httpx.Client(timeout=35, follow_redirects=True) as client:
            r = client.get(url, headers={"User-Agent": "GigniloVideoFactory/1.6 (https://gignilo.org)"})
            if r.status_code != 200 or len(r.content) < 6000:
                return False
            dest.write_bytes(r.content)
            return True
    except Exception as e:
        log.debug("Download failed for %s: %s", url[:80], e)
        return False


def _try_pixabay_video(query: str, cache_dir: Path, api_key: str) -> tuple[str, str] | None:
    if not api_key:
        return None
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get(
                "https://pixabay.com/api/videos/",
                params={"key": api_key, "q": query, "per_page": 6, "safesearch": "true"},
            )
            if r.status_code != 200:
                return None
            hits = r.json().get("hits") or []
            if not hits:
                return None
            # Prefer portrait/vertical clips if present, else crisp medium clip
            pick = next(
                (h for h in hits if ((h.get("videos") or {}).get("medium") or {}).get("height", 0) > ((h.get("videos") or {}).get("medium") or {}).get("width", 0)),
                hits[0],
            )
            vids = pick.get("videos") or {}
            url = (vids.get("medium") or {}).get("url") or (vids.get("small") or {}).get("url")
            if not url:
                return None
            fname = f"{_slug(query, 'pv')}.mp4"
            dest = cache_dir / fname
            if dest.exists() or _download(url, dest):
                return fname, "video"
    except Exception as e:
        log.debug("Pixabay video error (%s): %s", query, e)
    return None


def _try_pixabay_photo(query: str, cache_dir: Path, api_key: str) -> tuple[str, str] | None:
    if not api_key:
        return None
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get(
                "https://pixabay.com/api/",
                params={"key": api_key, "q": query, "image_type": "photo", "per_page": 6, "safesearch": "true"},
            )
            if r.status_code != 200:
                return None
            hits = r.json().get("hits") or []
            if not hits:
                return None
            url = hits[0].get("largeImageURL") or hits[0].get("webformatURL")
            if not url:
                return None
            fname = f"{_slug(query, 'pp')}.jpg"
            dest = cache_dir / fname
            if dest.exists() or _download(url, dest):
                return fname, "image"
    except Exception as e:
        log.debug("Pixabay photo error (%s): %s", query, e)
    return None


def _try_wikimedia_image(query: str, cache_dir: Path) -> tuple[str, str] | None:
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get(
                "https://commons.wikimedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": query,
                    "gsrnamespace": 6,
                    "gsrlimit": 5,
                    "prop": "imageinfo",
                    "iiprop": "url|mime",
                    "iiurlwidth": 1200,
                    "format": "json",
                },
                headers={"User-Agent": "GigniloVideoFactory/1.6 (https://gignilo.org)"},
            )
            if r.status_code != 200:
                return None
            pages = (r.json().get("query") or {}).get("pages") or {}
            for pg in pages.values():
                info = (pg.get("imageinfo") or [{}])[0]
                mime = str(info.get("mime") or "")
                if "jpeg" not in mime and "png" not in mime:
                    continue
                url = info.get("thumburl") or info.get("url")
                if not url:
                    continue
                ext = ".png" if "png" in mime else ".jpg"
                fname = f"{_slug(query, 'wiki')}{ext}"
                dest = cache_dir / fname
                if dest.exists() or _download(url, dest):
                    return fname, "image"
    except Exception as e:
        log.debug("Wikimedia error (%s): %s", query, e)
    return None


def _try_nasa_image(query: str, cache_dir: Path) -> tuple[str, str] | None:
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get("https://images-api.nasa.gov/search", params={"q": query, "media_type": "image"})
            if r.status_code != 200:
                return None
            items = ((r.json().get("collection") or {}).get("items")) or []
            for it in items[:5]:
                link = next((l.get("href") for l in (it.get("links") or []) if str(l.get("href", "")).endswith(".jpg")), None)
                if link:
                    fname = f"{_slug(query, 'nasa')}.jpg"
                    dest = cache_dir / fname
                    if dest.exists() or _download(link, dest):
                        return fname, "image"
    except Exception as e:
        log.debug("NASA error (%s): %s", query, e)
    return None


def populate_scene_media(scenes: list[dict], cache_dir: Path) -> list[dict]:
    """Downloads real topic-matched B-roll clips/photos into engine/public/cache/ for scenes with visual_query."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)
        q = str(sc2.get("visual_query") or "").strip()
        if not q:
            out.append(sc2)
            continue

        hint = str(sc2.get("media_hint") or "video").lower()
        res = None
        if hint == "nasa":
            res = _try_nasa_image(q, cache_dir) or _try_pixabay_video(q, cache_dir, px_key) or _try_wikimedia_image(q, cache_dir)
        elif hint == "photo":
            res = _try_pixabay_photo(q, cache_dir, px_key) or _try_wikimedia_image(q, cache_dir) or _try_pixabay_video(q, cache_dir, px_key)
        else:
            res = _try_pixabay_video(q, cache_dir, px_key) or _try_pixabay_photo(q, cache_dir, px_key) or _try_wikimedia_image(q, cache_dir)

        if res:
            sc2["media_file"], sc2["media_type"] = res
            log.info("Media [%s] '%s' -> %s (%s)", sc2.get("id"), q, res[0], res[1])
        else:
            log.info("Media [%s] '%s' -> editorial surface fallback", sc2.get("id"), q)
        out.append(sc2)

    return out
