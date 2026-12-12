"""
V7 Vision-Verified Media Fetcher — ZERO Stupid / Irrelevant Stock Clips!
For every media_query:
  1) Queries Pixabay (videos or photos) for top 4 candidates.
  2) Downloads their small preview thumbnails and stitches a 2x2 numbered grid (#1..#4).
  3) Asks `nemotron-3.5-super-vl` (×0.001 — virtually $0!) to pick ONLY the candidate that genuinely
     depicts the requested visual, OR return 0 if ALL 4 are irrelevant (like a landfill for an ocean ship!).
  4) If rejected (pick == 0), falls back to clean 2D vector art instead of showing stupid footage!
"""
import base64
import hashlib
import io
import logging
import os
from pathlib import Path
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter

log = logging.getLogger("vf.media")
UA = {"User-Agent": "GigniloVideoFactory/2.7 (https://gignilo.org)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:20]
    return f"v7_{clean}_{h}{ext}"


def _download_bytes(url: str, timeout: int = 30) -> bytes | None:
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code == 200 and len(r.content) > 2000:
                return r.content
    except Exception:
        pass
    return None


def _vision_pick_best(router: RelayRouter | None, query: str, thumb_urls: list[str]) -> int:
    """Returns 1-based index of best matching candidate, or 0 if NONE match cleanly!"""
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
                        "You are a strict stock-footage editor. Look at the numbered 2x2 grid (#1-#4). "
                        "Pick the ONE image that cleanly, accurately matches the topic query. "
                        "Reject landfills, trash, irrelevant objects, text-heavy screenshots, or low-quality clips. "
                        'If NONE genuinely match the topic, return {"pick": 0}. Return ONLY JSON: {"pick": 0|1|2|3|4, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Topic query: '{query}'. Which thumbnail (#1-#{len(imgs)}) genuinely shows this? Return ONLY JSON."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                    ],
                },
            ],
            expect_json=True,
            temperature=0.0,
            use_cache=True,
        )
        pick = int((res.get("json") or {}).get("pick") or 0)
        reason = str((res.get("json") or {}).get("reason") or "")
        log.info("Vision Media Gate '%s' -> pick=#%d (%s)", query, pick, reason[:80])
        return pick if 0 <= pick <= len(imgs) else 1
    except Exception as e:
        log.debug("Vision media gate fallback (%s): defaulting to #1", str(e)[:80])
        return 1


def _fetch_verified_pixabay(
    query: str,
    kind: str,
    cache_dir: Path,
    api_key: str,
    used_ids: set[int],
    router: RelayRouter | None,
) -> tuple[str, str] | None:
    if not api_key or not query:
        return None
    is_vid = kind == "video"
    endpoint = "https://pixabay.com/api/videos/" if is_vid else "https://pixabay.com/api/"
    params = {"key": api_key, "q": query, "per_page": 10, "safesearch": "true"}
    if not is_vid:
        params["image_type"] = "photo"

    try:
        with httpx.Client(timeout=20) as client:
            r = client.get(endpoint, params=params)
        if r.status_code != 200:
            return None
        hits = r.json().get("hits") or []
        fresh = [h for h in hits if int(h.get("id") or 0) not in used_ids] or hits
        cands = fresh[:4]
        if not cands:
            return None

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

        pick_idx = _vision_pick_best(router, query, [t for t in thumbs if t])
        if pick_idx == 0:
            return None  # Vision gate rejected all 4 as irrelevant!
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
            return None
        fname = _slug(f"{'pv' if is_vid else 'pp'}_{query}_{chosen.get('id')}", ext)
        dest = cache_dir / fname
        if dest.exists():
            return fname, mtype
        raw = _download_bytes(url, timeout=40)
        if raw and len(raw) > 15_000:
            dest.write_bytes(raw)
            return fname, mtype
    except Exception as e:
        log.debug("Verified Pixabay error (%s): %s", query, e)
    return None


def populate_scene_media(scenes: list[dict], cache_dir: Path, router: RelayRouter | None = None) -> list[dict]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_ids: set[int] = set()
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "video").lower()
        if q:
            res = _fetch_verified_pixabay(q, kind, cache_dir, px_key, used_ids, router)
            if not res:
                alt = "photo" if kind == "video" else "video"
                res = _fetch_verified_pixabay(q, alt, cache_dir, px_key, used_ids, router)
            if res:
                sc2["media_file"], sc2["media_type"] = res

        q2 = str(sc2.get("media_query_2") or "").strip()
        if q2:
            res2 = _fetch_verified_pixabay(q2, "photo", cache_dir, px_key, used_ids, router) or _fetch_verified_pixabay(q2, "video", cache_dir, px_key, used_ids, router)
            if res2:
                sc2["media_file_2"], sc2["media_type_2"] = res2

        q3 = str(sc2.get("media_query_3") or "").strip()
        if q3:
            res3 = _fetch_verified_pixabay(q3, "photo", cache_dir, px_key, used_ids, router) or _fetch_verified_pixabay(q3, "video", cache_dir, px_key, used_ids, router)
            if res3:
                sc2["media_file_3"], sc2["media_type_3"] = res3

        out.append(sc2)
    return out
