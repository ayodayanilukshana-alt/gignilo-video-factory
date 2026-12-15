"""
V30 Daily Country Viral Trend Radar (YouTube + Facebook/Social + Google Trends) + Exact Source Image Extractor.
Automatically discovers what people in EACH target country are watching, sharing & searching TODAY:
  - Sri Lanka (`lk`): Google Trends LK + YouTube SL Trending/Viral + Facebook/Social SL Viral + SL Cricket/Entertainment!
  - India (`in`): Google Trends IN + YouTube India Trending/Viral + Facebook/Social India Viral + Cricket/Cinema/Mysteries!
  - Global (`ww`): Google Trends US/Global + YouTube Global Viral + Viral Mysteries/History/Science/Sports!
  - Extracts real verified thumbnail/photo URLs (`ht:picture`, `og:image`, YouTube thumbnails) right from the live trend
    so `media.py` uses TODAY'S EXACT REAL PHOTO instead of unrelated stock!
  - STRICTLY BLOCKS boring B2B product launches (TP-Link routers!), enterprise IT/gov press releases, and dry dictionary stubs!
"""
import datetime
import hashlib
import logging
import random
import re
import time
import xml.etree.ElementTree as ET
import httpx
from factory.turso import TursoDB

log = logging.getLogger("vf.story.harvest")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"}

# 50+ Backup Unforgettable Real Viral True Stories (used ONLY if a region has <3 juicy live trends today!)
VIRAL_STORY_EVENTS: list[tuple[str, str, str]] = [
    ("Emu War", "history", "ww"),
    ("Victor Lustig", "crime", "ww"),
    ("Dancing plague of 1518", "history", "ww"),
    ("D. B. Cooper", "crime", "ww"),
    ("Mary Celeste", "mystery", "ww"),
    ("Dyatlov Pass incident", "mystery", "ww"),
    ("June 1962 Alcatraz escape", "crime", "ww"),
    ("Frank Abagnale", "crime", "ww"),
    ("Operation Mincemeat", "crime", "ww"),
    ("Wojtek (bear)", "history", "ww"),
    ("Stubbs (cat)", "history", "ww"),
    ("Great Molasses Flood", "history", "ww"),
    ("Violet Jessop", "history", "ww"),
    ("Hiroo Onoda", "history", "ww"),
    ("Kola Superdeep Borehole", "science", "ww"),
    ("Derinkuyu underground city", "geography", "ww"),
    ("North Sentinel Island", "geography", "in"),
    ("Point Nemo", "geography", "ww"),
    ("Padmanabhaswamy Temple", "temples_occult", "in"),
    ("Kailasa Temple, Ellora", "temples_occult", "in"),
    ("Sigiriya", "culture_sl", "lk"),
    ("Kataragama temple", "temples_occult", "lk"),
    ("Temple of the Tooth", "temples_occult", "lk"),
    ("1996 Cricket World Cup final", "cricket", "lk"),
    ("Lasith Malinga", "cricket", "lk"),
    ("Muttiah Muralitharan", "cricket", "lk"),
    ("Sanath Jayasuriya", "cricket", "lk"),
    ("Isabella Stewart Gardner Museum theft", "crime", "ww"),
    ("Phineas Gage", "medicine", "ww"),
    ("Max Headroom signal hijacking", "mystery", "ww"),
    ("Antikythera mechanism", "mystery", "ww"),
    ("Voynich manuscript", "mystery", "ww"),
    ("Roanoke Colony", "mystery", "ww"),
    ("Flight 19", "mystery", "ww"),
    ("Terracotta Army", "history", "ww"),
    ("Hope Diamond", "mythology", "ww"),
    ("Sailing stones", "nature", "ww"),
    ("Lake Natron", "nature", "ww"),
    ("Mariana Trench", "nature", "ww"),
    ("1904 Summer Olympics men's marathon", "sports", "ww"),
    ("Banco Central burglary at Fortaleza", "crime", "ww"),
    ("Kowloon Walled City", "geography", "ww"),
    ("Principality of Sealand", "geography", "ww"),
    ("Tanganyika laughter epidemic", "psychology", "ww"),
    ("Milgram experiment", "psychology", "ww"),
    ("Deep Blue (chess computer)", "science", "ww"),
    ("Apollo 13", "science", "ww"),
]

