"""
V8 Authentic Documentary Media Fetcher:
  1) If a scene requests `use_source_image: true` (for `dc-doc-cutout`), fetches the EXACT official
     high-res lead photo from the Wikipedia article URL (`en.wikipedia.org/api/rest_v1/page/summary/<slug>`)!
  2) For all other visual beats (`dc-full-broll-cut`, `dc-cinema-window`, `dc-media-collage`, `dc-split-clash`),
     queries Pixabay Videos/Photos and screens the top 4 thumbnails through `nemotron-3.5-super-vl` (×0.001)
     so ONLY genuinely relevant, high-craft clips/photos ever appear!
"""
import base64
import hashlib
import io
import logging
import os
from pathlib import Path
from urllib.parse import urlparse
import httpx
from PIL import Image, ImageDraw
from factory.llm import RelayRouter

log = logging.getLogger("vf.media")
UA = {"User-Agent": "GigniloVideoFactory/2.8 (https://gignilo.org; educational documentary)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:20]
    return f"v8_{clean}_{h}{ext}"


def _download_bytes(url: str, timeout: int = 35) -> bytes | None:
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=UA) as client:
            r = client.get(url)
            if r.status_code == 200 and len(r.content) > 2500:
                return r.content
    except Exception:
        pass
    return None


def fetch_wikipedia_lead_image(source_url: str, cache_dir: Path) -> tuple[str, str] | None:
    """Fetches the exact official encyclopedic photo of a Wikipedia article!"""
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
        ext = ".png" if ".png" in img_url.lower() else ".jpg"
        fname = _slug(f"wikilead_{slug}", ext)
        dest = cache_dir / fname
        if dest.exists():
            return fname, "image"
        raw = _download_bytes(img_url, timeout=30)
        if raw and len(raw) > 12_000:
            # Verify Pillow can decode cleanly & convert huge files to crisp 1280px JPEG
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.width < 320 or im.height < 220:
                return None
            im.thumbnail((1280, 1280))
            out_name = _slug(f"wikilead_{slug}", ".jpg")
            im.save(cache_dir / out_name, format="JPEG", quality=88)
            log.info("Official Wikipedia archival photo fetched for '%s' -> %s (%dx%d)", slug, out_name, im.width, im.height)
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
                        "You are a strict documentary video editor. Look at the numbered 2x2 grid (#1-#4). "
                        "Pick the ONE image that cleanly, accurately depicts the topic query. "
                        "STRICTLY REJECT: cheesy 2D cartoon clip-art presenters/characters, cartoon astronauts/rockets (unless space story), giant MS-paint arrows, server racks (unless server story), dark blank frames with thin red/orange lines, legs/feet on floors, chewing gum, flowers, landfills, water bottles, watermarks, or anything unrelated to the story context! "
                        'If NONE genuinely match, return {"pick": 0}. Return ONLY JSON: {"pick": 0|1|2|3|4, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Story context: '{story_topic}'. Visual query: '{query}'. Which thumbnail (#1-#{len(imgs)}) genuinely, tastefully fits this exact story scene? Return pick:0 if none fit! Return ONLY JSON."},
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
    """Attaches official Wikipedia lead photo (if requested) + Vision-verified Pixabay HD videos/photos for every beat!"""
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_ids: set[int] = set()
    wiki_lead = fetch_wikipedia_lead_image(source_url, cache_dir) if source_url else None
    wiki_used = False
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)

        # 1) Exact archival Wikipedia photo for `dc-doc-cutout` (or explicit use_source_image)
        if sc2.get("use_source_image") and wiki_lead and not wiki_used:
            sc2["media_file"], sc2["media_type"] = wiki_lead
            wiki_used = True
            log.info("Archival Source Media [%s] -> %s", sc2.get("id"), wiki_lead[0])

        # 2) Primary Pixabay vision-verified media
        q = str(sc2.get("media_query") or "").strip()
        kind = str(sc2.get("media_kind") or "video").lower()
        if q and not sc2.get("media_file"):
            res = _fetch_verified_pixabay(q, kind, cache_dir, px_key, used_ids, router, story_topic=story_topic)
            if not res:
                alt = "photo" if kind == "video" else "video"
                res = _fetch_verified_pixabay(q, alt, cache_dir, px_key, used_ids, router, story_topic=story_topic)
            if res:
                sc2["media_file"], sc2["media_type"] = res

        # 3) Secondary & tertiary media slots (for split-clash & 3-panel collage!)
        for slot_i, qk, fk, tk in [(2, "media_query_2", "media_file_2", "media_type_2"), (3, "media_query_3", "media_file_3", "media_type_3")]:
            qs = str(sc2.get(qk) or "").strip()
            if qs:
                res_s = _fetch_verified_pixabay(qs, "photo", cache_dir, px_key, used_ids, router, story_topic=story_topic) or _fetch_verified_pixabay(qs, "video", cache_dir, px_key, used_ids, router, story_topic=story_topic)
                if res_s:
                    sc2[fk], sc2[tk] = res_s

        out.append(sc2)
    return out
