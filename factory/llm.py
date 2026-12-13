import base64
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

# Raised from 120,000 -> 2,000,000 WT so multi-slot daily production (SL + India + Global + tests) NEVER trips prematurely!
DAILY_WT_CAP = float(os.getenv("DAILY_WT_CAP", "2000000") or "2000000")

DEFAULT_ROUTES: dict[str, list[tuple[str, float, int]]] = {
    "story_seed": [("deepseek-v4-flash", 0.1, 1400), ("qwen3.7-plus", 0.1, 1400)],
    "dup_judge": [("mimo-v2.5", 0.05, 180), ("hy4flash", 0.001, 180)],
    "script_en": [("qwen3.8-max", 0.3, 2800), ("deepseek-v4.1-flash", 0.3, 2800)],
    "script_si": [("gemini-3.8-flash", 1.0, 3600), ("gemini-3.7-flash", 1.0, 3600), ("deepseek-v4.1-flash", 0.3, 3600)],
    "script_hi": [("qwen3.8-max", 0.3, 3000), ("deepseek-v4.1-flash", 0.3, 3000)],
    "fact_check": [("qwen3.7-max", 0.2, 1200), ("deepseek-v4-flash", 0.1, 1200)],
    "storyboard": [("deepseek-v4.1-flash", 0.3, 4800), ("qwen3.7-max", 0.2, 4800)],
    "visual_qc": [("nemotron-3.5-super-vl", 0.001, 1200), ("gemini-3.5-flash", 1.0, 1200)],
    "repair_plan": [("deepseek-v4.1-flash", 0.3, 1200)],
    "captions_en_hi": [("qwen3.7-plus", 0.1, 1200), ("deepseek-v4-flash", 0.1, 1200)],
    "captions_si": [("gemini-3.8-flash", 1.0, 1200), ("deepseek-v4-flash", 0.1, 1200)],
    "text_packs": [("deepseek-v4-flash", 0.1, 1600), ("qwen3.7-plus", 0.1, 1600)],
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
        raise ValueError(f"Could not parse JSON from model response: {txt[:240]}")


def _collect_gemini_keys() -> list[str]:
    raw_pool = os.getenv("GEMINI_API_KEYS", "") + "," + os.getenv("GEMINI_API_KEY", "")
    keys: list[str] = []
    for k in re.split(r"[,;\s]+", raw_pool):
        k = k.strip()
        if k and k not in keys:
            keys.append(k)
    return keys


def _direct_gemini_text_fallback(messages: list[dict], expect_json: bool, temperature: float) -> dict | None:
    """Emergency direct Google AI Studio fallback if RelayModels is temporarily unavailable."""
    keys = _collect_gemini_keys()
    if not keys:
        return None
    sys_parts = [m["content"] for m in messages if m.get("role") == "system" and isinstance(m.get("content"), str)]
    user_parts: list[dict] = []
    for m in messages:
        if m.get("role") == "system":
            continue
        c = m.get("content")
        if isinstance(c, str):
            user_parts.append({"text": c})
        elif isinstance(c, list):
            for item in c:
                if item.get("type") == "text":
                    user_parts.append({"text": item["text"]})
                elif item.get("type") == "image_url":
                    url = (item.get("image_url") or {}).get("url") or ""
                    if url.startswith("data:") and ";base64," in url:
                        mime = url.split(";base64,")[0].replace("data:", "")
                        b64 = url.split(";base64,", 1)[1]
                        user_parts.append({"inlineData": {"mimeType": mime, "data": b64}})

    gen_cfg: dict = {"temperature": temperature, "maxOutputTokens": 4800}
    if expect_json:
        gen_cfg["responseMimeType"] = "application/json"

    payload: dict = {"contents": [{"role": "user", "parts": user_parts}], "generationConfig": gen_cfg}
    if sys_parts:
        payload["systemInstruction"] = {"parts": [{"text": "\n\n".join(sys_parts)}]}

    for api_key in keys[:3]:
        for model in ("gemini-3.8-flash", "gemini-3.5-flash", "gemini-2.5-flash"):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            try:
                with httpx.Client(timeout=75) as client:
                    r = client.post(url, json=payload)
                if r.status_code != 200:
                    continue
                parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                txt = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
                if not txt:
                    continue
                out: dict = {"model": f"direct:{model}", "text": txt, "wt": 0.0}
                if expect_json:
                    out["json"] = extract_json_object(txt)
                return out
            except Exception:
                continue
    return None


class RelayRouter:
    def __init__(self, db: TursoDB | None = None) -> None:
        self.db = db
        self.base_url = (os.getenv("RELAY_BASE_URL") or "https://api.relaymodels.com/v1").rstrip("/")
        self.api_key = (os.getenv("RELAY_API_KEY") or "").strip()

    def _today_utc(self) -> str:
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    def _today_wt(self) -> float:
        if not self.db or not self.db.enabled:
            return 0.0
        try:
            rows = self.db.execute(
                "SELECT COALESCE(SUM(weighted_tokens), 0) AS s FROM vf_cost_ledger WHERE run_date = ?",
                [self._today_utc()],
            )
            return float(rows[0]["s"] or 0.0) if rows else 0.0
        except Exception:
            return 0.0

    def _record_cost(self, stage: str, model: str, pt: int, ct: int, wt: float) -> None:
        if not self.db or not self.db.enabled:
            return
        try:
            self.db.execute(
                "INSERT INTO vf_cost_ledger (run_date, stage, model, prompt_tokens, completion_tokens, weighted_tokens) VALUES (?, ?, ?, ?, ?, ?)",
                [self._today_utc(), stage, model, pt, ct, round(wt, 2)],
            )
        except Exception:
            pass

    def _cache_get(self, key: str) -> str | None:
        if not self.db or not self.db.enabled:
            return None
        try:
            rows = self.db.execute("SELECT response_text FROM vf_llm_cache WHERE cache_key = ? LIMIT 1", [key])
            return str(rows[0]["response_text"]) if rows else None
        except Exception:
            return None

    def _cache_set(self, key: str, stage: str, model: str, text: str) -> None:
        if not self.db or not self.db.enabled:
            return
        try:
            self.db.execute(
                "INSERT OR REPLACE INTO vf_llm_cache (cache_key, stage, model, response_text) VALUES (?, ?, ?, ?)",
                [key, stage, model, text],
            )
        except Exception:
            pass

    def complete_messages(
        self,
        stage: str,
        messages: list[dict],
        *,
        expect_json: bool = False,
        temperature: float = 0.35,
        use_cache: bool = False,
        max_tokens: int | None = None,
    ) -> dict:
        cache_key = ""
        if use_cache:
            blob = json.dumps({"s": stage, "m": messages, "j": expect_json}, sort_keys=True, ensure_ascii=False)
            cache_key = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]
            hit = self._cache_get(cache_key)
            if hit:
                out: dict = {"model": f"cache:{stage}", "text": hit, "wt": 0.0}
                if expect_json:
                    try:
                        out["json"] = extract_json_object(hit)
                        return out
                    except Exception:
                        pass
                else:
                    return out

        cap = float(os.getenv("DAILY_WT_CAP", str(DAILY_WT_CAP)) or str(DAILY_WT_CAP))
        if cap > 0:
            used_wt = self._today_wt()
            if used_wt >= cap:
                log.warning("Daily WT budget cap reached (%.0f >= %.0f WT) -> switching to direct Gemini fallback!", used_wt, cap)
                fb = _direct_gemini_text_fallback(messages, expect_json, temperature)
                if fb:
                    return fb
                raise RuntimeError(f"Daily WT budget guard tripped: {int(used_wt)} >= {int(cap)} WT")

        routes = DEFAULT_ROUTES.get(stage) or DEFAULT_ROUTES["storyboard"]
        last_err: Exception | None = None

        if self.api_key:
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            for model, mult, def_max in routes:
                payload: dict = {
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens or def_max,
                }
                if expect_json and "vision" not in stage and "vl" not in model:
                    payload["response_format"] = {"type": "json_object"}
                for retry in range(2):
                    try:
                        with httpx.Client(timeout=95) as client:
                            r = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
                        if r.status_code == 400 and "response_format" in payload:
                            payload.pop("response_format", None)
                            continue
                        if r.status_code in (429, 502, 503, 504) and retry == 0:
                            time.sleep(3.5)
                            continue
                        r.raise_for_status()
                        data = r.json()
                        txt = str((((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "")).strip()
                        if not txt:
                            raise RuntimeError(f"Empty content from {model}")
                        usage = data.get("usage") or {}
                        pt = int(usage.get("prompt_tokens") or 0)
                        ct = int(usage.get("completion_tokens") or 0)
                        wt = (pt + ct) * mult
                        self._record_cost(stage, model, pt, ct, wt)
                        res: dict = {"model": model, "text": txt, "wt": wt}
                        if expect_json:
                            res["json"] = extract_json_object(txt)
                        if use_cache and cache_key:
                            self._cache_set(cache_key, stage, model, txt)
                        return res
                    except Exception as e:
                        last_err = e
                        break

        fb = _direct_gemini_text_fallback(messages, expect_json, temperature)
        if fb:
            if use_cache and cache_key:
                self._cache_set(cache_key, stage, fb["model"], fb["text"])
            return fb

        raise RuntimeError(f"All models failed for stage '{stage}': {last_err}")