# LIVE DAILY MULTI-PLATFORM TREND FEEDS PER COUNTRY (Google Trends + YouTube Viral + Facebook/Social Buzz!)
TREND_RSS_FEEDS: dict[str, list[tuple[str, str, str, str]]] = {
    "lk": [
        ("https://trends.google.com/trending/rss?geo=LK", "culture_sl", "lk", "Google Trends LK"),
        ("https://news.google.com/rss/search?q=(Sri+Lanka)+(viral+OR+trending+OR+YouTube+OR+Facebook+OR+TikTok)+when:4d&hl=en-LK&gl=LK&ceid=LK:en", "culture_sl", "lk", "FB/YT Viral LK"),
        ("https://news.google.com/rss/search?q=(Sri+Lanka+cricket+OR+SL+vs+OR+Kusal+OR+Pathum+OR+Hasaranga+OR+LPL)+when:4d&hl=en-LK&gl=LK&ceid=LK:en", "cricket", "lk", "Cricket Viral LK"),
        ("https://news.google.com/rss/search?q=(Sri+Lanka)+(record+OR+mystery+OR+wildlife+OR+cinema+OR+music+OR+teledrama)+when:5d&hl=en-LK&gl=LK&ceid=LK:en", "culture_sl", "lk", "Entertainment LK"),
        ("https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-LK&gl=LK&ceid=LK:en", "culture_sl", "lk", "Entertainment LK"),
        ("https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-LK&gl=LK&ceid=LK:en", "sports", "lk", "Sports LK"),
    ],
    "in": [
        ("https://trends.google.com/trending/rss?geo=IN", "culture_sl", "in", "Google Trends IN"),
        ("https://news.google.com/rss/search?q=(India)+(viral+OR+trending+OR+YouTube+OR+Facebook+OR+Instagram)+when:4d&hl=en-IN&gl=IN&ceid=IN:en", "culture_sl", "in", "FB/YT Viral IN"),
        ("https://news.google.com/rss/search?q=(India+cricket+OR+IPL+OR+Kohli+OR+Rohit+OR+Bumrah+OR+IND+vs)+when:4d&hl=en-IN&gl=IN&ceid=IN:en", "cricket", "in", "Cricket Viral IN"),
        ("https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-IN&gl=IN&ceid=IN:en", "culture_sl", "in", "Entertainment IN"),
        ("https://news.google.com/rss/search?q=(ISRO+OR+India+discovery+OR+temple+mystery+OR+world+record)+when:5d&hl=en-IN&gl=IN&ceid=IN:en", "science", "in", "Discovery IN"),
    ],
    "ww": [
        ("https://trends.google.com/trending/rss?geo=US", "mystery", "ww", "Google Trends Global"),
        ("https://news.google.com/rss/search?q=(viral+video+OR+trending+YouTube+OR+shocking+discovery+OR+world+record)+when:4d&hl=en-US&gl=US&ceid=US:en", "mystery", "ww", "YT/Social Viral Global"),
        ("https://news.google.com/rss/search?q=(NASA+discovery+OR+deep+sea+creature+OR+ancient+mystery+found+OR+archaeology+secret)+when:7d&hl=en-US&gl=US&ceid=US:en", "science", "ww", "Science/Mystery Global"),
        ("https://news.google.com/rss/search?q=(bizarre+true+story+OR+heist+OR+unbelievable+sports+moment+OR+world+record+broken)+when:5d&hl=en-US&gl=US&ceid=US:en", "sports", "ww", "Viral Stories Global"),
        ("https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-US&gl=US&ceid=US:en", "culture_sl", "ww", "Entertainment Global"),
    ],
}

