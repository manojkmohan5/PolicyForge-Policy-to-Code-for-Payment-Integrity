"""Native Anthropic (Claude) client.

Anthropic's API is NOT OpenAI-compatible — different endpoint, different
request/response shape (a top-level `system` field instead of a system message,
`max_tokens` is required, no `response_format` for JSON mode, image blocks use
their own shape). So a pasted Anthropic key can't go through llm_client.py's
OpenAI-shaped wrapper; it needs this separate, real implementation of the same
four functions (complete_json, complete_text, complete_vision_text, list_models)
so the rest of the app can treat every provider identically via llm.py.
"""
from __future__ import annotations

import base64
from typing import Optional

import anthropic

from llm_client import _extract_json  # shared tolerant JSON parser (fences/prose)

_clients: dict[str, anthropic.Anthropic] = {}
MAX_TOKENS = 4096


def get_client(api_key: Optional[str]) -> anthropic.Anthropic:
    key = (api_key or "").strip()
    if not key:
        raise RuntimeError("No Anthropic API key provided. Enter one in the app.")
    if key not in _clients:
        _clients[key] = anthropic.Anthropic(api_key=key)
    return _clients[key]


def _text_of(message: anthropic.types.Message) -> str:
    return "".join(b.text for b in message.content if b.type == "text").strip()


def _data_url_to_block(image_data_url: str) -> dict:
    """Convert a `data:<mime>;base64,<data>` URL into an Anthropic image block."""
    header, _, data = image_data_url.partition(",")
    media_type = header.split(":", 1)[1].split(";", 1)[0] if ":" in header else "image/png"
    return {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": data}}


def complete_json(
    system: str,
    user: str,
    *,
    model: str | None = None,
    image_data_url: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,  # accepted for interface parity; Anthropic's endpoint is fixed
) -> dict:
    client = get_client(api_key)
    content: object
    if image_data_url:
        content = [{"type": "text", "text": user}, _data_url_to_block(image_data_url)]
    else:
        content = user
    resp = client.messages.create(
        model=model or "claude-sonnet-5",
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": content}],
        temperature=0,
    )
    return _extract_json(_text_of(resp))


def complete_text(
    system: str,
    user: str,
    *,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    client = get_client(api_key)
    resp = client.messages.create(
        model=model or "claude-sonnet-5",
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user}],
        temperature=0,
    )
    return _text_of(resp)


def complete_vision_text(
    prompt: str,
    image_data_url: str,
    *,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    client = get_client(api_key)
    resp = client.messages.create(
        model=model or "claude-sonnet-5",
        max_tokens=MAX_TOKENS,
        messages=[{
            "role": "user",
            "content": [{"type": "text", "text": prompt}, _data_url_to_block(image_data_url)],
        }],
        temperature=0,
    )
    return _text_of(resp)


# Fallback list used only if the live Models API call fails (e.g. older account
# tier or transient error) — kept short and current as of this build.
_KNOWN_MODELS = ["claude-opus-4-8", "claude-sonnet-5", "claude-haiku-4-5-20251001", "claude-fable-5"]


def list_models(api_key: Optional[str] = None, base_url: Optional[str] = None) -> list[str]:
    client = get_client(api_key)
    try:
        return sorted({m.id for m in client.models.list()})
    except (anthropic.NotFoundError, anthropic.PermissionDeniedError):
        # The account/plan genuinely can't list models — fall back to a known-good
        # list. Anything else (bad key, rate limit, network error, ...) must
        # propagate so callers like /api/validate-key correctly report failure.
        return _KNOWN_MODELS
