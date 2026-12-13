"""
Phase 2 Anti-Repetition Gates (Blueprint Section 6.5 & 6.7).
- Exact topic_hash unique index (global across all languages!)
- 180-day entity_keys Jaccard overlap >= 0.5 rejection
- 90-day 64-bit SimHash hook Hamming distance < 12 check
"""
import hashlib
import json
import re
from factory.turso import TursoDB


def compute_topic_hash(primary_entity: str, era_or_year: str = "") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", f"{primary_entity}|{era_or_year}".lower()).strip("-")
    return hashlib.sha1(slug.encode("utf-8")).hexdigest()[:24]


def compute_simhash64(text: str) -> str:
    tokens = re.findall(r"[a-z0-9\u0D80-\u0DFF]{2,}", (text or "").lower())
    if not tokens:
        return "0" * 16
    bits = [0] * 64
    for tok in tokens:
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest()[:16], 16)
        for b in range(64):
            bits[b] += 1 if (h & (1 << b)) else -1
    val = 0
    for b in range(64):
        if bits[b] > 0:
            val |= (1 << b)
    return f"{val:016x}"


def hamming_hex(h1: str, h2: str) -> int:
    try:
        return (int(h1, 16) ^ int(h2, 16)).bit_count()
    except Exception:
        return 64


def jaccard_overlap(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / max(1, len(a | b))


def check_story_collision(
    db: TursoDB,
    topic_hash: str,
    entity_keys: list[str],
    hook_text: str,
    *,
    lang: str = "",
) -> tuple[bool, str]:
    """Returns (is_ok, reason) scoped per language so hero stories can be localized across si/hi/en."""
    if not db.enabled:
        return True, "ok_offline"

    # Gate 1: Exact per-language topic_hash check (caller prefixes topic_hash with "{lang}|")
    ex = db.execute("SELECT id FROM story_memory WHERE topic_hash = ? AND status != 'void' LIMIT 1", [topic_hash])
    if ex:
        return False, "duplicate_topic_hash"

    # Gate 2: 180-day Entity Jaccard overlap (scoped within same language!)
    ent_set = {e.strip().lower() for e in entity_keys if e.strip()}
    if lang:
        rows = db.execute(
            "SELECT entity_keys FROM story_memory WHERE lang = ? AND status != 'void' AND created_at >= datetime('now', '-180 days')",
            [lang],
        )
    else:
        rows = db.execute(
            "SELECT entity_keys FROM story_memory WHERE status != 'void' AND created_at >= datetime('now', '-180 days')"
        )
    for r in rows:
        try:
            old_set = {str(x).strip().lower() for x in json.loads(r["entity_keys"] or "[]")}
            if jaccard_overlap(ent_set, old_set) >= 0.5:
                return False, "entity_overlap_180d"
        except Exception:
            pass

    # Gate 3: 90-day Hook SimHash Hamming distance (scoped within same language!)
    hsig = compute_simhash64(hook_text)
    if lang:
        hrows = db.execute(
            "SELECT hook_sig FROM story_memory WHERE lang = ? AND status != 'void' AND hook_sig IS NOT NULL AND created_at >= datetime('now', '-90 days')",
            [lang],
        )
    else:
        hrows = db.execute(
            "SELECT hook_sig FROM story_memory WHERE status != 'void' AND hook_sig IS NOT NULL AND created_at >= datetime('now', '-90 days')"
        )
    for r in hrows:
        if hamming_hex(hsig, str(r["hook_sig"])) < 12:
            return False, "hook_too_similar_90d"

    return True, "ok"