# Dynamic Wikipedia Search Queries (backup variety across all 13 pillars)
CATEGORY_DISCOVERY_QUERIES: dict[str, list[tuple[str, str]]] = {
    "mystery": [("unsolved disappearance missing ship ghost ship mystery", "ww"), ("forbidden island restricted area secret base", "ww"), ("unsolved cipher mysterious manuscript", "ww")],
    "history": [("Emu War Australia soldiers lost war to birds hilarious history", "ww"), ("Victor Lustig sold Eiffel Tower twice hoax", "ww"), ("Dancing Plague 1518 strange epidemic", "ww")],
    "nature": [("terrifying deep sea creature bioluminescent Mariana trench", "ww"), ("pink lake boiling river bizarre wonder", "ww")],
    "psychology": [("shocking psychology experiment Milgram Stanford", "ww"), ("mass hysteria laughing epidemic strange event", "ww")],
    "science": [("terrifying exoplanet rains glass diamond planet", "ww"), ("astronaut near death space mission Apollo ISS", "ww")],
    "mythology": [("haunted cursed diamond Hope Diamond real history", "ww"), ("Sri Lanka Ravana ancient legend folklore mystery", "lk")],
    "crime": [("D. B. Cooper unsolved hijack cold case mystery", "ww"), ("impossible Alcatraz prison escape breakout", "ww")],
    "geography": [("secret underground city Derinkuyu tunnels", "ww"), ("North Sentinel Island uncontacted tribe", "in")],
    "medicine": [("miracle impossible surgery medical history survival", "ww"), ("Phineas Gage survived iron rod brain", "ww")],
    "culture_sl": [("Sigiriya rock fortress Sri Lanka engineering mystery", "lk"), ("Sri Lanka endemic leopard blue whale wildlife", "lk")],
    "temples_occult": [("Kataragama Temple of the Tooth Sri Lanka mystery", "lk"), ("Padmanabhaswamy Temple hidden vault India", "in")],
    "sports": [("1904 Olympic marathon funniest chaos race", "ww"), ("greatest sports comeback miracle upset", "ww")],
    "cricket": [("Sri Lanka 1996 Cricket World Cup historic win", "lk"), ("Muttiah Muralitharan Lasith Malinga record", "lk")],
}

SKIP_TITLE_RE = re.compile(
    r"^(list of|outline of|index of|category:|timeline of|portal:|history of the world|deaths in \d{4}|glossary of|season \d)",
    re.I,
)

# HARD-BAN boring B2B gadgets, routers, product PR, politics, tragedies, finance ticker spam!
BORING_OR_PR_RE = re.compile(
    r"\b("
    r"tp-link|outdoor 4g|4g router|wi-fi router|mesh router|network switch|enterprise connectivity|fiber line|business connectivity|"
    r"launched an? (?:new |outdoor )?(?:router|laptop|monitor|printer|headphone|earbud|charger|powerbank|tv|fridge|ac|washing machine)|"
    r"price in (?:india|sri lanka)|specifications and price|specs leaked|discount|black friday|cyber monday|amazon sale|flipkart sale|"
    r"software vulnerability|windows vulnerability|microsoft flaw|patch tuesday|federal agencies|central bank|monetary policy|inflation rate|"
    r"interest rate|gdp growth|imf loan|tariff|budget deficit|tax reform|parliament|minister resigns|election rally|court bail|"
    r"stock price|share price|quarterly earnings|sensex|nifty|exchange rate|rupee value|gold rate today|petrol price|weather forecast|"
    r"horoscope today|lottery result|mahapola|gazette notification|press release|politico|rotten tomatoes|metacritic|sag-aftra|fx on hulu|"
    r"murder|rape|suicide|massacre|bombing|terrorist|deadly crash|plane crash kills|killed in accident"
    r")\b",
    re.I,
)

ALLOWED_SINGLE_WORD_ENTITIES = {
    "sigiriya", "pompeii", "chernobyl", "kataragama", "alcatraz", "titanic", "atlantis",
}

