import datetime
import hashlib
import json
import logging
import os
import re
import time
import httpx
from factory.turso import TursoDB

log = logging.getLogger("vf.llm")

DAILY_WT_CAP = 120_000.0  # Section 3.3 safety guard (~3x expected daily load)

DEFAULT_ROUTES: dict[str, list[tuple[str, float, int]]] = {
    "visual_qc": [("nemotron-3.5-super-vl", 0.001, 1200), ("gemini-3.5-flash", 1.0, 1200)],
    "repair_plan": [("deepseek-v4.1-flash", 0.3, 800), ("qwen3.7-max", 0.2, 800)],
    "storyboard": [("deepseek-v4.1-flash", 0.3, 3600), ("qwen3.7-max", 0.2, 3600)],
}


def extract_json_object(raw_text: str) -> dict:
    txt = (raw_text or "").strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```[a-zA-Z]*\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    try:
        return json.loads(txt)
    except Exception:
        m = re.search(r"\{.*\}", txt, re.S)
        if m:
            return json.loads(m.group(0))
        raise ValueError(f"Could not parse JSON from model response: {txt[:200]}")


class RelayRouter:
    def __init__(self, db: TursoDB | None = None):
        self.db = db
        self.base_url = os.getenv("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
        self.api_key = (os.getenv("RELAY_API_KEY") or os.getenv("RELAY_KEY") or "").strip()
        self._breaker: dict[str, list[float]] = {}

    def _today_str(self) -> str:
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    def _check_budget(self) -> None:
        if not self.db or not self.db.enabled:
            return
        rows = self.db.execute("SELECT COALESCE(SUM(wt), 0) AS total_wt FROM vf_cost_ledger WHERE day = ?", [self._today_str()])
        used = float(rows[0]["total_wt"]) if rows else 0.0
        if used >= DAILY_WT_CAP:
            raise RuntimeError(f"Daily WT budget guard tripped: {used:.0f} >= {DAILY_WT_CAP:.0f} WT")

    def _get_chain(self, stage: str) -> list[tuple[str, float, int]]:
        if self.db and self.db.enabled:
            try:
                rows = self.db.execute(
                    "SELECT model, ratio, COALESCE(max_tokens, 1600) AS max_tokens FROM vf_model_routes WHERE stage = ? AND enabled = 1 ORDER BY rank ASC",
                    [stage],
                )
                if rows:
                    return [(str(r["model"]), float(r["ratio"]), int(r["max_tokens"])) for r in rows]
            except Exception:
                pass
        return DEFAULT_ROUTES.get(stage, [("deepseek-v4-flash", 0.1, 1600)])

    def _record_usage(self, stage: str, model: str, ratio: float, tin: int, tout: int) -> None:
        if not self.db or not self.db.enabled:
            return
        wt = (tin + tout) * ratio
        try:
            self.db.execute(
                "INSERT INTO vf_cost_ledger (day, stage, model, tokens_in, tokens_out, ratio, wt) VALUES (?, ?, ?, ?, ?, ?, ?)",
                [self._today_str(), stage, model, tin, tout, ratio, wt],
            )
        except Exception:
            pass

    def complete_messages(
        self,
        stage: str,
        messages: list[dict],
        *,
        expect_json: bool = False,
        temperature: float = 0.2,
        use_cache: bool = True,
    ) -> dict:
        if not self.api_key:
            raise RuntimeError("RELAY_API_KEY / RELAY_KEY not set")
        self._check_budget()

        chain = self._get_chain(stage)
        last_err = None

        for model, ratio, max_tokens in chain:
            # Skip if circuit breaker tripped (3 failures in 10 min)
            now = time.time()
            fails = [t for t in self._breaker.get(model, []) if now - t < 600]
            self._breaker[model] = fails
            if len(fails) >= 3:
                log.warning("Circuit open for %s, skipping to fallback", model)
                continue

            cache_key = None
            if use_cache and self.db and self.db.enabled:
                h_src = f"{stage}|{model}|{json.dumps(messages, sort_keys=True)}"
                cache_key = hashlib.sha256(h_src.encode("utf-8")).hexdigest()[:40]
                cached = self.db.execute("SELECT response FROM vf_llm_cache WHERE key = ?", [cache_key])
                if cached:
                    raw = str(cached[0]["response"])
                    return {"model": model, "text": raw, "json": extract_json_object(raw) if expect_json else None, "cached": True}

            payload: dict = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if expect_json:
                payload["response_format"] = {"type": "json_object"}

            for attempt in range(2):
                try:
                    with httpx.Client(timeout=75) as client:
                        r = client.post(
                            f"{self.base_url}/chat/completions",
                            headers={
                                "Authorization": f"Bearer {self.api_key}",
                                "Content-Type": "application/json",
                            },
                            json=payload,
                        )
                    if r.status_code in (400, 422) and "response_format" in payload:
                        # Retry once without response_format if gateway/model rejects it
                        payload.pop("response_format", None)
                        continue
                    r.raise_for_status()
                    data = r.json()
                    txt = str(data["choices"][0]["message"]["content"] or "").strip()
                    usage = data.get("usage") or {}
                    self._record_usage(stage, model, ratio, int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0))
                    parsed = extract_json_object(txt) if expect_json else None
                    if cache_key and self.db and self.db.enabled:
                        try:
                            self.db.execute(
                                "INSERT OR REPLACE INTO vf_llm_cache (key, response) VALUES (?, ?)",
                                [cache_key, txt],
                            )
                        except Exception:
                            pass
                    return {"model": model, "text": txt, "json": parsed, "cached": False}
                except Exception as e:
                    last_err = e
                    log.warning("Stage %s model %s attempt %d error: %s", stage, model, attempt + 1, str(e)[:180])
                    if attempt == 0:
                        time.sleep(2.0)

            self._breaker.setdefault(model, []).append(time.time())

        raise RuntimeError(f"All models failed for stage '{stage}': {last_err}")
