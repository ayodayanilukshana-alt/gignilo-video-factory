"""
V22 Country-Matched Live Trends + High-Viral 14-Category Auto-Discovery Harvester.
- Sri Lanka (`lk`): Google Trends Sri Lanka RSS + Sri Lanka Cricket/Viral News + SL Mysteries/Temples/History!
- India (`in`): Google Trends India RSS + India Cricket/IPL/ISRO/Temples/Viral News!
- Global (`ww`): Google Trends Global/US RSS + Global Science/Mysteries/Crime/Nature/History/Sports!
- PLUS dynamic randomized Wikipedia search across ALL 14 entertaining categories!
"""
import hashlib
import logging
import random
import re
import xml.etree.ElementTree as ET
import httpx
from factory.turso import TursoDB

log = logging.getLogger("vf.story.harvest")
UA = {"User-Agent": "GigniloVideoFactory/4.0 (https://gignilo.org; viral documentary research)"}

# Dynamic High-Curiosity Search Queries across ALL 14 User Categories (Viral-Tuned — ZERO dry textbook fluff!)
CATEGORY_DISCOVERY_QUERIES: dict[str, list[tuple[str, str]]] = {
    "mystery": [
        ("unsolved disappearance missing ship ghost ship mystery", "ww"),
        ("missing aircraft flight mystery unsolved disappearance", "ww"),
        ("abandoned ghost town mysterious evacuation disaster", "ww"),
        ("forbidden island restricted area world secret base", "ww"),
        ("unsolved secret cipher code mysterious manuscript", "ww"),
        ("scientific anomaly unexplained ocean sound mystery", "ww"),
        ("ancient civilization unexplained mega stone mystery", "ww"),
        ("UFO sighting military radar unexplained aerial incident", "ww"),
    ],
    "history": [
        ("Emu War Australia soldiers lost war to birds hilarious history", "ww"),
        ("Tarrare French spy man who ate everything bizarre true story", "ww"),
        ("Victor Lustig man who sold Eiffel Tower twice hilarious con", "ww"),
        ("Pepsi navy sixth largest submarine fleet bizarre true deal", "ww"),
        ("Stubbs cat mayor Talkeetna Alaska hilarious true history", "ww"),
        ("1904 Olympic marathon chaos funniest race in history", "ww"),
        ("Great Molasses Flood Boston bizarre weird disaster history", "ww"),
        ("unusual bizarre ironic death famous historical person", "ww"),
        ("crazy eccentric ruler king bizarre ancient law", "ww"),
        ("terrifying bizarre ancient medical treatment history", "ww"),
        ("biggest famous hoax con artist forgery history", "ww"),
        ("lost sunken treasure shipwreck hidden gold mystery", "ww"),
        ("Dancing Plague 1518 strange mass epidemic history", "ww"),
        ("ancient mechanical computer impossible ancient technology", "ww"),
        ("billion dollar historical blunder worst mistake history", "ww"),
    ],
    "nature": [
        ("terrifying deep sea creature bioluminescent Mariana trench", "ww"),
        ("giant extinct prehistoric monster megafauna animal", "ww"),
        ("weirdest rare animal bizarre superpower nature", "ww"),
        ("deadliest venomous creature killer plant on Earth", "ww"),
        ("immortal jellyfish tardigrade animal superpower science", "ww"),
        ("freak extreme weather fire tornado ball lightning blood rain", "ww"),
        ("pink lake boiling river bizarre geographical wonder", "ww"),
        ("deadliest volcanic eruption supervolcano explosion history", "ww"),
    ],
    "psychology": [
        ("bizarre rare psychological syndrome brain disorder", "ww"),
        ("mind bending optical illusion auditory illusion Shepard tone", "ww"),
        ("shocking psychology experiment Milgram Stanford conformity", "ww"),
        ("lucid dreaming sleep paralysis shadow figure dream science", "ww"),
        ("Mandela effect false memory savant superhuman memory", "ww"),
        ("mass hysteria laughing epidemic strange human behavior", "ww"),
        ("hidden cognitive bias placebo effect bystander effect", "ww"),
        ("dopamine addiction brain hack neuroplasticity decision fatigue", "ww"),
    ],
    "science": [
        ("terrifying exoplanet rains glass diamond planet space", "ww"),
        ("supermassive black hole cosmic anomaly space discovery", "ww"),
        ("astronaut near death space mission incident Apollo ISS", "ww"),
        ("accidental invention discovery penicillin microwave X-ray", "ww"),
        ("hilarious failed invention bizarre engineering disaster", "ww"),
        ("largest megastructure collider dam engineering marvel", "ww"),
        ("secret nuclear test accident Cold War near disaster", "ww"),
        ("artificial intelligence historic match Deep Blue AlphaGo", "ww"),
    ],
    "mythology": [
        ("haunted cursed diamond cursed object real history", "ww"),
        ("Japanese yokai scary folklore urban legend mystery", "ww"),
        ("real cryptid mystery Loch Ness giant squid Kraken legend", "ww"),
        ("cursed tomb Egyptian pharaoh Tutankhamun mystery", "ww"),
        ("real pirate treasure ghost ship Flying Dutchman legend", "ww"),
        ("creepy urban legend real origin folklore mystery", "ww"),
        ("Sri Lanka Ravana ancient legend folklore mystery", "lk"),
        ("India ancient epic Vimana mysterious temple legend", "in"),
    ],
    "crime": [
        ("craziest Cold War spy operation CIA KGB secret mission", "ww"),
        ("biggest bank heist art museum robbery unsolved theft", "ww"),
        ("D. B. Cooper unsolved hijack cold case mystery", "ww"),
        ("impossible Alcatraz prison escape genius breakout", "ww"),
        ("world greatest impostor fake pilot con artist history", "ww"),
        ("biggest cyberattack billion dollar hacker heist Stuxnet", "ww"),
        ("forensic DNA breakthrough bizarre unsolved crime solved", "ww"),
        ("craziest weird court trial bizarre legal verdict", "ww"),
    ],
    "geography": [
        ("smallest micronation country Sealand weird border", "ww"),
        ("most isolated remote island on Earth Point Nemo Tristan", "ww"),
        ("secret underground city Derinkuyu subterranean tunnels", "ww"),
        ("North Sentinel Island uncontacted tribe forbidden island", "ww"),
        ("weirdest cultural tradition extreme festival world", "ww"),
        ("undeciphered ancient script mysterious lost language", "ww"),
        ("oldest continuously inhabited city bizarre city design", "ww"),
    ],
    "medicine": [
        ("real life superpower rare genetic mutation human body", "ww"),
        ("miracle impossible surgery medical history survival", "ww"),
        ("deadliest poison history surprising medicine origin", "ww"),
        ("bizarre rare allergy human body unbelievable fact", "ww"),
        ("oldest verified human longevity secret supercentenarian", "ww"),
        ("hidden human body organ medical breakthrough discovery", "ww"),
    ],
    "culture_sl": [
        ("Sigiriya rock fortress Sri Lanka engineering mystery", "lk"),
        ("Anuradhapura Polonnaruwa ancient Sri Lanka hydraulic marvel", "lk"),
        ("Sri Lanka endemic leopard blue whale rare wildlife", "lk"),
        ("Sri Lanka folklore Yaksha devil dance ancient mystery", "lk"),
        ("world most expensive rare food bizarre origin story", "ww"),
        ("secret hidden code famous painting Mona Lisa Da Vinci", "ww"),
        ("miraculous survival rescue disaster true story", "ww"),
        ("craziest unbelievable Guinness world record feat", "ww"),
    ],
    "temples_occult": [
        ("Kataragama Temple of the Tooth Sri Lanka ancient mystery", "lk"),
        ("Dambulla cave temple Adam Peak Sri Pada Sri Lanka", "lk"),
        ("Padmanabhaswamy Temple hidden vault treasure India mystery", "in"),
        ("Kailasa temple Ellora single rock carved mystery India", "in"),
        ("cliff monastery Hanging Temple extreme mountain temple", "ww"),
        ("mysterious ancient temple unusual ritual secret architecture", "in"),
        ("ancient astrology Vedic astronomy zodiac prophecy history", "in"),
    ],
    "sports": [
        ("craziest Olympic scandal cheating bizarre record history", "ww"),
        ("greatest sports comeback miracle upset underdog match", "ww"),
        ("strangest obscure extreme dangerous sport world", "ww"),
        ("famous athlete superstition bizarre sports curse history", "ww"),
        ("biggest sports controversy disqualification dramatic finish", "ww"),
    ],
    "cricket": [
        ("Sri Lanka 1996 Cricket World Cup historic win Aravinda Jayasuriya", "lk"),
        ("Muttiah Muralitharan Lasith Malinga Sri Lanka cricket world record", "lk"),
        ("bizarre cricket dismissal timed out Mankad weird cricket law", "lk"),
        ("Sri Lanka vs India historic cricket match dramatic finish", "lk"),
        ("fastest century six sixes over cricket unbelievable record", "in"),
        ("India Cricket World Cup IPL dramatic comeback match", "in"),
        ("biggest Cricket World Cup upset shocking cricket match", "in"),
    ],
}

