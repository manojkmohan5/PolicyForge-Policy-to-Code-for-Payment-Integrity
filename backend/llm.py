"""Provider-agnostic entry point used by the rest of the app.

There are exactly two wire protocols in play:
  - "anthropic"         -> anthropic_client.py (native Claude Messages API)
  - "openai_compatible" -> llm_client.py (Groq, OpenAI, OpenRouter, Together,
                            local servers, or any other OpenAI-shaped endpoint)

extractor.py / generator.py / differ.py / ocr.py call the functions here and
never need to know which protocol is actually in use.
"""
from __future__ import annotations

from typing import Optional

import anthropic_client
import llm_client

ANTHROPIC = "anthropic"
OPENAI_COMPATIBLE = "openai_compatible"


def complete_json(
    system: str,
    user: str,
    *,
    kind: str = OPENAI_COMPATIBLE,
    model: str | None = None,
    image_data_url: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict:
    mod = anthropic_client if kind == ANTHROPIC else llm_client
    return mod.complete_json(
        system, user, model=model, image_data_url=image_data_url, api_key=api_key, base_url=base_url
    )


def complete_text(
    system: str,
    user: str,
    *,
    kind: str = OPENAI_COMPATIBLE,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    mod = anthropic_client if kind == ANTHROPIC else llm_client
    return mod.complete_text(system, user, model=model, api_key=api_key, base_url=base_url)


def complete_vision_text(
    prompt: str,
    image_data_url: str,
    *,
    kind: str = OPENAI_COMPATIBLE,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> str:
    mod = anthropic_client if kind == ANTHROPIC else llm_client
    return mod.complete_vision_text(prompt, image_data_url, model=model, api_key=api_key, base_url=base_url)


def list_models(
    kind: str = OPENAI_COMPATIBLE, api_key: Optional[str] = None, base_url: Optional[str] = None
) -> list[str]:
    mod = anthropic_client if kind == ANTHROPIC else llm_client
    return mod.list_models(api_key=api_key, base_url=base_url)
