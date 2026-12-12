"""
V6 Curated Media Fetcher (Strictly Framed Relevant Footage).
Prioritizes Pixabay Moving HD Videos -> Pixabay HD Photos.
Avoids blind Wikimedia keyword dumps that return mismatched random images (like tree trunks!).
"""
import hashlib
import logging
import os
from pathlib import Path
import httpx

log = logging.getLogger("vf.media")
UA = {"User-Agent": "GigniloVideoFactory/2.6 (https://gignilo.org)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:20]
    return f"v6_{clean}_{h}{ext}"


def _download(url: str, dest: Path, min_bytes: int = 15_000) -> bool:
    try:
        with httpx.Client(timeout=35, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code != 200 or len(r.content) < min_bytes:
                return False
            dest.write_bytes(r.content)
            return True
    except Exception:
        return False


def _pixabay_video(query: str, cache_dir: Path, api_key: str, used_ids: set[int]) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    for q_try in [query, " ".join(query.split()[:2])]:
        try:
            with httpx.Client(timeout=20) as client:
                r = client.get("https://pixabay.com/api/videos/", params={"key": api_key, "q": q_try, "per_page": 10, "safesearch": "true"})
                if r.status_code != 200:
                    continue
                hits = r.json().get("hits") or []
                if not hits:
                    continue
                fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
                pick = next((h for h in fresh if int(h.get("duration") or 0) >= 4), fresh[0])
                used_ids.add(int(pick.get("id") or 0))
                vids = pick.get("videos") or {}
                url = (vids.get("medium") or {}).get("url") or (vids.get("small") or {}).get("url")
                if not url:
                    continue
                fname = _slug(f"pv_{q_try}_{pick.get('id')}", ".mp4")
                dest = cache_dir / fname
                if dest.exists() or _download(url, dest, min_bytes=25_000):
                    return fname, "video"
        except Exception:
            pass
    return None


def _pixabay_photo(query: str, cache_dir: Path, api_key: str, used_ids: set[int]) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    for q_try in [query, " ".join(query.split()[:2])]:
        try:
            with httpx.Client(timeout=20) as client:
                r = client.get("https://pixabay.com/api/", params={"key": api_key, "q": q_try, "image_type": "photo", "per_page": 10, "safesearch": "true"})
                if r.status_code != 200:
                    continue
                hits = r.json().get("hits") or []
                if not hits:
                    continue
                fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
                pick = fresh[0]
                used_ids.add(int(pick.get("id") or 0))
                url = pick.get("largeImageURL") or pick.get("webformatURL")
                if not url:
                    continue
                fname = _slug(f"pp_{q_try}_{pick.get('id')}", ".jpg")
                dest = cache_dir / fname
                if dest.exists() or _download(url, dest, min_bytes=15_000):
                    return fname, "image"
        except Exception:
            pass
    return None


def populate_scene_media(scenes: list[dict], cache_dir: Path) -> list[dict]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_ids: set[int] = set()
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "video").lower()
        if q:
            res = _pixabay_video(q, cache_dir, px_key, used_ids) if kind == "video" else _pixabay_photo(q, cache_dir, px_key, used_ids)
            if not res:
                res = _pixabay_photo(q, cache_dir, px_key, used_ids) or _pixabay_video(q, cache_dir, px_key, used_ids)
            if res:
                sc2["media_file"], sc2["media_type"] = res
                log.info("Media [%s] '%s' -> %s (%s)", sc2.get("id"), q, res[0], res[1])

        q2 = str(sc2.get("media_query_2") or "").strip()
        if q2:
            res2 = _pixabay_video(q2, cache_dir, px_key, used_ids) or _pixabay_photo(q2, cache_dir, px_key, used_ids)
            if res2:
                sc2["media_file_2"], sc2["media_type_2"] = res2
        out.append(sc2)
    return out
