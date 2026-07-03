"""Central configuration. All values are overridable via environment variables
(loaded from backend/.env by main.py)."""
import os

GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Text model for extraction / code generation / diffing.
TEXT_MODEL = os.getenv("GROQ_TEXT_MODEL", "llama-3.3-70b-versatile")

# Multimodal model for reading scanned/image policies (OCR + comprehension).
VISION_MODEL = os.getenv("GROQ_VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")

TEMPERATURE = float(os.getenv("GROQ_TEMPERATURE", "0"))


def has_api_key() -> bool:
    return bool(GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here")
