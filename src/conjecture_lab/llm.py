"""Three-tier LLM router (explorer / investigator / critic) with heuristic offline fallback."""

from __future__ import annotations

import asyncio
import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Literal

import httpx

from .config import AppConfig, TierConfig

TierName = Literal["explorer", "investigator", "critic"]


@dataclass
class UsageStats:
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    heuristic_calls: int = 0
    errors: int = 0
    by_tier: dict[str, int] = field(default_factory=dict)


def extract_json(text: str) -> Any:
    """Best-effort strict JSON extractor from raw text or fenced markdown blocks."""
    text = text.strip()
    if not text:
        raise ValueError("Empty LLM response")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    fenced = re.findall(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    for block in fenced:
        try:
            return json.loads(block.strip())
        except json.JSONDecodeError:
            continue
    for opener, closer in (("{", "}"), ("[", "]")):
        start = text.find(opener)
        end = text.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError(f"Could not parse JSON from response: {text[:240]}")


class LLMRouter:
    """Unified async/sync LLM router supporting OpenAI-compatible, Anthropic, and heuristic mode."""

    def __init__(self, cfg: AppConfig, mode_override: str | None = None) -> None:
        self.cfg = cfg
        self.mode_override = mode_override
        self.usage = UsageStats()

    def effective_mode(self, tier: TierName) -> Literal["llm", "heuristic"]:
        mode = self.mode_override or self.cfg.env.llm_mode
        if mode == "heuristic":
            return "heuristic"
        tcfg = self.cfg.tier(tier)
        if tcfg.api_key:
            return "llm"
        if mode == "llm":
            raise RuntimeError(
                f"LLM mode forced, but no API key configured for tier '{tier}' "
                f"(set CONJ_API_KEY / CONJ_{tier.upper()}_API_KEY / ANTHROPIC_API_KEY in .env)."
            )
        return "heuristic"

    def any_llm_available(self) -> bool:
        return any(self.effective_mode(t) == "llm" for t in ("explorer", "investigator", "critic"))

    async def acomplete_text(
        self,
        tier: TierName,
        system: str,
        user: str,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> str | None:
        if self.effective_mode(tier) == "heuristic":
            self.usage.heuristic_calls += 1
            return None

        tcfg = self.cfg.tier(tier)
        timeout = float(self.cfg.env.timeout_seconds)
        last_err: Exception | None = None
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    if tcfg.provider == "anthropic":
                        text, pt, ct = await self._call_anthropic(
                            client, tcfg, system, user, temperature, max_tokens
                        )
                    else:
                        text, pt, ct = await self._call_openai_compat(
                            client, tcfg, system, user, temperature, max_tokens
                        )
                self.usage.calls += 1
                self.usage.prompt_tokens += pt
                self.usage.completion_tokens += ct
                self.usage.by_tier[tier] = self.usage.by_tier.get(tier, 0) + 1
                return text
            except Exception as exc:
                last_err = exc
                self.usage.errors += 1
                if attempt < 2:
                    await asyncio.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"LLM call failed after retries ({tier}/{tcfg.model}): {last_err}")

    def complete_text(
        self,
        tier: TierName,
        system: str,
        user: str,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> str | None:
        return asyncio.run(
            self.acomplete_text(
                tier=tier,
                system=system,
                user=user,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        )

    async def acomplete_json(
        self,
        tier: TierName,
        system: str,
        user: str,
        temperature: float = 0.1,
        max_tokens: int = 2200,
    ) -> dict[str, Any] | list[Any] | None:
        strict_sys = (
            system.strip()
            + "\n\nCRITICAL: Return ONLY valid JSON matching the requested schema. No prose outside JSON."
        )
        raw = await self.acomplete_text(
            tier=tier,
            system=strict_sys,
            user=user,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if raw is None:
            return None
        return extract_json(raw)

    def complete_json(
        self,
        tier: TierName,
        system: str,
        user: str,
        temperature: float = 0.1,
        max_tokens: int = 2200,
    ) -> dict[str, Any] | list[Any] | None:
        return asyncio.run(
            self.acomplete_json(
                tier=tier,
                system=system,
                user=user,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        )

    async def _call_openai_compat(
        self,
        client: httpx.AsyncClient,
        tcfg: TierConfig,
        system: str,
        user: str,
        temperature: float,
        max_tokens: int,
    ) -> tuple[str, int, int]:
        url = tcfg.base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {tcfg.api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": tcfg.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "max_tokens": max_tokens,
        }
        # Reasoning models like o1/o3 reject custom temperature values on some endpoints.
        if not re.match(r"^(o1|o3|o4)", tcfg.model):
            payload["temperature"] = temperature
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        text = data["choices"][0]["message"]["content"] or ""
        usage = data.get("usage") or {}
        return text, int(usage.get("prompt_tokens", 0)), int(usage.get("completion_tokens", 0))

    async def _call_anthropic(
        self,
        client: httpx.AsyncClient,
        tcfg: TierConfig,
        system: str,
        user: str,
        temperature: float,
        max_tokens: int,
    ) -> tuple[str, int, int]:
        base = tcfg.base_url.rstrip("/")
        if "openai.com" in base or not base:
            base = "https://api.anthropic.com"
        url = base + "/v1/messages"
        headers = {
            "x-api-key": tcfg.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": tcfg.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        parts = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
        usage = data.get("usage") or {}
        return (
            "\n".join(parts),
            int(usage.get("input_tokens", 0)),
            int(usage.get("output_tokens", 0)),
        )


def batch_run(coros: list[Any], concurrency: int = 4) -> list[Any]:
    """Run coroutines with bounded concurrency and return results in order."""

    async def _runner() -> list[Any]:
        sem = asyncio.Semaphore(max(1, concurrency))

        async def _wrap(c: Any) -> Any:
            async with sem:
                return await c

        return await asyncio.gather(*(_wrap(c) for c in coros), return_exceptions=False)

    return asyncio.run(_runner())


def make_run_id(prefix: str) -> str:
    return f"{prefix}_{time.strftime('%Y%m%d_%H%M%S')}"
