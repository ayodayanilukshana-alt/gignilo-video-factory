import logging
import os
from pathlib import Path
import time
import httpx

log = logging.getLogger("vf.turso")


def normalize_turso_url(raw: str) -> str:
    u = (raw or "").strip().rstrip("/")
    if u.startswith("libsql://"):
        return "https://" + u[len("libsql://"):]
    if u.startswith("wss://"):
        return "https://" + u[len("wss://"):]
    if u and not u.startswith(("http://", "https://")):
        return "https://" + u
    return u


def _enc(val) -> dict:
    if val is None:
        return {"type": "null"}
    if isinstance(val, bool):
        return {"type": "integer", "value": "1" if val else "0"}
    if isinstance(val, int):
        return {"type": "integer", "value": str(val)}
    if isinstance(val, float):
        return {"type": "float", "value": float(val)}
    return {"type": "text", "value": str(val)}


def _dec(cell: dict):
    t = cell.get("type")
    if t == "null" or t is None:
        return None
    v = cell.get("value")
    if t == "integer":
        return int(v)
    if t == "float":
        return float(v)
    return v


def _parse_rows(res_obj: dict) -> list[dict]:
    cols = [c.get("name", f"c{i}") for i, c in enumerate(res_obj.get("cols") or [])]
    return [
        {cols[i]: _dec(row[i]) for i in range(min(len(cols), len(row)))}
        for row in (res_obj.get("rows") or [])
    ]


class TursoDB:
    def __init__(self, url: str | None = None, token: str | None = None):
        self.base_url = normalize_turso_url(url or os.getenv("TURSO_URL", ""))
        self.token = (token or os.getenv("TURSO_TOKEN", "")).strip()
        self.enabled = bool(self.base_url and self.token)

    def batch(self, statements: list[tuple[str, list | tuple | None]]) -> list[list[dict]]:
        if not self.enabled or not statements:
            return []
        reqs = []
        for sql, args in statements:
            stmt: dict = {"sql": sql}
            if args:
                stmt["args"] = [_enc(a) for a in args]
            reqs.append({"type": "execute", "stmt": stmt})
        reqs.append({"type": "close"})

        last_err = None
        for attempt in range(3):
            try:
                with httpx.Client(timeout=25) as client:
                    r = client.post(
                        f"{self.base_url}/v2/pipeline",
                        headers={
                            "Authorization": f"Bearer {self.token}",
                            "Content-Type": "application/json",
                        },
                        json={"requests": reqs},
                    )
                    r.raise_for_status()
                    data = r.json()
                results = data.get("results") or []
                out: list[list[dict]] = []
                for i in range(len(statements)):
                    item = results[i] if i < len(results) else {}
                    if item.get("type") == "error":
                        msg = (item.get("error") or {}).get("message", str(item))
                        raise RuntimeError(f"Turso SQL error #{i}: {msg}")
                    out.append(_parse_rows((item.get("response") or {}).get("result") or {}))
                return out
            except Exception as e:
                last_err = e
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"Turso batch failed after 3 attempts: {last_err}")

    def execute(self, sql: str, args: list | tuple | None = None) -> list[dict]:
        res = self.batch([(sql, args)])
        return res[0] if res else []

    def apply_sql_file(self, path: Path) -> int:
        raw = path.read_text(encoding="utf-8")
        # Strip -- comment lines cleanly before splitting on ;
        cleaned_lines = [ln for ln in raw.splitlines() if not ln.strip().startswith("--")]
        stmts = [s.strip() for s in chr(10).join(cleaned_lines).split(";") if s.strip()]
        for i in range(0, len(stmts), 10):
            self.batch([(s, None) for s in stmts[i : i + 10]])
        log.info("Applied %d DDL/seed statements from %s", len(stmts), path.name)
        return len(stmts)

    def log_event(self, video_id: int | None, stage: str, state: str, detail: str = "") -> None:
        if not self.enabled:
            return
        try:
            self.execute(
                "INSERT INTO vf_pipeline_events (video_id, stage, state, detail) VALUES (?, ?, ?, ?)",
                [video_id, stage, state, str(detail)[:300]],
            )
        except Exception as e:
            log.debug("log_event skipped: %s", e)