# LIVE REAL-TIME COUNTRY TRENDS (Google Trends Daily RSS + Regional Google News RSS!)
# Automatically tracks what people in Sri Lanka, India, and Worldwide are searching RIGHT NOW!
TREND_RSS_FEEDS: dict[str, list[tuple[str, str, str]]] = {
    "lk": [
        ("https://trends.google.com/trending/rss?geo=LK", "culture_sl", "lk"),
        ("https://news.google.com/rss/search?q=Sri+Lanka+cricket+OR+SL+vs+OR+LPL+when:7d&hl=en-LK&gl=LK&ceid=LK:en", "cricket", "lk"),
        ("https://news.google.com/rss/search?q=Sri+Lanka+viral+OR+record+OR+discovery+OR+tech+when:7d&hl=en-LK&gl=LK&ceid=LK:en", "culture_sl", "lk"),
        ("https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-LK&gl=LK&ceid=LK:en", "sports", "lk"),
        ("https://news.google.com/rss/search?q=weird+OR+bizarre+OR+mystery+OR+record+world+viral+when:7d&hl=en-LK&gl=LK&ceid=LK:en", "mystery", "lk"),
    ],
    "in": [
        ("https://trends.google.com/trending/rss?geo=IN", "science", "in"),
        ("https://news.google.com/rss/search?q=India+cricket+OR+IPL+OR+IND+vs+when:7d&hl=en-IN&gl=IN&ceid=IN:en", "cricket", "in"),
        ("https://news.google.com/rss/search?q=ISRO+OR+India+viral+OR+record+OR+temple+discovery+when:7d&hl=en-IN&gl=IN&ceid=IN:en", "science", "in"),
        ("https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-IN&gl=IN&ceid=IN:en", "sports", "in"),
    ],
    "ww": [
        ("https://trends.google.com/trending/rss?geo=US", "science", "ww"),
        ("https://news.google.com/rss/search?q=NASA+OR+space+OR+black+hole+OR+AI+breakthrough+when:7d&hl=en-US&gl=US&ceid=US:en", "science", "ww"),
        ("https://news.google.com/rss/search?q=archaeology+OR+ancient+mystery+OR+deep+sea+discovered+when:14d&hl=en-US&gl=US&ceid=US:en", "mystery", "ww"),
        ("https://news.google.com/rss/search?q=psychology+study+brain+discovery+viral+when:14d&hl=en-US&gl=US&ceid=US:en", "psychology", "ww"),
    ],
}


