"""
Phase 3 — Atomic 7-Day Cooldown Reference Style Picker (Blueprint Section 5.5).
Guarantees:
  - No style repeats within 7 days.
  - Same style is NEVER used across languages on the same target_date.
  - Gracefully relaxes cooldown (logging `cooldown_relaxed`) if fewer than 21 refs are enabled yet.
"""
import json
import logging
from pathlib import Path
from factory.turso import TursoDB

log = logging.getLogger("vf.style.pick")


def pick_style_dna(db: TursoDB, target_date: str, default_dna_path: Path, video_id: int | None = None) -> tuple[int | None, dict]:
    fallback_dna = json.loads(default_dna_path.read_text(encoding="utf-8"))
    if not db.enabled:
        return None, fallback_dna

    # Primary strict 7-day cooldown + no same-day cross-language collision!
    rows = db.execute(
        """
        SELECT id, name, dna_json FROM reference_styles
        WHERE enabled = 1 AND status = 'ready'
          AND (last_used_at IS NULL OR last_used_at <= datetime('now', '-7 days'))
          AND id NOT IN (
              SELECT style_id FROM vf_videos
              WHERE target_date = ? AND style_id IS NOT NULL AND status NOT IN ('voided', 'failed')
          )
        ORDER BY last_used_at IS NOT NULL, RANDOM()
        LIMIT 1
        """,
        [target_date],
    )

    relaxed = False
    if not rows:
        # Graceful fallback: oldest-used style not used today
        relaxed = True
        rows = db.execute(
            """
            SELECT id, name, dna_json FROM reference_styles
            WHERE enabled = 1 AND status = 'ready'
              AND id NOT IN (
                  SELECT style_id FROM vf_videos
                  WHERE target_date = ? AND style_id IS NOT NULL AND status NOT IN ('voided', 'failed')
              )
            ORDER BY COALESCE(last_used_at, '1970-01-01') ASC, RANDOM()
            LIMIT 1
            """,
            [target_date],
        )

    if not rows:
        return None, fallback_dna

    picked = rows[0]
    sid = int(picked["id"])
    db.execute("UPDATE reference_styles SET last_used_at = datetime('now'), use_count = use_count + 1 WHERE id = ?", [sid])
    if relaxed:
        db.log_event(video_id, "style_pick", "warn", f"cooldown_relaxed: picked style #{sid} ({picked['name']})")
    else:
        db.log_event(video_id, "style_pick", "ok", f"style #{sid} ({picked['name']})")

    return sid, json.loads(str(picked["dna_json"]))
