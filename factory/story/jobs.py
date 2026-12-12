"""
Phase 2 Region-Matched Live Job Selector + Hard Region Assertion (Blueprint Section 6.6).
Works directly against the LIVE GIGNILO V1.5 Turso `mirror_jobs` table without altering the Brain!
Guarantees: NEVER features US-only / UK-only / Canada-only jobs in Sri Lanka or India videos!
"""
import json
import logging
import re
from factory.turso import TursoDB

log = logging.getLogger("vf.story.jobs")

# Strict hard-exclusion regexes that disqualify a job from LK / IN / WW videos
FOREIGN_ONLY_RE = re.compile(
    r"\b(us only|u\.s\. only|usa only|united states only|remote\s*[-–—]?\s*us\b|"
    r"must reside in (the )?(us|usa|united states|uk|canada|eu|australia)|"
    r"us citizens? only|us work authorization required|authorized to work in the united states|"
    r"uk only|canada only|australia only|germany only|europe only|emea only|latam only)\b",
    re.I,
)

PAY_RE = re.compile(r"(\$\s?\d[\d,]*(?:\s?[-–]\s?\$?\d[\d,]*)?(?:\s?(?:k|K|/hr|/mo|/month|/yr|/year))?|\d[\d,]*\s?(?:USD|LKR|INR))")


def is_job_region_safe(job: dict, region: str) -> bool:
    """Hard deterministic region safety gate (cannot be bypassed by LLM!)."""
    blob = " ".join(str(job.get(k) or "") for k in ("title", "company", "summary", "channels")).strip()
    if FOREIGN_ONLY_RE.search(blob):
        return False

    # If elig_* columns exist on mirror_jobs, enforce them strictly
    if region == "lk" and "elig_lk" in job:
        if str(job.get("elig_lk") or "").lower() == "yes" or str(job.get("elig_ww") or "") in ("1", "true", "yes"):
            return True
        return False
    if region == "in" and "elig_in" in job:
        if str(job.get("elig_in") or "").lower() == "yes" or str(job.get("elig_ww") or "") in ("1", "true", "yes"):
            return True
        return False

    # Live V1.5 mirror_jobs uses `channels` (e.g., '["lk","remote"]' or 'lk,remote,gigs')
    ch = str(job.get("channels") or "").lower()
    if region == "lk":
        return any(tok in ch for tok in ("lk", "sri", "remote", "bount", "gig", "task"))
    if region == "in":
        return any(tok in ch for tok in ("in", "india", "remote", "bount", "gig", "task"))
    return any(tok in ch for tok in ("remote", "bount", "gig", "task", "ww"))


def extract_pay_display(job: dict) -> str:
    raw = str(job.get("pay") or job.get("pay_raw") or "").strip()
    if raw:
        return raw
    m = PAY_RE.search(f"{job.get('title', '')} {job.get('summary', '')}")
    return m.group(1).strip() if m else "Listed on Official Portal"


def select_and_reserve_jobs(db: TursoDB, region: str, day_lane: int, account: str, video_id: int | None = None, limit: int = 2) -> list[dict]:
    """Queries live Turso `mirror_jobs`, applies strict region & anti-repeat filters, and atomically reserves up to 2 jobs."""
    if not db.enabled:
        return []

    rows = db.execute(
        """
        SELECT j.id, j.source_key, j.title, j.company, j.lane, j.cat_code, j.channels, j.url, j.summary, j.value_score, j.fetched_at
        FROM mirror_jobs j
        WHERE COALESCE(j.hidden, 0) = 0
          AND j.url LIKE 'https://%'
          AND COALESCE(j.risk, 0) <= 3
          AND COALESCE(j.verdict, 'P') IN ('P', 'publish', 'published', 'approved')
          AND NOT EXISTS (SELECT 1 FROM job_feature_log f WHERE f.job_id = j.id)
        ORDER BY
          CASE WHEN COALESCE(j.lane, 2) = ? THEN 1 ELSE 0 END DESC,
          COALESCE(j.value_score, 0) DESC,
          j.id DESC
        LIMIT 30
        """,
        [day_lane],
    )

    picked: list[dict] = []
    seen_companies: set[str] = set()

    for r in rows:
        if not is_job_region_safe(r, region):
            continue
        co = str(r.get("company") or "Direct Employer").strip()
        co_key = co.lower()
        if co_key in seen_companies and len(rows) > 4:
            continue
        job_id = int(r["id"])
        # Atomic reservation in job_feature_log (prevents 2 parallel runs featuring the same job)
        try:
            db.execute(
                "INSERT OR IGNORE INTO job_feature_log (job_id, video_id, account) VALUES (?, ?, ?)",
                [job_id, video_id, account],
            )
            chk = db.execute("SELECT account FROM job_feature_log WHERE job_id = ?", [job_id])
            if chk and chk[0]["account"] != account:
                continue
        except Exception:
            pass

        seen_companies.add(co_key)
        picked.append({
            "id": job_id,
            "title": str(r.get("title") or "").strip(),
            "company": co,
            "pay": extract_pay_display(r),
            "lane": int(r.get("lane") or 2),
            "url": str(r.get("url") or ""),
            "summary": str(r.get("summary") or "")[:240],
        })
        if len(picked) >= limit:
            break

    log.info("Selected %d region-safe (%s) jobs from mirror_jobs", len(picked), region.upper())
    return picked
