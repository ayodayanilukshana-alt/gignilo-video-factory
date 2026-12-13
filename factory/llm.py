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

DAILY_WT_CAP = 120_000.0

DEFAULT_ROUTES: dict[str, list[tuple[str, float, int]]] = {
    "story_seed": [("deepseek-v4-flash", 0.1, 1200), ("qwen3.7-plus", 0.1, 1200)],
    "dup_judge": [("mimo-v2.5", 0.05, 150), ("hy4flash", 0.001, 150)],
    "script_en": [("qwen3.8-max", 0.3, 2600), ("deepseek-v4.1-flash", 0.3, 2600)],
    "script_si": [("gemini-3.7-flash", 1.0, 3000), ("gemini-3.8-flash", 1.0, 3000)],
    "script_hi": [("qwen3.8-max", 0.3, 2800), ("deepseek-v4.1-flash", 0.3, 2800)],
    "fact_check": [("qwen3.7-max", 0.2, 1200), ("deepseek-v4-flash", 0.1, 1200)],
    "storyboard": [("deepseek-v4.1-flash", 0.3, 8192), ("qwen3.7-max", 0.2, 8192)],
    "tsx_coder": [("deepseek-v4.1-flash", 0.3, 8192), ("qwen3.8-max", 0.3, 8192), ("gemini-3.8-flash", 1.0, 8192)],
    "visual_qc": [("nemotron-3.5-super-vl", 0.001, 1200), ("gemini-3.5-flash", 1.0, 1200)],
    "repair_plan": [("deepseek-v4.1-flash", 0.3, 8192), ("qwen3.7-max", 0.2, 8192)],
    "captions_en_hi": [("qwen3.7-plus", 0.1, 1200)],
    "captions_si": [("gemini-3.7-flash", 1.0, 1200)],
    "text_packs": [("deepseek-v4-flash", 0.1, 1600)],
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
        raise ValueError(f"Could not parse JSON from model response: {txt[:220]}")


def _direct_gemini_text_fallback(
    messages: list[dict],
    expect_json: bool,
    temperature: float,
    max_tokens: int | None = None,
) -> dict | None:
    """Emergency $0 direct Google AI Studio fallback if RelayModels is temporarily 503."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    sys_parts = [m["content"] for m in messages if m.get("role") == "system" and isinstance(m.get("content"), str)]
    user_parts = []
    for m in messages:
        if m.get("role") != "system":
            c = m.get("content")
            if isinstance(c, str):
                user_parts.append({"text": c})
            elif isinstance(c, list):
                for item in c:
                    if item.get("type") == "text":
                        user_parts.append({"text": item["text"]})
                    elif item.get("type") == "image_url":
                        url = (item.get("image_url") or {}).get("url", "")
                        if url.startswith("data:") and ";base64," in url:
                            mime = url.split(";")[0].replace("data:", "")
                            b64 = url.split(";base64,", 1)[1]
                            user_parts.append({"inlineData": {"mimeType": mime, "data": b64}})

    for model in ("gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        gen_cfg: dict = {"temperature": temperature}
        if max_tokens:
            gen_cfg["maxOutputTokens"] = max_tokens
        body: dict = {
            "contents": [{"role": "user", "parts": user_parts}],
            "generationConfig": gen_cfg,
        }
        if sys_parts:
            body["systemInstruction"] = {"parts": [{"text": "\n".join(sys_parts)}]}
        if expect_json:
            body["generationConfig"]["responseMimeType"] = "application/json"
        try:
            with httpx.Client(timeout=80) as client:
                r = client.post(url, json=body)
            if r.status_code != 200:
                continue
            data = r.json()
            txt = data["candidates"][0]["content"]["parts"][0]["text"]
            return {"model": f"direct:{model}", "text": txt, "json": extract_json_object(txt) if expect_json else None, "cached": False}
        except Exception as e:
            log.warning("Direct Gemini fallback (%s) error: %s", model, str(e)[:120])
    return None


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
                    "SELECT model, ratio, COALESCE(max_tokens, 2000) AS max_tokens FROM vf_model_routes WHERE stage = ? AND enabled = 1 ORDER BY rank ASC",
                    [stage],
                )
                if rows:
                    return [(str(r["model"]), float(r["ratio"]), int(r["max_tokens"])) for r in rows]
            except Exception:
                pass
        return DEFAULT_ROUTES.get(stage, [("deepseek-v4-flash", 0.1, 2000)])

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
        temperature: float = 0.25,
        use_cache: bool = True,
        max_tokens: int | None = None,
    ) -> dict:
        self._check_budget()
        chain = self._get_chain(stage)
        last_err = None

        if self.api_key:
            for model, ratio, route_max_tokens in chain:
                eff_max_tokens = max(route_max_tokens, max_tokens) if max_tokens else route_max_tokens
                now = time.time()
                fails = [t for t in self._breaker.get(model, []) if now - t < 600]
                self._breaker[model] = fails
                if len(fails) >= 3:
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
                    "max_tokens": eff_max_tokens,
                }
                if expect_json:
                    payload["response_format"] = {"type": "json_object"}

                for attempt in range(2):
                    try:
                        with httpx.Client(timeout=80) as client:
                            r = client.post(
                                f"{self.base_url}/chat/completions",
                                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                                json=payload,
                            )
                        if r.status_code in (400, 422) and "response_format" in payload:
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
                                self.db.execute("INSERT OR REPLACE INTO vf_llm_cache (key, response) VALUES (?, ?)", [cache_key, txt])
                            except Exception:
                                pass
                        return {"model": model, "text": txt, "json": parsed, "cached": False}
                    except Exception as e:
                        last_err = e
                        log.warning("Stage %s model %s attempt %d error: %s", stage, model, attempt + 1, str(e)[:160])
                        if attempt == 0:
                            time.sleep(2.0)

                self._breaker.setdefault(model, []).append(time.time())

        # Emergency direct Gemini free fallback so scheduled videos NEVER fail on RelayModels 503!
        direct = _direct_gemini_text_fallback(messages, expect_json, temperature, max_tokens=max_tokens)
        if direct:
            log.info("Stage %s recovered via %s", stage, direct["model"])
            return direct

        raise RuntimeError(f"All models failed for stage '{stage}': {last_err}")
