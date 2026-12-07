"""A tiny client for any OpenAI-compatible chat endpoint, with tool calling. Standard library only.

Set these (or put them in your shell profile):
    LLM_BASE_URL  e.g. http://localhost:11434/v1  (Ollama, free, on your laptop)
                  or https://<your-resource>.openai.azure.com/openai/v1  (Azure for Students)
    LLM_MODEL     e.g. qwen2.5:7b or llama3.1 (Ollama), or your Azure deployment name
    LLM_API_KEY   anything for Ollama; your key for Azure
    LLM_EXTRA     optional JSON added to every request, for a model's own settings,
                  e.g. {"reasoning_effort": "none"} (some GPT models need it for tool calls)

We run your agent with our own model settings, so don't hard-code yours.

    from llm import chat
    msg = chat([{"role": "user", "content": "hi"}], tools=TOOL_SCHEMAS)
    msg["content"], msg.get("tool_calls")   # tool_calls[i]["function"]["name"] / ["arguments"] (a JSON string)
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


def settings() -> dict[str, str]:
    """Read supported settings from the project .env, then the process environment."""
    names = ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY", "LLM_EXTRA", "BASKET_LANE_MODE")
    values = {}
    path = Path(__file__).with_name(".env")
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, separator, value = line.partition("=")
            if separator and name.strip() in names:
                values[name.strip()] = value.strip().strip("\"'")
    values.update({name: os.environ[name] for name in names if name in os.environ})
    return values


def _post(url: str, body: dict, headers: dict, timeout: float) -> dict:
    """POST the chat and return the reply. Newer models (e.g. GPT-5-class on Azure) refuse `temperature` 0 and
    `max_tokens`: when the model says so, ask once more without them."""
    for attempt in range(2):
        req = urllib.request.Request(url, json.dumps(body).encode(), headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace") if e.code == 400 else ""
            if attempt or not any(k in detail for k in ("temperature", "max_tokens")):
                raise
            body = {k: v for k, v in body.items() if k not in ("temperature", "max_tokens")}
    raise AssertionError("unreachable")


def chat(messages: list[dict], tools: list[dict] | None = None, temperature: float = 0.0,
         timeout: int = 120, *, response_format: dict | None = None) -> dict:
    """Send the chat and return the assistant's message: {"role": "assistant", "content": ..., "tool_calls": [...]}."""
    config = settings()
    base = config.get("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    key = config.get("LLM_API_KEY") or "ollama"
    body = {"model": config.get("LLM_MODEL", "qwen2.5:7b"), "messages": messages, "temperature": temperature}
    if tools:
        body["tools"] = tools
    body.update(json.loads(config.get("LLM_EXTRA") or "{}"))
    if response_format is not None:
        body["response_format"] = response_format
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "BasketLaneSupport/1.0",
        "Authorization": f"Bearer {key}",
        "api-key": key,
    }
    return _post(f"{base}/chat/completions", body, headers, timeout)["choices"][0]["message"]


def _connectivity_check() -> None:
    try:
        reply = chat([{"role": "user", "content": "Say hello in five words."}], timeout=15)
    except urllib.error.HTTPError as error:
        if error.code != 429:
            raise SystemExit(f"LLM connectivity check failed (HTTP {error.code}).") from None
        try:
            detail = json.loads(error.read()).get("error", {})
            code = detail.get("code")
            error_type = detail.get("type")
        except (ValueError, AttributeError):
            code = None
            error_type = None
        if code in {
            "insufficient_quota", "organization_spend_limit_exceeded",
            "project_spend_limit_exceeded", "api_key_spend_limit_exceeded",
            "organization_usage_limit_exceeded",
        }:
            reason = f"{code}. Check API billing and limits for the project that issued your key."
        elif error_type == "insufficient_quota":
            reason = "insufficient_quota. Check API billing and limits for the project that issued your key."
        elif code in {"rate_limit_exceeded", "rate_limit_error", "slow_down"}:
            reason = f"{code}. Wait before retrying and check your model's request and token limits."
        else:
            reason = "The provider did not return a recognized quota or rate-limit code."
        raise SystemExit(f"LLM connectivity check failed (HTTP 429). {reason}") from None
    except OSError:
        raise SystemExit("LLM connectivity check failed. Check the endpoint and network connection.") from None
    print(reply.get("content"))


if __name__ == "__main__":
    _connectivity_check()
