import hashlib
import logging
import os
from pathlib import Path
import httpx

log = logging.getLogger("vf.media")


def _slug(q: str) -> str:
    h = hashlib.sha1(q.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in q.lower()).strip("_")[:22]
    return f"vid_{clean}_{h}.mp4"


def _download_mp4(url: str, dest: Path) -> bool:
    try:
        with httpx.Client(timeout=40, follow_redirects=True) as client:
            r = client.get(url, headers={"User-Agent": "GigniloVideoFactory/1.7"})
            if r.status_code != 200 or len(r.content) < 25_000:
                return False
            dest.write_bytes(r.content)
            return True
    except Exception as e:
        log.debug("Video download failed (%s): %s", url[:60], e)
        return False


def fetch_video_only(query: str, cache_dir: Path, api_key: str, used_ids: set[int]) -> str | None:
    """Strictly fetches a real moving MP4 clip from Pixabay Video API. NEVER returns static images."""
    if not api_key or not query:
        return None
    try:
        with httpx.Client(timeout=20) as client:
            r = client.get(
                "https://pixabay.com/api/videos/",
                params={"key": api_key, "q": query, "per_page": 10, "safesearch": "true"},
            )
            if r.status_code != 200:
                log.warning("Pixabay video HTTP %d for '%s'", r.status_code, query)
                return None
            hits = r.json().get("hits") or []
            if not hits:
                return None
            # Avoid repeating the exact same clip ID across scenes in one video!
            fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
            # Prefer crisp medium/small H.264 clips with duration >= 5s
            pick = next((h for h in fresh if int(h.get("duration") or 0) >= 5), fresh[0])
            used_ids.add(int(pick.get("id") or 0))
            vids = pick.get("videos") or {}
            url = (vids.get("medium") or {}).get("url") or (vids.get("small") or {}).get("url")
            if not url:
                return None
            fname = _slug(f"{query}_{pick.get('id')}")
            dest = cache_dir / fname
            if dest.exists() or _download_mp4(url, dest):
                return fname
    except Exception as e:
        log.debug("Pixabay video error (%s): %s", query, e)
    return None


def populate_scene_media(scenes: list[dict], cache_dir: Path) -> list[dict]:
    """Populates real moving MP4 video clips ONLY (never static photos) for scenes requesting video_query or mosaic_queries."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_ids: set[int] = set()
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)
        vq = str(sc2.get("video_query") or "").strip()
        if vq:
            fname = fetch_video_only(vq, cache_dir, px_key, used_ids)
            if fname:
                sc2["media_file"] = fname
                sc2["media_type"] = "video"
                log.info("Video [%s] '%s' -> %s", sc2.get("id"), vq, fname)

        m_queries = sc2.get("mosaic_queries") or []
        if m_queries:
            m_files = []
            for mq in m_queries[:4]:
                fn = fetch_video_only(str(mq), cache_dir, px_key, used_ids)
                if fn:
                    m_files.append(fn)
            if m_files:
                sc2["mosaic_files"] = m_files
                log.info("Mosaic [%s] -> %d live videos", sc2.get("id"), len(m_files))

        out.append(sc2)
    return out