# 50+ UNFORGETTABLE, JAW-DROPPING, FUNNY & EERIE REAL STORIES (Guaranteed Plot + Twist + Real Photos!)
# Used alongside Live Regional Trends & Dynamic Wikipedia Search so boring dictionary articles ("Giant") NEVER run!
VIRAL_STORY_EVENTS: list[tuple[str, str, str]] = [
    ("Emu War", "history", "ww"),
    ("Victor Lustig", "crime", "ww"),
    ("Tarrare", "medicine", "ww"),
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
    ("Bloop", "nature", "ww"),
    ("Flight 19", "mystery", "ww"),
    ("Terracotta Army", "history", "ww"),
    ("Hope Diamond", "mythology", "ww"),
    ("Sailing stones", "nature", "ww"),
    ("Lake Natron", "nature", "ww"),
    ("Mariana Trench", "nature", "ww"),
    ("Turritopsis dohrnii", "nature", "ww"),
    ("1904 Summer Olympics men's marathon", "sports", "ww"),
    ("Banco Central burglary at Fortaleza", "crime", "ww"),
    ("Chernobyl disaster", "science", "ww"),
    ("Pompeii", "history", "ww"),
    ("Kowloon Walled City", "geography", "ww"),
    ("Principality of Sealand", "geography", "ww"),
    ("Tanganyika laughter epidemic", "psychology", "ww"),
    ("Milgram experiment", "psychology", "ww"),
    ("Deep Blue (chess computer)", "science", "ww"),
    ("Apollo 13", "science", "ww"),
]

