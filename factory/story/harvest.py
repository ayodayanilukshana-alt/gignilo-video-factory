"""
V10 Premium Documentary Story Vault & Deep Fact Harvester.
Curated ONLY for high-fascination, intelligent, detail-rich true stories people LOVE watching:
  - Jaw-dropping real cyber/bank heists & engineering disasters
  - Mind-blowing world history twists & business pivots
  - Deep space, ocean & archaeological mysteries
  - Sharp human psychology & global money systems
  - Documented Sri Lanka CERT / India I4C / FTC cyber scam breakdowns
Fetches FULL multi-paragraph Wikipedia extracts (~2,800 chars with exact names, dates, numbers & twists)
so scripts are rich, crystal-clear, and detail-by-detail!
"""
import logging
import re
import xml.etree.ElementTree as ET
import httpx
from factory.turso import TursoDB

log = logging.getLogger("vf.story.harvest")

# 36 High-Fascination, Documentary-Grade Real Stories (ZERO boring/childish stubs!)
WIKI_SEEDS: list[tuple[str, str]] = [
    # History Twist (Mind-blowing real events & hidden turns)
    ("History twist", "Bangladesh_Bank_robbery"),          # $81M SWIFT heist stopped by a single typo "Fandation"!
    ("History twist", "Mars_Climate_Orbiter"),             # $125M NASA probe lost because of metric vs imperial mix-up!
    ("History twist", "Carolyn_Davidson_(graphic_designer)"),  # $35 design student who created the Nike Swoosh!
    ("History twist", "Toy_Story_2"),                      # Accidental rm -rf deleted the whole movie — saved by remote backup!
    ("History twist", "Project_Azorian"),                  # CIA built a fake mining ship to lift a Soviet sub 5km deep!
    ("History twist", "Transatlantic_telegraph_cable"),    # 1858 ocean cable that cut messages from 10 days to minutes!
    ("History twist", "Tulip_mania"),                      # 1637 Dutch bubble where 1 flower bulb cost a luxury house!
    ("History twist", "Year_2000_problem"),                # Y2K billion-dollar global race against midnight!
    # Science & Space / Ocean Wonders
    ("Science", "2006_Hengchun_earthquakes"),              # Night 8 subsea cables snapped & froze Asia's internet!
    ("Science", "Point_Nemo"),                             # Most remote spot on Earth — the Spacecraft Cemetery!
    ("Science", "Voyager_1"),                              # 1977 probe 24 billion km away still talking on 20 watts!
    ("Science", "Kessler_syndrome"),                       # Chain reaction of space debris that could trap Earth!
    ("Science", "Mariana_Trench"),                         # 11km deep ocean pressure that crushes steel submarines!
    ("Science", "Submarine_communications_cable"),         # How 98% of global internet rides hair-thin ocean glass!
    # Tech Shift (Wild real tech breakthroughs)
    ("Tech shift", "Nvidia"),                              # 30 days from bankruptcy to powering the AI revolution!
    ("Tech shift", "Linux"),                               # Finnish student's hobby OS that now runs 96% of servers!
    ("Tech shift", "World_Wide_Web"),                      # Tim Berners-Lee gave the Web away for $0!
    ("Tech shift", "ARPANET"),                             # First internet message crashed after 2 letters: "LO"!
    ("Tech shift", "Git"),                                 # Built in 10 days out of frustration — now powers all software!
    ("Tech shift", "Enigma_machine"),                      # How Alan Turing cracked the unbreakable code & birthed computers!
    # Work & Money History (Real financial power & global systems)
    ("Work and money history", "SWIFT"),                   # The hidden messaging network moving trillions daily!
    ("Work and money history", "Bretton_Woods_system"),    # How the US Dollar became the world's reserve currency!
    ("Work and money history", "Nixon_shock"),             # 1971 night the gold standard ended forever!
    ("Work and money history", "Suez_Canal_obstruction"),  # 2021 Ever Given ship blocking $9.6B/day in global trade!
    ("Work and money history", "Dutch_East_India_Company"),# First stock market & richest company in human history!
    # Psychology Quirk (Sharp real mental biases)
    ("Psychology quirk", "Dunning%E2%80%93Kruger_effect"), # Why beginners overestimate skills while experts doubt!
    ("Psychology quirk", "Sunk_cost"),                     # Why humans keep pouring money into losing traps!
    ("Psychology quirk", "Anchoring_effect"),              # How the first number you see secretly controls your brain!
    ("Psychology quirk", "Pareto_principle"),              # Why 20% of actions drive 80% of real income & results!
    ("Psychology quirk", "Parkinson%27s_law"),             # Why work expands to fill all available time!
    # Unsolved / Documented Mysteries
    ("Unsolved mystery", "Antikythera_mechanism"),         # 2,000-year-old ancient Greek bronze analog computer!
    ("Unsolved mystery", "Voynich_manuscript"),            # 600-year-old illustrated book no cryptographer can read!
    ("Unsolved mystery", "Wow!_signal"),                   # 1977 72-second deep-space radio signal never heard again!
    ("Unsolved mystery", "D._B._Cooper"),                  # 1971 skyjacker who parachuted with $200k and vanished!
    ("Unsolved mystery", "Bloop"),                         # 1997 ultra-low deep ocean sound heard 5,000 km away!
]