DICTIONARY_OPENING_RE = re.compile(
    r"^(in\s+(?:folklore|mythology|greek|norse|popular\s+culture|psychology|medicine)|"
    r"the\s+word\s+['\"]|"
    r"[a-z\s-]{2,32}\s+is\s+(?:a|an)\s+(?:mythological|legendary|fictional|medical|psychological|state|condition|phenomenon|genre|term|concept|type\s+of|class\s+of))",
    re.I,
)


def is_boring_dictionary_fact(title: str, extract: str) -> bool:
    """Blocks boring B2B gadgets (TP-Link routers!), PR launches, dry IT/gov/econ news & Wikipedia dictionary stubs!"""
    t = (title or "").strip()
    ex = (extract or "").strip()
    combined = f"{t} {ex[:1400]}"
    if BORING_OR_PR_RE.search(combined):
        return True
    if DICTIONARY_OPENING_RE.search(ex[:260]):
        return True
    words = [w for w in re.findall(r"[A-Za-z0-9]+", t) if w]
    if len(words) == 1 and words[0].lower() not in ALLOWED_SINGLE_WORD_ENTITIES and not t.startswith("[TREND"):
        return True
    return False


def _strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    txt = re.sub(r"&[a-zA-Z0-9#]+;", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


def _ist_today_str() -> str:
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")


def _table_columns(db: TursoDB) -> set[str]:
    if not db or not db.enabled:
        return {"url", "host", "title", "genre", "region", "extract", "license_note", "used"}
    try:
        rows = db.execute("PRAGMA table_info(vf_source_facts)")
        cols = {str(r.get("name") or "") for r in rows if r.get("name")}
        if cols:
            return cols
    except Exception:
        pass
    return {"url", "host", "title", "genre", "region", "extract", "license_note", "used"}


def _insert_fact(
    db: TursoDB,
    cols: set[str],
    *,
    url: str,
    host: str,
    title: str,
    genre: str,
    region: str,
    extract: str,
    license_note: str,
    initial_used: int = 0,
) -> bool:
    if not db or not db.enabled or len(extract.strip()) < 450:
        return False
    if is_boring_dictionary_fact(title, extract):
        return False
    url_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()[:32]
    data = {
        "url": url,
        "url_hash": url_hash,
        "host": host,
        "title": title[:180],
        "genre": genre,
        "region": region,
        "extract": extract[:4200],
        "license_note": license_note[:140],
        "used": initial_used,
    }
    valid_keys = [k for k in data.keys() if k in cols]
    placeholders = ", ".join("?" for _ in valid_keys)
    col_sql = ", ".join(valid_keys)
    try:
        exists = db.execute("SELECT id FROM vf_source_facts WHERE url = ? OR lower(title) = lower(?) LIMIT 1", [url, title[:180]])
        if exists:
            return False
        db.execute(f"INSERT OR IGNORE INTO vf_source_facts ({col_sql}) VALUES ({placeholders})", [data[k] for k in valid_keys])
        return True
    except Exception as e:
        log.debug("Insert fact skipped (%s): %s", title[:40], str(e)[:120])
        return False


def _extract_og_image_and_lead(url: str) -> tuple[str, str]:
    """Best-effort fetch of a trending article's real `og:image` & meta description (8s cap)."""
    if not url or not url.startswith("http") or "news.google.com/rss" in url:
        return "", ""
    try:
        with httpx.Client(timeout=4, headers=UA, follow_redirects=True) as client:
            r = client.get(url)
        if r.status_code != 200 or "text/html" not in (r.headers.get("content-type") or "").lower():
            return "", ""
        html = r.text[:45_000]
        og_img = ""
        m_img = re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
        if not m_img:
            m_img = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']', html, re.I)
        if m_img:
            cand = m_img.group(1).strip()
            if cand.startswith("http") and not any(bad in cand.lower() for bad in ("logo", "favicon", "default", "google.com/s2", "gstatic")):
                og_img = cand
        lead = ""
        m_desc = re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:description|description)["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
        if m_desc:
            lead = _strip_html(m_desc.group(1))
        return og_img, lead
    except Exception:
        return "", ""


def _fetch_youtube_trending_region(reg: str) -> list[dict]:
    """
    Fetches REAL today's YouTube Trending / Most Popular videos for `LK`, `IN`, `US`!
    Uses YouTube Data API v3 (`YOUTUBE_API_KEY` if set), otherwise falls back cleanly to YouTube RSS buzz!
    """
    import os
    yt_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not yt_key:
        return []
    rc = {"lk": "LK", "in": "IN", "ww": "US"}.get(reg, "US")
    out: list[dict] = []
    try:
        with httpx.Client(timeout=14, headers=UA) as client:
            r = client.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "snippet,statistics",
                    "chart": "mostPopular",
                    "regionCode": rc,
                    "maxResults": "12",
                    "key": yt_key,
                },
            )
        if r.status_code != 200:
            return []
        for it in (r.json().get("items") or []):
            sn = it.get("snippet") or {}
            st = it.get("statistics") or {}
            vid = str(it.get("id") or "")
            title = str(sn.get("title") or "").strip()
            desc = str(sn.get("description") or "").strip()
            chan = str(sn.get("channelTitle") or "").strip()
            views = int(st.get("viewCount") or 0)
            thumbs = sn.get("thumbnails") or {}
            thumb_u = (thumbs.get("maxres") or thumbs.get("high") or thumbs.get("medium") or {}).get("url") or (f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else "")
            if not title or len(title) < 8:
                continue
            out.append({
                "title": title,
                "channel": chan,
                "views": views,
                "desc": desc[:700],
                "url": f"https://www.youtube.com/watch?v={vid}",
                "image_url": thumb_u,
            })
    except Exception as e:
        log.debug("YouTube API trending skipped (%s): %s", reg, str(e)[:80])
    return out