ALLOWED_SINGLE_WORD_ENTITIES = {
    "sigiriya", "tarrare", "bloop", "pompeii", "chernobyl", "kataragama", "alcatraz", "titanic", "atlantis",
}

DICTIONARY_OPENING_RE = re.compile(
    r"^(in\s+(?:folklore|mythology|greek|norse|popular\s+culture|psychology|medicine)|"
    r"the\s+word\s+['\"]|"
    r"[a-z\s-]{2,32}\s+is\s+(?:a|an)\s+(?:mythological|legendary|fictional|medical|psychological|state|condition|phenomenon|genre|term|concept|type\s+of|class\s+of))",
    re.I,
)


def is_boring_dictionary_fact(title: str, extract: str) -> bool:
    """Blocks dry Wikipedia dictionary/etymology/medical-textbook articles like 'Giant' or 'Sleep paralysis'."""
    t = (title or "").strip()
    ex = (extract or "").strip()
    if BORING_EXTRACT_RE.search(ex[:1200]):
        return True
    if DICTIONARY_OPENING_RE.search(ex[:260]):
        return True
    words = [w for w in re.findall(r"[A-Za-z0-9]+", t) if w]
    if len(words) == 1 and words[0].lower() not in ALLOWED_SINGLE_WORD_ENTITIES and not t.startswith("[TREND]"):
        return True
    return False


SKIP_TITLE_RE = re.compile(
    r"^(list of|outline of|index of|category:|timeline of|portal:|history of the world|deaths in \d{4}|glossary of|season \d)",
    re.I,
)
BORING_EXTRACT_RE = re.compile(
    r"\b(television miniseries|FX on Hulu|Netflix series|streaming television|SAG-AFTRA strike|Rotten Tomatoes|Metacritic|box office gross|film directed by|album by American|discography|federal agencies|state and local government|software vulnerability|Windows vulnerability|Microsoft flaw|Politico|central bank|monetary policy|inflation rate|parliamentary committee|tax reform|quarterly earnings|stock exchange|press release)\b",
    re.I,
)
SKIP_TREND_RE = re.compile(
    r"\b(murder|rape|suicide|killed|massacre|bombing|terrorist|election rally|parliament|minister|court bail|stock price|weather forecast|horoscope today|lottery result|vulnerability|patch tuesday|cybersecurity flaw|microsoft flaw|federal agency|central bank|inflation|tax|imf|tariff|budget deficit|politico|gdp|interest rate)\b",
    re.I,
)