DOCUMENTED_SCAMS: list[dict] = [
    {
        "genre": "Documented scam",
        "region": "lk",
        "title": "Prepaid Social-Media Task & Telegram VIP Deposit Fraud (Sri Lanka CERT Advisory)",
        "url": "https://www.cert.gov.lk/advisories/task-scam-pattern",
        "host": "cert.gov.lk",
        "extract": (
            "Sri Lanka CERT and Police Cyber Crimes Division have issued urgent warnings about fake part-time online "
            "job offers spreading on WhatsApp and Telegram. Here is the exact 4-step trap: Step 1 — Scammers send an "
            "unsolicited WhatsApp message offering LKR 3,000 to 10,000 a day for simple tasks like liking YouTube videos "
            "or rating hotels. Step 2 — They genuinely transfer a small first payout (LKR 500–1,500) to the victim's bank "
            "account to manufacture trust. Step 3 — Victims are moved into a VIP Telegram group filled with fake accounts "
            "posting edited profit screenshots, then asked to deposit LKR 10,000 to 500,000 for 'prepaid merchant tasks'. "
            "Step 4 — Whenever the victim tries to withdraw, scammers invent 'frozen account' or 'tax clearance' fees "
            "until the victim's savings are wiped out. Genuine employers never require applicants to deposit personal money."
        ),
        "license_note": "Public consumer cyber-safety advisory summary",
    },
    {
        "genre": "Documented scam",
        "region": "in",
        "title": "Fake WFH Prepaid Task & UPI Deposit Scam (India I4C / CERT-In Warning)",
        "url": "https://cybercrime.gov.in/advisories/wfh-task-scam",
        "host": "cybercrime.gov.in",
        "extract": (
            "Indian Cyber Crime Coordination Centre (I4C) and CERT-In advisories detail how organized work-from-home task "
            "scams target students and job seekers across WhatsApp and Telegram. Fraudsters promise INR 3,000 to 8,000 daily "
            "for rating apps or subscribing to channels. First, they pay INR 150–500 via UPI to hook trust. Next, they "
            "push 'prepaid combo tasks' requiring upfront UPI deposits of INR 5,000 to 2,00,000 while displaying fake profits "
            "on a rigged website dashboard. Withdrawals are permanently locked behind endless 'verification fees'. Real "
            "remote companies never charge fees to apply, train, or unlock salary."
        ),
        "license_note": "Public cyber-safety advisory summary",
    },
    {
        "genre": "Documented scam",
        "region": "ww",
        "title": "FTC Consumer Alert: Gamified Task Scams & Fake Remote Recruiters",
        "url": "https://consumer.ftc.gov/articles/task-scams",
        "host": "consumer.ftc.gov",
        "extract": (
            "The U.S. Federal Trade Commission (FTC) reported losses surging into hundreds of millions from gamified "
            "'task scams' worldwide. Scammers text job seekers claiming to represent major staffing agencies offering "
            "remote app-optimization clicks. Victims see rising fake commissions on a sleek web dashboard, then hit a "
            "'lucky negative combo' that demands crypto or wire deposits to unlock their earnings. The FTC stresses one "
            "iron rule: any job that asks you to pay money to earn money or verify your account is a 100% scam."
        ),
        "license_note": "Public domain (U.S. FTC consumer alert)",
    },
]


