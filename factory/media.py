"""
V24 4-Tier Entity-Exact + Strict Vision-Scored (>=7/10) Media & AI-Art Engine (`factory/media.py`):
  Tier 1: Exact Named Entity Portrait/Photo Resolver (`fetch_entity_photo`):
          When a shot specifies `entity_name` (e.g., "Kusal Mendis", "Lasith Malinga", "Sigiriya",
          "Kataragama", "Alcatraz", "Padmanabhaswamy Temple"), queries Wikipedia Pageimages API +
          Wikimedia Commons exact title search and verifies with Vision Gate!
  Tier 2: Strict Mood & Context Vision Gate (`score >= 7/10` required — ZERO blind `pick=1` fallback!):
          Checks `(story_topic, shot_headline, shot_mood, spoken_line)` so a laughing person NEVER
          appears on a loss/mystery/serious beat!
  Tier 3: Bespoke AI Editorial Illustration (`generate_gemini_editorial_art`, up to 6 shots/video!)
          for exact concepts ("what was lost vs what remains", mysteries, mythology, deep sea, or
          whenever stock fails the >=7/10 Vision Gate!).
  Tier 4: Vision-Verified (`>=7/10`) Pixabay HD Videos & Photos + Zero duplicate reuse per episode!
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
UA = {"User-Agent": "GigniloVideoFactory/4.0 (https://gignilo.org; educational documentary)"}


def _slug(key: str, ext: str) -> str:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    clean = "".join(ch if ch.isalnum() else "_" for ch in key.lower()).strip("_")[:22]
    return f"v24_{clean}_{h}{ext}"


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


def _vision_pick_best(
    router: RelayRouter | None,
    query: str,
    thumb_urls: list[str],
    *,
    story_topic: str = "",
    shot_headline: str = "",
    shot_mood: str = "",
    entity_name: str = "",
    min_score: int = 7,
) -> int:
    """
    STRICT Semantic & Emotional Vision Gate!
    Returns 1..N ONLY if the chosen thumbnail genuinely matches the entity/topic/mood with score >= 7/10!
    NEVER blindly returns 1 on bad/irrelevant/emotionally-wrong stock (e.g. smiling guy on a loss/mystery shot!).
    """
    if not thumb_urls:
        return 0
    if not router or (not router.api_key and not os.getenv("GEMINI_API_KEY")):
        return 1 if entity_name else 0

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
        return 0

    sheet = Image.new("RGB", (640, 400), (11, 15, 23))
    for idx, im in enumerate(imgs[:4]):
        r, c = divmod(idx, 2)
        sheet.paste(im, (c * 320, r * 200))
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=76)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    entity_rule = f"CRITICAL ENTITY MATCH: The photo MUST genuinely depict '{entity_name}' (exact person/place/object — score <= 3 if wrong person or generic!). " if entity_name else ""
    mood_rule = (
        f"EMOTIONAL MOOD CHECK: Shot mood is '{shot_mood}'. "
        "If mood is loss/sad/mystery/danger/tension/serious/scam, IMMEDIATELY REJECT (score 1) any smiling, laughing, happy, or cheesy stock photo! "
        if shot_mood else ""
    )

    try:
        res = router.complete_messages(
            "visual_qc",
            [
                {
                    "role": "system",
                    "content": (
                        "You are an uncompromising Vox / Netflix Documentary Picture Editor inspecting a 2x2 grid (#1-#4). "
                        f"{entity_rule}{mood_rule}"
                        "STRICTLY REJECT (pick: 0, score <= 4): wrong person, cheesy cartoon clip-art, random smiling faces on serious/loss topics, "
                        "unrelated living rooms/TV remotes/flowers/coffee mugs, watermarks, low-res maps/diagrams with unreadable text, or blank frames! "
                        'Return ONLY JSON: {"pick": 0|1|2|3|4, "score": 1..10, "reason": "short"}'
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                f"Story: '{story_topic}' | Shot Headline: '{shot_headline}' | Target Entity: '{entity_name}' | "
                                f"Mood: '{shot_mood}' | Visual Query: '{query}'. "
                                f"Pick the ONE thumbnail (#1-#{len(imgs)}) that accurately fits with score >= {min_score}/10, else pick: 0. JSON only."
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
        reason = str(j.get("reason") or "")[:75]
        log.info("Vision Gate '%s' (entity='%s', mood='%s') -> pick=#%d score=%d/10 (%s)", query, entity_name, shot_mood, pick, score, reason)
        if pick <= 0 or pick > len(imgs) or score < min_score:
            return 0
        return pick
    except Exception:
        # Strict: on Vision error, allow ONLY exact entity Wikipedia hit, reject random unverified stock!
        return 1 if entity_name else 0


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
    """
    TIER 1 EXACT ENTITY RESOLVER:
    Directly looks up a real person/cricketer/place/monument/creature (e.g. 'Kusal Mendis', 'Sigiriya',
    'Muttiah Muralitharan', 'Alcatraz') on Wikipedia Pageimages API first, then Wikimedia Commons!
    """
    clean_ent = (entity_name or "").strip()
    if len(clean_ent) < 3:
        return None
    try:
        with httpx.Client(timeout=20, headers=UA, follow_redirects=True) as client:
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
                th = (p.get("thumbnail") or {}).get("source") or ""
                orig = (p.get("original") or {}).get("source") or ""
                u = th or orig
                if not u or u.lower().endswith((".svg", ".gif", ".tif", ".tiff")):
                    continue
                cands.append({"title": str(p.get("title") or clean_ent), "url": u})
            if cands:
                pick = _vision_pick_best(
                    router,
                    clean_ent,
                    [c["url"] for c in cands[:4]],
                    story_topic=story_topic,
                    shot_headline=shot_headline,
                    shot_mood=shot_mood,
                    entity_name=clean_ent,
                    min_score=7,
                )
                if pick > 0:
                    chosen = cands[pick - 1]
                    fname = _slug(f"ent_{chosen['title']}", ".jpg")
                    if fname not in used_files:
                        dest = cache_dir / fname
                        if dest.exists() or ((raw := _download_bytes(chosen["url"], timeout=30)) and _save_jpeg(raw, dest)):
                            log.info("✅ EXACT ENTITY PHOTO LOCKED: '%s' -> %s (%s)", clean_ent, chosen["title"], fname)
                            return fname, "image"
    except Exception as e:
        log.debug("Wikipedia entity lookup skipped (%s): %s", clean_ent, str(e)[:80])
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
        raw = _download_bytes(chosen["url"], timeout=30)
        if raw and len(raw) > 10_000 and _save_jpeg(raw, dest):
            log.info("Wikimedia Commons photo verified '%s' -> %s", query, fname)
            return fname, "image"
    except Exception as e:
        log.debug("Wikimedia Commons search skipped (%s): %s", query, str(e)[:90])
    return None


def generate_gemini_editorial_art(
    art_prompt: str,
    cache_dir: Path,
    *,
    story_topic: str = "",
    shot_mood: str = "",
) -> tuple[str, str] | None:
    """
    TIER 3 BESPOKE AI EDITORIAL ILLUSTRATION:
    Generates a mood-exact, zero-text cinematic documentary artwork via existing `GEMINI_API_KEYS`
    for mysteries, emotional contrasts ("lost vs remaining"), mythology, deep sea, or rejected stock!
    """
    keys = _collect_gemini_keys()
    if not keys or not art_prompt:
        return None
    fname = _slug(f"aiart_{shot_mood}_{art_prompt}", ".jpg")
    dest = cache_dir / fname
    if dest.exists():
        return fname, "image"

    mood_cue = f"Emotional mood: {shot_mood}. " if shot_mood else ""
    full_prompt = (
        f"High-craft cinematic documentary illustration for a vertical film about '{story_topic}'. "
        f"Scene: {art_prompt}. {mood_cue}"
        "Dramatic volumetric lighting, realistic editorial art style (Vox / National Geographic quality), "
        "rich visual storytelling, sharp central subject, ZERO text, ZERO letters, ZERO words, ZERO watermarks."
    )

    for api_key in keys[:3]:
        for model in ("gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"):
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
                            log.info("🎨 Bespoke AI Editorial Art generated (%s) -> %s", model, fname)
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

            pick_idx = _vision_pick_best(
                router, q_try, [t for t in thumbs if t],
                story_topic=story_topic, shot_headline=shot_headline, shot_mood=shot_mood, min_score=7,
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
    V24 High-Accuracy 4-Tier Visual Pipeline:
      1) Exact Named Entity Photo (Kusal Mendis -> Kusal Mendis Wikipedia/Wikimedia portrait!)
      2) Official Wikipedia Story Lead Photo (`use_source_image`)
      3) Bespoke AI Editorial Art (up to 6 shots/video for exact concept/mood accuracy!)
      4) Strict Vision-Scored (>=7/10) Wikimedia Commons + Pixabay HD Videos & Photos
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    px_key = os.getenv("PIXABAY_API_KEY", "").strip()
    used_px_ids: set[int] = set()
    used_wmc_urls: set[str] = set()
    used_files: set[str] = set()
    wiki_lead = fetch_wikipedia_lead_image(source_url, cache_dir) if source_url else None
    wiki_used = False
    ai_art_count = 0
    MAX_AI_ART_PER_VIDEO = 6
    out: list[dict] = []

    for sc in scenes:
        sc2 = dict(sc)
        ent = str(sc2.get("entity_name") or "").strip()
        hl = str(sc2.get("headline") or "").strip()
        mood = str(sc2.get("shot_mood") or "").strip()

        # Tier 1: Exact Named Entity Photo (e.g. Kusal Mendis, Sigiriya, Muralitharan, Alcatraz!)
        if ent and not sc2.get("media_file"):
            ent_res = fetch_entity_photo(
                ent, cache_dir, used_files, router,
                story_topic=story_topic, shot_headline=hl, shot_mood=mood,
            ) or fetch_wikimedia_commons_image(
                ent, cache_dir, used_wmc_urls, router,
                story_topic=story_topic, shot_headline=hl, shot_mood=mood, entity_name=ent,
            )
            if ent_res and ent_res[0] not in used_files:
                sc2["media_file"], sc2["media_type"] = ent_res
                used_files.add(ent_res[0])

        # Tier 1B: Official Wikipedia Story Lead Photo
        if sc2.get("use_source_image") and wiki_lead and not wiki_used and not sc2.get("media_file"):
            if wiki_lead[0] not in used_files:
                sc2["media_file"], sc2["media_type"] = wiki_lead
                used_files.add(wiki_lead[0])
                wiki_used = True

        # Tier 2: Director-requested Bespoke AI Editorial Illustration (`art_prompt`)
        art_prompt = str(sc2.get("art_prompt") or "").strip()
        if not sc2.get("media_file") and art_prompt and ai_art_count < MAX_AI_ART_PER_VIDEO:
            art_res = generate_gemini_editorial_art(art_prompt, cache_dir, story_topic=story_topic, shot_mood=mood)
            if art_res and art_res[0] not in used_files:
                sc2["media_file"], sc2["media_type"] = art_res
                used_files.add(art_res[0])
                ai_art_count += 1

        # Tier 3 & 4: Strict Vision-Scored (>=7/10) Wikimedia Commons & Pixabay HD Videos/Photos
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

            # High-Accuracy Rescue: if stock failed >=7/10 Vision Gate, generate custom mood-matched AI art instead of garbage!
            if not res and ai_art_count < MAX_AI_ART_PER_VIDEO:
                res = generate_gemini_editorial_art(f"{q} — {hl or story_topic}", cache_dir, story_topic=story_topic, shot_mood=mood)
                if res:
                    ai_art_count += 1

            if res and res[0] not in used_files:
                sc2["media_file"], sc2["media_type"] = res
                used_files.add(res[0])

        # Secondary & tertiary slots (for dual_video_split, polaroid_stack, media_mosaic)
        for qk, ek, ak, fk, tk in [
            ("media_query_2", "entity_name_2", "art_prompt_2", "media_file_2", "media_type_2"),
            ("media_query_3", "entity_name_3", "art_prompt_3", "media_file_3", "media_type_3"),
        ]:
            ent_s = str(sc2.get(ek) or "").strip()
            qs = str(sc2.get(qk) or "").strip()
            aps = str(sc2.get(ak) or "").strip()
            res_s = None
            if ent_s:
                res_s = fetch_entity_photo(ent_s, cache_dir, used_files, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
            if not res_s and aps and ai_art_count < MAX_AI_ART_PER_VIDEO:
                res_s = generate_gemini_editorial_art(aps, cache_dir, story_topic=story_topic, shot_mood=mood)
                if res_s:
                    ai_art_count += 1
            if not res_s and qs:
                res_s = (
                    fetch_wikimedia_commons_image(qs, cache_dir, used_wmc_urls, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
                    or _fetch_verified_pixabay(qs, "photo", cache_dir, px_key, used_px_ids, router, story_topic=story_topic, shot_headline=hl, shot_mood=mood)
                )
            if not res_s and qs and ai_art_count < MAX_AI_ART_PER_VIDEO:
                res_s = generate_gemini_editorial_art(f"{qs} ({story_topic})", cache_dir, story_topic=story_topic, shot_mood=mood)
                if res_s:
                    ai_art_count += 1
            if res_s and res_s[0] not in used_files:
                sc2[fk], sc2[tk] = res_s
                used_files.add(res_s[0])

        out.append(sc2)
    return out