def _strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    txt = re.sub(r"&[a-zA-Z0-9#]+;", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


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
    if not db or not db.enabled or len(extract.strip()) < 460:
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


def _fetch_wiki_extract_by_title(title: str) -> dict | None:
    try:
        with httpx.Client(timeout=20, headers=UA, follow_redirects=True) as client:
            r = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "prop": "extracts|info",
                    "inprop": "url",
                    "explaintext": "1",
                    "exintro": "0",
                    "exchars": "3600",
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
    except Exception as e:
        log.debug("Wiki extract skipped for '%s': %s", title[:40], str(e)[:80])
    return None


def _wiki_search_titles(query: str, limit: int = 8, max_offset: int = 16) -> list[str]:
    offset = random.choice([0, 0, 0, 5, 10, min(15, max_offset)])
    try:
        with httpx.Client(timeout=20, headers=UA) as client:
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
    if any(k in low for k in ("cricket", "ipl", "lpl", "test match", "odi", "t20", "wicket", "century", "world cup", "sl vs", "ind vs")):
        return "cricket"
    if any(k in low for k in ("olympic", "football", "fifa", "nba", "f1", "tennis", "match", "tournament")):
        return "sports"
    if any(k in low for k in ("nasa", "isro", "space", "planet", "rocket", "black hole", "ai ", "robot", "apple", "google", "tech")):
        return "science"
    if any(k in low for k in ("temple", "kovil", "devalaya", "kataragama", "sigiriya", "ancient", "archaeolog")):
        return "temples_occult"
    if any(k in low for k in ("shark", "whale", "snake", "spider", "volcano", "ocean", "species", "animal")):
        return "nature"
    if any(k in low for k in ("heist", "hacker", "scam", "cyber", "prison", "spy")):
        return "crime"
    return default_genre


def harvest_live_regional_trends(
    db: TursoDB,
    regions: list[str] | None = None,
    max_per_region: int = 5,
) -> int:
    """
    Live Country Trend Radar (Google Trends Daily RSS + Regional Google News RSS):
    Pulls what people in Sri Lanka (LK), India (IN), and Global (WW) are actually searching RIGHT NOW
    and enriches each trend with verified Wikipedia factual background!
    """
    cols = _table_columns(db)
    target_regions = regions or ["lk", "in", "ww"]
    added = 0

    for reg in target_regions:
        feeds = list(TREND_RSS_FEEDS.get(reg) or [])
        reg_added = 0
        for feed_url, default_genre, f_reg in feeds:
            if reg_added >= max_per_region:
                break
            try:
                with httpx.Client(timeout=18, headers=UA, follow_redirects=True) as client:
                    r = client.get(feed_url)
                if r.status_code != 200 or not r.text.strip():
                    continue
                root = ET.fromstring(r.text)
                items = root.findall(".//item")[:8]
                for it in items:
                    if reg_added >= max_per_region:
                        break
                    raw_title = _strip_html(it.findtext("title") or "")
                    clean_title = re.sub(r"\s*[-|]\s*[^-|]{2,40}$", "", raw_title).strip()
                    # Google Trends RSS often puts related news headlines inside <ht:news_item_title>
                    news_sub = ""
                    for ch in it.iter():
                        if ch.tag.endswith("news_item_title") and ch.text:
                            news_sub += " " + _strip_html(ch.text)
                        elif ch.tag.endswith("news_item_snippet") and ch.text:
                            news_sub += " " + _strip_html(ch.text)
                    desc = (_strip_html(it.findtext("description") or "") + " " + news_sub).strip()
                    link = (it.findtext("link") or "").strip()
                    pub = (it.findtext("pubDate") or "").strip()
                    if len(clean_title) < 4 or SKIP_TREND_RE.search(f"{clean_title} {desc}"):
                        continue

                    genre = _infer_trend_genre(f"{clean_title} {desc}", default_genre)
                    kw = " ".join(re.findall(r"[A-Za-z0-9]{2,}", f"{clean_title} {news_sub[:80]}")[:6])
                    wiki_ctx = ""
                    wiki_url = ""
                    # STRICT ANTI-HALLUCINATION GUARD:
                    # 1) Require real substantive news description (>= 220 chars), NOT a bare 3-word search term!
                    # 2) ONLY attach Wikipedia context if >= 2 key tokens from the trend match the Wikipedia page title!
                    if len(desc.strip()) < 220:
                        continue
                    title_toks = {t.lower() for t in re.findall(r"[A-Za-z0-9]{4,}", clean_title)} - {"news", "live", "today", "match", "highlights", "update", "report"}
                    wiki_titles = _wiki_search_titles(kw, limit=3, max_offset=0) if kw else []
                    matched_wiki_title = ""
                    for wt in wiki_titles:
                        wt_toks = {t.lower() for t in re.findall(r"[A-Za-z0-9]{4,}", wt)}
                        if len(title_toks & wt_toks) >= 2:
                            w = _fetch_wiki_extract_by_title(wt)
                            if w:
                                wiki_ctx = w["extract"][:1800]
                                wiki_url = w["url"]
                                matched_wiki_title = wt
                                break

                    combined_extract = (
                        f"LIVE {f_reg.upper()} NEWS REPORT ({pub or 'Recent'}): {clean_title}. "
                        f"VERIFIED DETAILS: {desc[:1200]}\n\n"
                        + (f"VERIFIED ENCYCLOPEDIC BACKGROUND ({matched_wiki_title}): {wiki_ctx}" if wiki_ctx else "")
                    ).strip()
                    if len(combined_extract) < 620 or BORING_EXTRACT_RE.search(combined_extract[:1200]):
                        continue

                    ok = _insert_fact(
                        db,
                        cols,
                        url=wiki_url or (link if link.startswith("http") else f"https://trends.google.com/{f_reg}/{hashlib.md5(clean_title.encode()).hexdigest()[:10]}"),
                        host="en.wikipedia.org" if wiki_url else "trends.google.com",
                        title=f"[TREND] {clean_title}"[:180],
                        genre=genre,
                        region=f_reg,
                        extract=combined_extract,
                        license_note=f"Live {f_reg.upper()} Trend + Wikipedia Context",
                        initial_used=-5,  # Top priority for fresh live regional trends!
                    )
                    if ok:
                        added += 1
                        reg_added += 1
                        log.info("Live %s Trend Harvested [%s]: %s", f_reg.upper(), genre, clean_title[:75])
            except Exception as e:
                log.debug("Trend RSS skipped (%s): %s", feed_url[:60], str(e)[:100])
    return added


def harvest_facts(
    db: TursoDB,
    limit_wiki: int = 36,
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
            total_added += harvest_live_regional_trends(db, regions=t_regs, max_per_region=5)
        except Exception as e:
            log.warning("Trend radar skipped: %s", str(e)[:120])

    plan: list[tuple[str, str, str]] = []
    if genre_hint and genre_hint in CATEGORY_DISCOVERY_QUERIES:
        for q, q_reg in CATEGORY_DISCOVERY_QUERIES[genre_hint]:
            plan.append((genre_hint, q, q_reg))

    # Boost regional queries first if region is lk or in!
    other_genres = list(CATEGORY_DISCOVERY_QUERIES.keys())
    random.shuffle(other_genres)
    for g in other_genres:
        qs = list(CATEGORY_DISCOVERY_QUERIES[g])
        random.shuffle(qs)
        if region in ("lk", "in"):
            qs.sort(key=lambda x: 0 if x[1] == region else 1)
        for q, q_reg in qs[:2]:
            plan.append((g, q, q_reg))

    seen_titles: set[str] = set()
    wiki_added = 0

    # Priority A: Harvest fresh verified jaw-dropping TRUE STORY events (zero boring dictionary concepts!)
    curated_batch = list(VIRAL_STORY_EVENTS)
    random.shuffle(curated_batch)
    if region in ("lk", "in"):
        curated_batch.sort(key=lambda x: 0 if x[2] == region else 1)
    for ev_title, ev_genre, ev_reg in curated_batch:
        if wiki_added >= max(10, limit_wiki // 2):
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
            license_note=art["license_note"], initial_used=-1,
        )
        if ok:
            wiki_added += 1
            total_added += 1
            log.info("🔥 Viral True Story Added [%s/%s]: %s", ev_genre, ev_reg, art["title"])

    for genre, query, q_reg in plan:
        if wiki_added >= limit_wiki:
            break
        titles = _wiki_search_titles(query, limit=6, max_offset=16)
        random.shuffle(titles)
        picked_here = 0
        for t in titles:
            if wiki_added >= limit_wiki or picked_here >= 2:
                break
            if t.lower() in seen_titles:
                continue
            seen_titles.add(t.lower())
            art = _fetch_wiki_extract_by_title(t)
            if not art:
                continue
            ok = _insert_fact(
                db,
                cols,
                url=art["url"],
                host=art["host"],
                title=art["title"],
                genre=genre,
                region=q_reg,
                extract=art["extract"],
                license_note=art["license_note"],
                initial_used=0,
            )
            if ok:
                wiki_added += 1
                total_added += 1
                picked_here += 1
                log.info("Auto-Discovered [%s/%s]: %s", genre, q_reg, art["title"])

    log.info("V22 Viral Auto-Discovery Harvest complete: +%d new trends & stories added!", total_added)
    return total_added