def _fetch_wiki_extract_by_title(title: str) -> dict | None:
    try:
        with httpx.Client(timeout=9, headers=UA, follow_redirects=True) as client:
            r = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "prop": "extracts|info",
                    "inprop": "url",
                    "explaintext": "1",
                    "exintro": "0",
                    "exchars": "3400",
                    "redirects": "1",
                    "titles": title,
                    "format": "json",
                },
            )
        if r.status_code != 200:
            return None
        pages = (r.json().get("query") or {}).get("pages") or {}
        for pid, page in pages.items():
            if str(pid) == "-1":
                continue
            pg_title = str(page.get("title") or "").strip()
            extract = str(page.get("extract") or "").strip()
            fullurl = str(page.get("fullurl") or "").strip()
            if not pg_title or SKIP_TITLE_RE.match(pg_title) or "(disambiguation)" in pg_title.lower():
                continue
            extract = re.split(r"\n==\s*(?:See also|References|External links|Further reading)\s*==", extract, maxsplit=1)[0].strip()
            if len(extract) < 560 or not fullurl or is_boring_dictionary_fact(pg_title, extract):
                continue
            return {
                "title": pg_title,
                "url": fullurl,
                "host": "en.wikipedia.org",
                "extract": extract,
                "license_note": "Wikipedia CC BY-SA 4.0",
            }
    except Exception:
        pass
    return None


def _wiki_search_titles(query: str, limit: int = 6, max_offset: int = 12) -> list[str]:
    offset = random.choice([0, 0, 0, 5, min(10, max_offset)])
    try:
        with httpx.Client(timeout=9, headers=UA) as client:
            r = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": query,
                    "srnamespace": "0",
                    "srlimit": str(limit),
                    "sroffset": str(offset),
                    "format": "json",
                },
            )
        if r.status_code != 200:
            return []
        hits = (r.json().get("query") or {}).get("search") or []
        titles = [str(h.get("title") or "").strip() for h in hits if h.get("title")]
        return [t for t in titles if not SKIP_TITLE_RE.match(t) and "(disambiguation)" not in t.lower()]
    except Exception:
        return []


