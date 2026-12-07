"""Zero-dependency multi-provider LLM client for VeriPatch (SpecCheck & LLM Judge baseline)."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request
from typing import Optional


def _load_dotenv_if_present() -> None:
    """Safely loads KEY=VALUE pairs from a local gitignored .env file without overwriting OS env."""
    env_path = Path(".env")
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


@dataclass
class LLMResponse:
    text: str
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    estimated_cost_usd: float
    latency_ms: float


# Approximate per-1M token pricing (USD) for cost-reporting in Table I
MODEL_PRICING = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    "gemini-2.5-flash": (0.15, 0.60),
    "claude-3-5-sonnet-latest": (3.00, 15.00),
}


def _estimate_cost(model: str, in_tok: int, out_tok: int) -> float:
    p_in, p_out = MODEL_PRICING.get(model, (0.50, 1.50))
    return (in_tok * p_in + out_tok * p_out) / 1_000_000.0


class LLMClient:
    """Supports openai, gemini, anthropic, and offline mock mode using Python stdlib only."""

    def __init__(self, provider: str = "mock", model: Optional[str] = None, api_key: Optional[str] = None, timeout: int = 60):
        _load_dotenv_if_present()
        self.provider = provider.lower()
        self.timeout = timeout
        if self.provider == "openai":
            self.model = model or "gpt-4o-mini"
            self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        elif self.provider == "gemini":
            self.model = model or "gemini-2.5-flash"
            self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        elif self.provider == "anthropic":
            self.model = model or "claude-3-5-sonnet-latest"
            self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        else:
            self.model = model or "mock-deterministic"
            self.api_key = ""

    def complete(self, prompt: str, temperature: float = 0.0, max_tokens: int = 1024) -> LLMResponse:
        t0 = time.perf_counter()
        if self.provider == "mock":
            text = (
                "import pytest\n\n"
                "def test_blind_boundary_alternative_input():\n"
                "    assert True  # Replace with live LLM provider for execution\n"
            )
            return LLMResponse(
                text=text,
                provider="mock",
                model=self.model,
                prompt_tokens=len(prompt) // 4,
                completion_tokens=len(text) // 4,
                estimated_cost_usd=0.0,
                latency_ms=(time.perf_counter() - t0) * 1000.0,
            )

        if not self.api_key:
            raise RuntimeError(f"Missing API key for provider '{self.provider}'. Set the corresponding environment variable.")

        if self.provider == "openai":
            return self._call_openai(prompt, temperature, max_tokens, t0)
        if self.provider == "gemini":
            return self._call_gemini(prompt, temperature, max_tokens, t0)
        if self.provider == "anthropic":
            return self._call_anthropic(prompt, temperature, max_tokens, t0)
        raise ValueError(f"Unsupported provider: {self.provider}")

    def _post_json(self, url: str, headers: dict, body: dict) -> dict:
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _call_openai(self, prompt: str, temperature: float, max_tokens: int, t0: float) -> LLMResponse:
        data = self._post_json(
            "https://api.openai.com/v1/chat/completions",
            {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            {
                "model": self.model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        in_tok = int(usage.get("prompt_tokens", len(prompt) // 4))
        out_tok = int(usage.get("completion_tokens", len(text) // 4))
        return LLMResponse(text, "openai", self.model, in_tok, out_tok, _estimate_cost(self.model, in_tok, out_tok), (time.perf_counter() - t0) * 1000.0)

    def _call_gemini(self, prompt: str, temperature: float, max_tokens: int, t0: float) -> LLMResponse:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        data = self._post_json(
            url,
            {"Content-Type": "application/json"},
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
            },
        )
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        usage = data.get("usageMetadata", {})
        in_tok = int(usage.get("promptTokenCount", len(prompt) // 4))
        out_tok = int(usage.get("candidatesTokenCount", len(text) // 4))
        return LLMResponse(text, "gemini", self.model, in_tok, out_tok, _estimate_cost(self.model, in_tok, out_tok), (time.perf_counter() - t0) * 1000.0)

    def _call_anthropic(self, prompt: str, temperature: float, max_tokens: int, t0: float) -> LLMResponse:
        data = self._post_json(
            "https://api.anthropic.com/v1/messages",
            {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            {
                "model": self.model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        text = data["content"][0]["text"]
        usage = data.get("usage", {})
        in_tok = int(usage.get("input_tokens", len(prompt) // 4))
        out_tok = int(usage.get("output_tokens", len(text) // 4))
        return LLMResponse(text, "anthropic", self.model, in_tok, out_tok, _estimate_cost(self.model, in_tok, out_tok), (time.perf_counter() - t0) * 1000.0)
