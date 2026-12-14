"""
V20 Viral Curiosity & Regional Trend Matrix (`factory/story/matrix.py`).
Covers ALL 14 user-defined high-retention pillars across Mysteries, Bizarre History,
Nature, Psychology/Mind, Science/Space, Mythology, True Crime, Geography, Medicine,
Food/Art/Sri Lanka Heritage, Temples/Astrology/Occult, Sports, and Cricket!
"""
import datetime
import hashlib
from factory.turso import TursoDB

ALL_GENRES = [
    "mystery",        # Unsolved mysteries, missing ships/planes, UFOs, ghost towns, forbidden places, ciphers
    "history",        # Weird wars (Emu War), unusual deaths, eccentric rulers, hoaxes, dancing plague, blunders
    "nature",         # Deep sea creatures, extinct megafauna, deadliest species, extreme weather, weird lakes
    "psychology",     # Rare syndromes, optical/auditory illusions, lucid dreaming, cognitive biases, dopamine, mind
    "science",        # Weird exoplanets, black holes, accidental/failed inventions, megastructures, AI history
    "mythology",      # Greek/Norse/Egyptian/Japanese Yokai/Asian myths, cryptids, cursed objects, urban legends
    "crime",          # Cold War spies, bank/art heists, prison escapes, impostors, cyberattacks, weird trials
    "geography",      # Micronations, weird borders, remote islands, underground cities, uncontacted tribes
    "medicine",       # Rare genetic conditions, miracle surgeries, poisons/medicines, anatomy secrets, pandemics
    "culture_sl",     # Rare foods, painting secrets, Sri Lanka history/archaeology/folklore/endemics, disasters
    "temples_occult", # Ancient/cliff temples, Sri Lanka temples, deity legends, astrology, zodiac, prophecies
    "sports",         # Bizarre Olympic moments, greatest comebacks, biggest upsets, stadium histories, controversies
    "cricket",        # Weird cricket records, iconic SL matches, 1996 World Cup, obscure laws, bizarre run-outs
]

# Regional genre pools (weighted toward high-share local + global viral hooks!)
SLOT_GENRE_POOLS: dict[str, list[tuple[str, int]]] = {
    "tt_lk": [
        ("cricket", 2), ("mystery", 1), ("temples_occult", 2), ("psychology", 2),
        ("culture_sl", 2), ("history", 1), ("nature", 2), ("crime", 1),
        ("science", 2), ("mythology", 1), ("medicine", 2), ("geography", 1), ("sports", 2),
    ],
    "tt_lk_pm": [
        ("mystery", 1), ("culture_sl", 2), ("crime", 1), ("cricket", 2),
        ("psychology", 2), ("temples_occult", 2), ("nature", 2), ("history", 1),
        ("science", 2), ("sports", 2), ("medicine", 2), ("mythology", 1), ("geography", 1),
    ],
    "yt_in": [
        ("cricket", 2), ("mystery", 1), ("temples_occult", 2), ("science", 2),
        ("psychology", 2), ("crime", 1), ("history", 1), ("mythology", 2),
        ("nature", 2), ("sports", 2), ("medicine", 2), ("geography", 1), ("culture_sl", 2),
    ],
    "yt_in_pm": [
        ("psychology", 2), ("crime", 1), ("cricket", 2), ("mystery", 1),
        ("science", 2), ("temples_occult", 2), ("history", 1), ("nature", 2),
        ("mythology", 2), ("sports", 2), ("medicine", 2), ("geography", 1), ("culture_sl", 2),
    ],
    "ig_in": [
        ("psychology", 2), ("mystery", 1), ("cricket", 2), ("science", 2),
        ("temples_occult", 2), ("crime", 1), ("history", 1), ("nature", 2),
    ],
    "yt_gl": [
        ("mystery", 1), ("history", 1), ("science", 2), ("crime", 1),
        ("nature", 2), ("psychology", 2), ("geography", 1), ("medicine", 2),
        ("mythology", 1), ("sports", 2), ("temples_occult", 2), ("cricket", 2), ("culture_sl", 2),
    ],
    "tt_gl": [
        ("psychology", 2), ("crime", 1), ("mystery", 1), ("nature", 2),
        ("history", 1), ("science", 2), ("medicine", 2), ("geography", 1),
        ("sports", 2), ("mythology", 1), ("temples_occult", 2), ("culture_sl", 2), ("cricket", 2),
    ],
}

HOOK_ARCHETYPES = [
    "shocking_number_twist",
    "forbidden_secret_reveal",
    "unbelievable_true_incident",
    "mind_glitch_question",
    "countdown_turning_point",
    "hidden_detail_zoom",
    "vs_contrast_shock",
]


def pick_genre_and_lane(slot_key: str, target_date: str) -> tuple[str, int]:
    pool = SLOT_GENRE_POOLS.get(slot_key) or SLOT_GENRE_POOLS["yt_gl"]
    try:
        dt = datetime.date.fromisoformat(target_date[:10])
        day_ord = dt.toordinal()
    except Exception:
        day_ord = datetime.date.today().toordinal()
    slot_salt = int(hashlib.sha1(slot_key.encode("utf-8")).hexdigest()[:6], 16)
    idx = (day_ord + slot_salt) % len(pool)
    return pool[idx]


def pick_hook_archetype(db: TursoDB | None, slot_key: str, genre: str) -> str:
    offset = 0
    if db and db.enabled:
        try:
            rows = db.execute("SELECT COUNT(*) AS c FROM vf_videos WHERE slot_key = ?", [slot_key])
            offset = int(rows[0]["c"] or 0) if rows else 0
        except Exception:
            pass
    salt = sum(ord(c) for c in f"{slot_key}:{genre}")
    return HOOK_ARCHETYPES[(offset + salt) % len(HOOK_ARCHETYPES)]