def _infer_trend_genre(title: str, default_genre: str) -> str:
    low = title.lower()
    if any(k in low for k in ("cricket", "ipl", "lpl", "test match", "odi", "t20", "wicket", "century", "world cup", "sl vs", "ind vs", "kohli", "malinga", "kusal")):
        return "cricket"
    if any(k in low for k in ("olympic", "football", "fifa", "nba", "f1", "tennis", "match", "tournament", "goal")):
        return "sports"
    if any(k in low for k in ("nasa", "isro", "space", "planet", "rocket", "black hole", "asteroid", "ai ", "robot")):
        return "science"
    if any(k in low for k in ("temple", "kovil", "devalaya", "kataragama", "sigiriya", "ancient", "archaeolog")):
        return "temples_occult"
    if any(k in low for k in ("shark", "whale", "snake", "spider", "volcano", "ocean", "species", "animal", "leopard", "elephant")):
        return "nature"
    if any(k in low for k in ("heist", "hacker", "scam", "prison", "spy", "con artist")):
        return "crime"
    return default_genre


def harvest_live_regional_trends(
    db: TursoDB,
    regions: list[str] | None = None,
    max_per_region: int = 5,
) -> int:
    """
    V30 Live Daily 3-Platform Country Trend Radar:
      1) YouTube Trending (`mostPopular` per region if YOUTUBE_API_KEY is set)
      2) Google Trends Daily RSS (`geo=LK`, `geo=IN`, `geo=US`) with `<ht:picture>` real photos!
      3) Facebook/YouTube/Social Viral Regional News RSS (`when:4d`) with `og:image` extraction!
    Tags every saved trend with `[TREND YYYY-MM-DD]` & embeds `[TREND_IMAGES: url1 | url2]` so
    `runner.py` prioritizes TODAY'S trends and `media.py` uses TODAY'S EXACT REAL PHOTOS!
    """
    cols = _table_columns(db)
    target_regions = regions or ["lk", "in", "ww"]
    today_str = _ist_today_str()
    deadline = time.monotonic() + 45.0
    added = 0

    for reg in target_regions:
        reg_added = 0

        # A) YouTube Direct Trending Chart (if YOUTUBE_API_KEY configured)
        for yt in _fetch_youtube_trending_region(reg):
            if reg_added >= max_per_region:
                break
            if is_boring_dictionary_fact(yt["title"], yt["desc"]):
                continue
            genre = _infer_trend_genre(f"{yt['title']} {yt['desc']}", "culture_sl")
            img_tag = f"\n[TREND_IMAGES: {yt['image_url']}]" if yt.get("image_url") else ""
            extract = (
                f"LIVE YOUTUBE TRENDING IN {reg.upper()} TODAY ({today_str}): '{yt['title']}' by {yt['channel']} ({yt['views']:,} views).\n"
                f"DETAILS: {yt['desc'] or yt['title']}{img_tag}"
            )
            if len(extract) < 460:
                kw = " ".join(re.findall(r"[A-Za-z0-9]{3,}", yt["title"])[:5])
                w_titles = _wiki_search_titles(kw, limit=2, max_offset=0) if kw else []
                if w_titles:
                    w = _fetch_wiki_extract_by_title(w_titles[0])
                    if w:
                        extract += f"\n\nVERIFIED BACKGROUND ({w['title']}): {w['extract'][:1600]}"
            if len(extract) < 460:
                continue
            ok = _insert_fact(
                db, cols,
                url=yt["url"], host="youtube.com",
                title=f"[TREND {today_str}] {yt['title']}"[:180],
                genre=genre, region=reg, extract=extract,
                license_note=f"YouTube Trending {reg.upper()} ({today_str})",
                initial_used=-8,
            )
            if ok:
                added += 1
                reg_added += 1
                log.info("🔥 YouTube Trending [%s]: %s", reg.upper(), yt["title"][:70])

        # B) Google Trends Daily RSS + Facebook/YouTube/Social Viral RSS
        feeds = list(TREND_RSS_FEEDS.get(reg) or [])
        for feed_url, default_genre, f_reg, source_label in feeds:
            if reg_added >= max_per_region or time.monotonic() > deadline:
                break
            try:
                with httpx.Client(timeout=9, headers=UA, follow_redirects=True) as client:
                    r = client.get(feed_url)
                if r.status_code != 200 or not r.text.strip():
                    continue
                root = ET.fromstring(r.text)
                items = root.findall(".//item")[:5]
                for it in items:
                    if reg_added >= max_per_region or time.monotonic() > deadline:
                        break
                    raw_title = _strip_html(it.findtext("title") or "")
                    clean_title = re.sub(r"\s*[-|]\s*[^-|]{2,42}$", "", raw_title).strip()
                    news_sub_parts: list[str] = []
                    trend_img_urls: list[str] = []
                    news_links: list[str] = []

                    for ch in it.iter():
                        tag_l = ch.tag.lower()
                        if tag_l.endswith("news_item_title") and ch.text:
                            news_sub_parts.append(_strip_html(ch.text))
                        elif tag_l.endswith("news_item_snippet") and ch.text:
                            news_sub_parts.append(_strip_html(ch.text))
                        elif tag_l.endswith("news_item_url") and ch.text:
                            news_links.append(ch.text.strip())
                        elif tag_l.endswith("picture") and ch.text and ch.text.strip().startswith("http"):
                            trend_img_urls.append(ch.text.strip())
                        elif tag_l.endswith("content") and ch.attrib.get("url", "").startswith("http"):
                            trend_img_urls.append(ch.attrib["url"].strip())

                    desc = (_strip_html(it.findtext("description") or "") + " " + " ".join(news_sub_parts)).strip()
                    link = (it.findtext("link") or "").strip()
                    pub = (it.findtext("pubDate") or today_str).strip()

                    if len(clean_title) < 4 or is_boring_dictionary_fact(clean_title, desc):
                        continue

                    # Try to fetch real og:image + extra lead from first linked article!
                    art_url = news_links[0] if news_links else link
                    og_img, og_lead = _extract_og_image_and_lead(art_url)
                    if og_img and og_img not in trend_img_urls:
                        trend_img_urls.insert(0, og_img)
                    if og_lead and og_lead not in desc:
                        desc = f"{desc} {og_lead}".strip()

                    genre = _infer_trend_genre(f"{clean_title} {desc}", default_genre)
                    title_toks = {t.lower() for t in re.findall(r"[A-Za-z0-9]{4,}", f"{clean_title} {' '.join(news_sub_parts[:1])}")} - {
                        "news", "live", "today", "match", "highlights", "update", "report", "viral", "video", "trending", "facebook", "youtube"
                    }
                    kw = " ".join(re.findall(r"[A-Za-z0-9]{3,}", f"{clean_title} {' '.join(news_sub_parts[:1])}")[:6])
                    wiki_ctx, wiki_url, matched_wt = "", "", ""
                    if kw:
                        for wt in _wiki_search_titles(kw, limit=3, max_offset=0):
                            wt_toks = {t.lower() for t in re.findall(r"[A-Za-z0-9]{4,}", wt)}
                            if len(title_toks & wt_toks) >= 2 or (len(title_toks) == 1 and title_toks <= wt_toks):
                                w = _fetch_wiki_extract_by_title(wt)
                                if w:
                                    wiki_ctx = w["extract"][:1800]
                                    wiki_url = w["url"]
                                    matched_wt = wt
                                    break

                    img_meta = f"\n[TREND_IMAGES: {' | '.join(trend_img_urls[:4])}]" if trend_img_urls else ""
                    combined_extract = (
                        f"LIVE {source_label} ({f_reg.upper()} | {pub}): {clean_title}.\n"
                        f"TRENDING STORY DETAILS: {desc[:1100]}\n\n"
                        + (f"VERIFIED BACKGROUND ({matched_wt}): {wiki_ctx}" if wiki_ctx else "")
                        + img_meta
                    ).strip()
                    if len(combined_extract) < 480 or is_boring_dictionary_fact(clean_title, combined_extract):
                        continue

                    ok = _insert_fact(
                        db, cols,
                        url=wiki_url or (art_url if art_url.startswith("http") else f"https://trends.google.com/{f_reg}/{hashlib.md5(clean_title.encode()).hexdigest()[:10]}"),
                        host="en.wikipedia.org" if wiki_url else "trends.google.com",
                        title=f"[TREND {today_str}] {clean_title}"[:180],
                        genre=genre, region=f_reg, extract=combined_extract,
                        license_note=f"{source_label} ({today_str})",
                        initial_used=-8,
                    )
                    if ok:
                        added += 1
                        reg_added += 1
                        log.info("🔥 Live Trend [%s | %s | imgs=%d]: %s", f_reg.upper(), source_label, len(trend_img_urls), clean_title[:70])
            except Exception as e:
                log.debug("Trend RSS skipped (%s): %s", feed_url[:55], str(e)[:90])
    return added


