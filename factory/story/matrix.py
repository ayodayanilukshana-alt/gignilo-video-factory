"""
Phase 2 — 7-Genre Rotation Matrix & 8 Hook Archetypes (Blueprint Section 6.2 & 6.3).
Guarantees:
  - Friday = Documented scam on all 3 accounts (region-matched!)
  - Mon-Sun rotate the 6 remaining genres with isoWeek % 6 shift and account offsets (lk=0, in=2, gl=4)
  - 45-day (genre, archetype) cooldown + 3-video per-account archetype cooldown
"""
import datetime
from factory.turso import TursoDB

ROTATING_GENRES = [
    "History twist",
    "Psychology quirk",
    "Science",
    "Tech shift",
    "Work and money history",
    "Unsolved mystery",
]

ACCOUNT_OFFSETS = {
    "tt_lk": 0,
    "tt_lk_pm": 3,
    "yt_in": 2,
    "yt_in_pm": 5,
    "ig_in": 1,
    "yt_gl": 4,
    "tt_gl": 1,
}

HOOK_ARCHETYPES = [
    "cold_open_question",
    "contradiction",
    "number_shock",
    "in_the_middle",
    "countdown",
    "object_first",
    "time_jump",
    "consequence_first",
]

WEEKDAY_LANE_MAP = {
    0: 3,  # Mon: Remote & tech roles
    1: 1,  # Tue: Internships & student paths
    2: 2,  # Wed: Freelance gigs
    3: 2,  # Thu: Bounties & open-source
    4: 1,  # Fri: Safety Friday (beginner-safe + scam check)
    5: 2,  # Sat: Skills & AI tools
    6: 4,  # Sun: Best-paid new roles
}


def pick_genre_and_lane(slot_key: str, target_date: str) -> tuple[str, int]:
    dt = datetime.date.fromisoformat(target_date)
    wd = dt.weekday()  # 0=Mon .. 4=Fri .. 6=Sun
    lane = WEEKDAY_LANE_MAP.get(wd, 2)
    if wd == 4:
        return "Documented scam", lane
    iso_week = dt.isocalendar().week
    # Map non-Friday weekday to 0..5 cleanly
    day_idx = wd if wd < 4 else wd - 1
    offset = ACCOUNT_OFFSETS.get(slot_key, 0)
    genre = ROTATING_GENRES[(day_idx + offset + (iso_week % 6)) % 6]
    return genre, lane


def pick_hook_archetype(db: TursoDB, account: str, genre: str) -> str:
    recent_acc: set[str] = set()
    recent_pair: set[str] = set()
    if db.enabled:
        rows = db.execute(
            "SELECT hook_archetype FROM story_memory WHERE account = ? AND status != 'void' ORDER BY id DESC LIMIT 3",
            [account],
        )
        recent_acc = {str(r["hook_archetype"]) for r in rows}
        rows2 = db.execute(
            "SELECT hook_archetype FROM story_memory WHERE genre = ? AND status != 'void' AND created_at >= datetime('now', '-45 days')",
            [genre],
        )
        recent_pair = {str(r["hook_archetype"]) for r in rows2}

    for arch in HOOK_ARCHETYPES:
        if arch not in recent_acc and arch not in recent_pair:
            return arch
    for arch in HOOK_ARCHETYPES:
        if arch not in recent_acc:
            return arch
    return HOOK_ARCHETYPES[0]
