"""Mode A BYOK Free-Tier LLM Strategy Translator (Gemini, OpenRouter, Ollama)."""

from __future__ import annotations

import ast
import re
from typing import Literal

import httpx

from ..backtest.sandbox import StrategyValidationError, validate_strategy_ast
from ..config import settings

LLMProvider = Literal["offline", "gemini", "openrouter", "ollama"]


class LLMGenerationError(RuntimeError):
    """Raised when an external/local LLM provider fails or outputs unsafe strategy code."""


_CODE_FENCE_RE = re.compile(r"```(?:python)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def _extract_python_code(raw_text: str) -> str:
    match = _CODE_FENCE_RE.search(raw_text)
    if match:
        return match.group(1).strip()
    return raw_text.strip()


def _verify_strategy_structure(code: str) -> None:
    """Confirm AST safety and presence of a Strategy subclass with on_bar()."""
    tree = validate_strategy_ast(code)
    has_strategy_class = False
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            base_names = {
                base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
                for base in node.bases
            }
            if "Strategy" in base_names:
                method_names = {
                    stmt.name for stmt in node.body if isinstance(stmt, ast.FunctionDef)
                }
                if "on_bar" in method_names:
                    has_strategy_class = True
                    break
    if not has_strategy_class:
        raise StrategyValidationError(
            "Generated LLM code must define a class inheriting Strategy "
            "with an on_bar(self, context, bar) method."
        )


def _build_system_prompt(
    symbol: str, timeframe: str, risk_per_trade_pct: float, user_goal: str
) -> str:
    bounded_risk = round(min(max(float(risk_per_trade_pct), 0.25), 2.0), 2)
    return (
        "You are an institutional quantitative researcher writing QuantLoom Python strategies.\n"
        f"Target asset: {symbol}, timeframe: {timeframe}.\n"
        f"Goal: {user_goal}\n\n"
        "Strict Rules:\n"
        "1. Import ONLY from math, statistics, dataclasses, typing, collections, numpy, pandas, "
        "app.backtest.strategy.\n"
        "2. Inherit Strategy via "
        "`from app.backtest.strategy import BarEvent, Strategy, StrategyContext`.\n"
        "3. Use zero future look-ahead: inspect ONLY `context.history` and current `bar`.\n"
        f"4. Include stop-loss, take-profit, and fractional risk <= {bounded_risk}% per trade.\n"
        "5. Include a top-level docstring stating the mathematical assumptions.\n"
        "6. Return ONLY executable Python code inside a single ```python ... ``` block.\n"
    )


async def generate_strategy_via_llm(
    *,
    provider: Literal["gemini", "openrouter", "ollama"],
    symbol: str,
    timeframe: str,
    prompt: str,
    risk_per_trade_pct: float = 1.0,
    api_key: str = "",
    model_name: str = "",
    ollama_url: str = "",
) -> tuple[str, str]:
    """Generate and AST-validate QuantLoom strategy Python code using a free/local LLM provider."""
    instruction = _build_system_prompt(symbol, timeframe, risk_per_trade_pct, prompt)
    chosen_model = model_name.strip() or settings.llm_model

    async with httpx.AsyncClient(timeout=35.0) as client:
        raw_reply = ""
        if provider == "gemini":
            key = api_key.strip() or settings.gemini_api_key.strip()
            if not key:
                raise LLMGenerationError(
                    "Gemini API key missing. Provide a BYOK free-tier key "
                    "or switch to Offline Synthesizer."
                )
            gemini_model = chosen_model or "gemini-2.0-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent"
            resp = await client.post(
                url,
                params={"key": key},
                json={
                    "contents": [{"parts": [{"text": instruction}]}],
                    "generationConfig": {"temperature": 0.25, "maxOutputTokens": 2048},
                },
            )
            if resp.status_code >= 400:
                raise LLMGenerationError(
                    f"Gemini API rejected request (HTTP {resp.status_code}). Check key or quota."
                )
            payload = resp.json()
            candidates = payload.get("candidates") or []
            if not candidates:
                raise LLMGenerationError("Gemini returned no candidates.")
            parts = candidates[0].get("content", {}).get("parts", [])
            raw_reply = "".join(str(p.get("text", "")) for p in parts)

        elif provider == "openrouter":
            key = api_key.strip() or settings.openrouter_api_key.strip()
            if not key:
                raise LLMGenerationError(
                    "OpenRouter API key missing. Provide a BYOK free-tier key "
                    "or switch to Offline Synthesizer."
                )
            or_model = chosen_model or "google/gemini-2.0-flash-exp:free"
            resp = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={
                    "model": or_model,
                    "messages": [{"role": "user", "content": instruction}],
                    "temperature": 0.25,
                },
            )
            if resp.status_code >= 400:
                raise LLMGenerationError(
                    f"OpenRouter rejected request (HTTP {resp.status_code}). "
                    "Check key or model quota."
                )
            payload = resp.json()
            choices = payload.get("choices") or []
            if not choices:
                raise LLMGenerationError("OpenRouter returned empty choices.")
            raw_reply = str(choices[0].get("message", {}).get("content", ""))

        elif provider == "ollama":
            base = (
                ollama_url.strip() or settings.ollama_base_url or "http://localhost:11434"
            ).rstrip("/")
            ollama_model = chosen_model or "qwen2.5-coder:7b"
            try:
                resp = await client.post(
                    f"{base}/api/generate",
                    json={"model": ollama_model, "prompt": instruction, "stream": False},
                )
            except httpx.RequestError as exc:
                raise LLMGenerationError(
                    f"Cannot reach local Ollama server at {base}. "
                    "Start Ollama or switch to Offline Synthesizer."
                ) from exc
            if resp.status_code >= 400:
                raise LLMGenerationError(
                    f"Ollama HTTP {resp.status_code}. Verify model '{ollama_model}' is pulled."
                )
            payload = resp.json()
            raw_reply = str(payload.get("response", ""))

    code = _extract_python_code(raw_reply)
    try:
        _verify_strategy_structure(code)
    except StrategyValidationError as exc:
        raise LLMGenerationError(f"LLM output failed AST sandbox verification: {exc}") from exc

    return (
        code,
        f"Generated via BYOK {provider} ({chosen_model}) and verified by QuantLoom AST sandbox.",
    )