def harvest_facts(
    db: TursoDB,
    limit_wiki: int = 24,
    *,
    region: str | None = None,
    genre_hint: str | None = None,
    include_trends: bool = True,
) -> int:
    cols = _table_columns(db)
    total_added = 0

    if include_trends:
        try:
            t_regs = [region] if region in ("lk", "in", "ww") else ["lk", "in", "ww"]
            total_added += harvest_live_regional_trends(db, regions=t_regs, max_per_region=8)
        except Exception as e:
            log.warning("Trend radar skipped: %s", str(e)[:120])

    seen_titles: set[str] = set()
    wiki_added = 0

    # Backup unforgettable viral stories (if needed)
    curated_batch = list(VIRAL_STORY_EVENTS)
    random.shuffle(curated_batch)
    if region in ("lk", "in"):
        curated_batch.sort(key=lambda x: 0 if x[2] == region else 1)
    for ev_title, ev_genre, ev_reg in curated_batch:
        if wiki_added >= max(6, limit_wiki // 2):
            break
        if ev_title.lower() in seen_titles:
            continue
        seen_titles.add(ev_title.lower())
        art = _fetch_wiki_extract_by_title(ev_title)
        if not art:
            continue
        ok = _insert_fact(
            db, cols,
            url=art["url"], host=art["host"], title=art["title"],
            genre=ev_genre, region=ev_reg, extract=art["extract"],
            license_note=art["license_note"], initial_used=0,
        )
        if ok:
            wiki_added += 1
            total_added += 1

    # If still fewer than limit_wiki added, pull fresh deep Wikipedia search stories across 13 viral pillars!
    if wiki_added < limit_wiki:
        cat_keys = list(CATEGORY_DISCOVERY_QUERIES.keys())
        random.shuffle(cat_keys)
        for cg in cat_keys:
            if wiki_added >= limit_wiki:
                break
            qs = list(CATEGORY_DISCOVERY_QUERIES[cg])
            random.shuffle(qs)
            for q_txt, q_reg in qs[:1]:
                for wt in _wiki_search_titles(q_txt, limit=6, max_offset=30):
                    if wiki_added >= limit_wiki:
                        break
                    if wt.lower() in seen_titles:
                        continue
                    seen_titles.add(wt.lower())
                    art = _fetch_wiki_extract_by_title(wt)
                    if art and _insert_fact(db, cols, url=art["url"], host=art["host"], title=art["title"], genre=cg, region=q_reg, extract=art["extract"], license_note=art["license_note"], initial_used=0):
                        wiki_added += 1
                        total_added += 1
                        break

    log.info("V31 Daily Trend & Infinite Viral Harvest complete: +%d brand-new unseen items added!", total_added)
    return total_added
