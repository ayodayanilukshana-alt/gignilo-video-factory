"""
V11 Real-Company Region-Matched Job Selector.
Fixes the hilarious "Direct Employer සමාගමේ" bug permanently:
  - Strictly rejects jobs with missing/generic company names ("Direct Employer", "Unknown", "Confidential", "N/A").
  - Strictly blocks US/UK/CA/EU/AU/NZ/ANZ-only jobs for LK/IN slots.
  - Formats clean, natural pay labels (never bogus $400 stipends on senior roles).
"""
import logging
import re
from factory.turso import TursoDB

log = logging.getLogger("vf.story.jobs")

FOREIGN_ONLY_RE = re.compile(
    r"\b(us only|u\.s\. only|usa only|united states only|remote\s*[-–—]?\s*us\b|"
    r"must reside in (the )?(us|usa|united states|uk|canada|eu|europe|australia|new zealand)|"
    r"us citizens? only|us work authorization|uk only|canada only|australia|new zealand|\banz\b|"
    r"germany only|france only|europe only|emea only|latam only|americas only|north america only|"
    r"singapore only|japan only|dubai only|on-?site only|hybrid in)\b",
    re.I,
)

GENERIC_COMPANIES = {
    "", "direct employer", "unknown", "confidential", "n/a", "none", "company", "employer", "hiring", "remote", "anonymous", "various"
}

PAY_RE = re.compile(
    r"(\$\s?\d[\d,]*(?:\.\d+)?(?:k|K)?(?:\s?[-–]\s?\$?\d[\d,]*(?:\.\d+)?(?:k|K)?)?\s?(?:/hour|/hr|/month|/mo|/year|/yr)|"
    r"\$\s?\d[\d,]*(?:\.\d+)?(?:k|K)(?:\s?[-–]\s?\$?\d[\d,]*(?:\.\d+)?(?:k|K))?|"
    r"\$\s?[1-9]\d{0,2}(?:,\d{3})+(?:\s?[-–]\s?\$?\d{1,3}(?:,\d{3})+)?|"
    r"\d[\d,]+\s?(?:USD|LKR|INR)(?:/month|/mo|/year|/yr|/hour|/hr)?)",
    re.I,
)


def is_real_company(name: str) -> bool:
    c = (name or "").strip()
    if len(c) < 2:
        return False
    if c.lower() in GENERIC_COMPANIES:
        return False
    if c.lower().startswith(("direct ", "confidential", "unknown")):
        return False
    return True


def is_job_region_safe(job: dict, region: str) -> bool:
    blob = " ".join(str(job.get(k) or "") for k in ("title", "company", "summary", "channels")).strip()
    if FOREIGN_ONLY_RE.search(blob):
        return False
    if not is_real_company(str(job.get("company") or "")):
        return False

    if region == "lk" and "elig_lk" in job:
        return str(job.get("elig_lk") or "").lower() == "yes" or str(job.get("elig_ww") or "") in ("1", "true", "yes")
    if region == "in" and "elig_in" in job:
        return str(job.get("elig_in") or "").lower() == "yes" or str(job.get("elig_ww") or "") in ("1", "true", "yes")

    ch = str(job.get("channels") or "").lower()
    if region == "lk":
        return any(tok in ch for tok in ("lk", "sri", "remote", "bount", "gig", "task"))
    if region == "in":
        return any(tok in ch for tok in ("in", "india", "remote", "bount", "gig", "task"))
    return any(tok in ch for tok in ("remote", "bount", "gig", "task", "ww"))


def extract_pay_display(job: dict) -> str:
    raw = str(job.get("pay") or job.get("pay_raw") or "").strip()
    if raw and not re.fullmatch(r"\$?\d{1,3}", raw):
        return raw
    m = PAY_RE.search(f"{job.get('title', '')} {job.get('summary', '')}")
    if m:
        val = m.group(1).strip()
        if re.fullmatch(r"\$\s?[1-9]\d{2}", val) and any(w in str(job.get("title", "")).lower() for w in ("manager", "director", "senior", "lead", "head", "vp")):
            return "USD Remote • $0 To Apply"
        return val
    return "USD Remote • $0 To Apply"


def select_and_reserve_jobs(db: TursoDB, region: str, day_lane: int, account: str, video_id: int | None = None, limit: int = 2) -> list[dict]:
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
          AND length(trim(COALESCE(j.company, ''))) >= 2
          AND lower(trim(COALESCE(j.company, ''))) NOT IN ('direct employer', 'unknown', 'confidential', 'n/a')
          AND NOT EXISTS (SELECT 1 FROM job_feature_log f WHERE f.job_id = j.id)
        ORDER BY
          CASE WHEN COALESCE(j.lane, 2) = ? THEN 1 ELSE 0 END DESC,
          COALESCE(j.value_score, 0) DESC,
          j.id DESC
        LIMIT 50
        """,
        [day_lane],
    )

    picked: list[dict] = []
    seen_co: set[str] = set()
    for r in rows:
        if not is_job_region_safe(r, region):
            continue
        co = str(r.get("company") or "").strip()
        if co.lower() in seen_co and len(rows) > 4:
            continue
        job_id = int(r["id"])
        try:
            db.execute("INSERT OR IGNORE INTO job_feature_log (job_id, video_id, account) VALUES (?, ?, ?)", [job_id, video_id, account])
            chk = db.execute("SELECT account FROM job_feature_log WHERE job_id = ?", [job_id])
            if chk and chk[0]["account"] != account:
                continue
        except Exception:
            pass
        seen_co.add(co.lower())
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

    log.info("Selected %d real-company, region-safe (%s) jobs", len(picked), region.upper())
    return picked
