"""Thin wrapper around any OpenAI-compatible LLM API.

This is not tied to one provider. Groq, OpenAI, OpenRouter, Together, Fireworks,
and most local servers (Ollama, LM Studio, vLLM) all expose an OpenAI-compatible
endpoint, so the official `openai` SDK works against any of them by pointing it
at a different `base_url`. The API key, base URL, and model can all be
overridden per request (typed into the web app); the backend falls back to the
.env defaults when a value isn't provided.
"""
from __future__ import annotations

import json
from typing import Optional

from openai import OpenAI

import config

_clients: dict[tuple[str, str], OpenAI] = {}
_PLACEHOLDER = "your_groq_api_key_here"


def _resolve(api_key: Optional[str], base_url: Optional[str]) -> tuple[str, str]:
    key = (api_key or "").strip() or config.GROQ_API_KEY
    url = (base_url or "").strip() or config.GROQ_BASE_URL
    return key, url


def get_client(api_key: Optional[str] = None, base_url: Optional[str] = None) -> OpenAI:
    key, url = _resolve(api_key, base_url)
    if not key or key == _PLACEHOLDER:
        raise RuntimeError(
            "No LLM API key provided. Enter an API key in the app (any OpenAI-compatible "
            "provider works), or set GROQ_API_KEY in backend/.env."
        )
    cache_key = (url, key)
    if cache_key not in _clients:
        _clients[cache_key] = OpenAI(base_url=url, api_key=key)
    return _clients[cache_key]


def _extract_json(text: str) -> dict:
    """Parse a JSON object from a model response, tolerating code fences or prose."""
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip().strip("`").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def complete_json(
    system: str,
    user: str,
    *,
    model: str | None = None,
    image_data_url: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict:
    """Call the model and return a parsed JSON object.

    If `image_data_url` is given, the vision model reads the image (OCR +
    comprehension in a single step) alongside the text instruction.
    """
    client = get_client(api_key, base_url)
    model = model or (config.VISION_MODEL if image_data_url else config.TEXT_MODEL)

    if image_data_url:
        user_content: object = [
            {"type": "text", "text": user},
            {"type": "image_url", "image_url": {"url": image_data_url}},
        ]
    else:
        user_content = user

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_content},
    ]

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=config.TEMPERATURE,
            response_format={"type": "json_object"},
        )
    except Exception:
        resp = client.chat.completions.create(
            model=model, messages=messages, temperature=config.TEMPERATURE
        )
    return _extract_json(resp.choices[0].message.content or "")


def complete_text(
    system: str,
    user: str,
    *,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    client = get_client(api_key, base_url)
    resp = client.chat.completions.create(
        model=model or config.TEXT_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=config.TEMPERATURE,
    )
    return (resp.choices[0].message.content or "").strip()


def complete_vision_text(
    prompt: str,
    image_data_url: str,
    *,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    """Send an image to the multimodal model and get back plain text (used for
    OCR-by-LMM: transcribing a scanned document)."""
    client = get_client(api_key, base_url)
    resp = client.chat.completions.create(
        model=model or config.VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_data_url}},
                ],
            }
        ],
        temperature=config.TEMPERATURE,
    )
    return (resp.choices[0].message.content or "").strip()


def list_models(api_key: Optional[str] = None, base_url: Optional[str] = None) -> list[str]:
    return sorted(m.id for m in get_client(api_key, base_url).models.list().data)