def _fetch_deep_wiki_extract(client: httpx.Client, slug: str) -> tuple[str, str, str] | None:
    """Fetches a rich ~2,800-char documentary extract (intro + key history/mechanics) from Wikipedia MediaWiki API!"""
    clean_title = slug.replace("%27", "'").replace("%E2%80%93", "–").replace("_", " ")
    r = client.get(
        "https://en.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "prop": "extracts|info",
            "inprop": "url",
            "explaintext": "1",
            "exchars": "3000",
            "redirects": "1",
            "titles": clean_title,
            "format": "json",
        },
    )
    if r.status_code != 200:
        return None
    pages = (r.json().get("query") or {}).get("pages") or {}
    for pg in pages.values():
        if int(pg.get("pageid") or 0) <= 0:
            continue
        title = str(pg.get("title") or clean_title)
        extract = re.sub(r"==+[^=]+==+", " ", str(pg.get("extract") or ""))
        extract = re.sub(r"\s+", " ", extract).strip()[:2800]
        url = str(pg.get("fullurl") or f"https://en.wikipedia.org/wiki/{slug}")
        if len(extract) >= 450:
            return title, extract, url
    return None


def harvest_facts(db: TursoDB, limit_wiki: int = 35) -> int:
    inserted = 0
    hdrs = {"User-Agent": "GigniloVideoFactory/3.0 (https://gignilo.org; documentary research)"}

    for sc in DOCUMENTED_SCAMS:
        try:
            db.execute(
                """
                INSERT INTO vf_source_facts (genre, region, title, url, host, extract, license_note, used)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0)
                ON CONFLICT(url) DO UPDATE SET extract = excluded.extract
                """,
                [sc["genre"], sc["region"], sc["title"], sc["url"], sc["host"], sc["extract"], sc["license_note"]],
            )
            inserted += 1
        except Exception as e:
            log.debug("Scam seed skip: %s", e)

    with httpx.Client(timeout=22, headers=hdrs, follow_redirects=True) as client:
        for genre, slug in WIKI_SEEDS[:limit_wiki]:
            try:
                got = _fetch_deep_wiki_extract(client, slug)
                if not got:
                    continue
                title, extract, page_url = got
                db.execute(
                    """
                    INSERT INTO vf_source_facts (genre, region, title, url, host, extract, license_note, used)
                    VALUES (?, 'ww', ?, ?, 'en.wikipedia.org', ?, 'CC BY-SA 4.0 (Wikipedia)', 0)
                    ON CONFLICT(url) DO UPDATE SET extract = excluded.extract
                    """,
                    [genre, title, page_url, extract],
                )
                inserted += 1
            except Exception as e:
                log.debug("Wiki harvest skip (%s): %s", slug, e)

        try:
            r = client.get("https://consumer.ftc.gov/blog/rss.xml")
            if r.status_code == 200:
                root = ET.fromstring(r.text)
                for item in root.findall(".//item")[:8]:
                    title = (item.findtext("title") or "").strip()
                    link = (item.findtext("link") or "").strip()
                    desc = re.sub(r"<[^>]+>", " ", item.findtext("description") or "")
                    desc = re.sub(r"\s+", " ", desc).strip()[:1600]
                    if title and link and len(desc) > 150 and any(w in (title + desc).lower() for w in ("job", "scam", "fake", "pay", "fraud", "crypto", "text")):
                        db.execute(
                            "INSERT OR IGNORE INTO vf_source_facts (genre, region, title, url, host, extract, license_note) VALUES ('Documented scam', 'ww', ?, ?, 'consumer.ftc.gov', ?, 'Public domain (FTC)')",
                            [title, link, desc],
                        )
                        inserted += 1
        except Exception as e:
            log.debug("FTC RSS skip: %s", e)

    log.info("V10 Documentary Vault harvested/updated %d deep facts!", inserted)
    return inserted
