"""Optical character recognition for scanned policies.

Two approaches are offered to illustrate the technology arc named in the topic
(OCR, Computer Vision, LMM):

  - classic : a traditional OCR engine (RapidOCR = ONNX text detection +
              recognition, i.e. computer vision). No LLM. Optional dependency.
  - vision  : a multimodal large model (LMM) transcribes the document.

Both return plain text, which the NLP/LLM step then structures into a rule.
"""
from __future__ import annotations

import io
from typing import Optional

import llm

_engine = None  # lazily-initialized RapidOCR engine


def classic_available() -> bool:
    try:
        import rapidocr_onnxruntime  # noqa: F401
        return True
    except Exception:
        return False


def classic_ocr(image_bytes: bytes) -> str:
    """Traditional computer-vision OCR (RapidOCR). No LLM involved."""
    global _engine
    import numpy as np
    from PIL import Image
    from rapidocr_onnxruntime import RapidOCR

    if _engine is None:
        _engine = RapidOCR()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    result, _ = _engine(np.array(image))
    if not result:
        return ""
    return "\n".join(line[1] for line in result)


_TRANSCRIBE_PROMPT = (
    "Transcribe ALL text in this scanned medical policy document exactly as written, "
    "preserving line breaks. Output only the transcribed text, nothing else."
)


def lmm_ocr(
    image_data_url: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    kind: str = llm.OPENAI_COMPATIBLE,
) -> str:
    """OCR via a multimodal model: the LMM reads the text off the image."""
    return llm.complete_vision_text(
        _TRANSCRIBE_PROMPT, image_data_url, api_key=api_key, base_url=base_url, model=model, kind=kind
    )
