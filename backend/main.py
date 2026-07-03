"""PolicyForge API — FastAPI app exposing the policy-to-code pipeline.

Run from the backend/ directory:
    uvicorn main:app --reload --port 8000
"""
from pathlib import Path

from dotenv import load_dotenv

# Load secrets BEFORE importing modules that read config at import time.
load_dotenv(Path(__file__).resolve().parent / ".env")

import base64  # noqa: E402
import json  # noqa: E402
from dataclasses import dataclass  # noqa: E402
from typing import List, Optional  # noqa: E402

import fitz  # PyMuPDF  # noqa: E402
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

import claimgen  # noqa: E402
import config  # noqa: E402
import differ  # noqa: E402
import extractor  # noqa: E402
import generator  # noqa: E402
import llm  # noqa: E402
import ocr  # noqa: E402
from interpreter import evaluate  # noqa: E402
from schemas import Claim, PolicyIR, Rule, Verdict  # noqa: E402

SAMPLE_DIR = Path(__file__).resolve().parent / "sample_data"
EXAMPLES_DIR = SAMPLE_DIR / "examples"

app = FastAPI(title="PolicyForge API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    # Allow the Next.js dev server on any local port (3000, 3001, ...).
    # Tighten this to specific origins for any non-local deployment.
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_methods=["*"],
    allow_headers=["*"],
)


# ----------------------------- request models ------------------------------
class ExtractTextReq(BaseModel):
    text: str


class GenerateReq(BaseModel):
    ir: PolicyIR


class RunReq(BaseModel):
    rule: Rule
    claims: List[Claim]


class SampleClaimsReq(BaseModel):
    rule: Rule


class DiffReq(BaseModel):
    ir_v1: PolicyIR
    policy_v2_text: str
    claims: List[Claim]


# ------------------------------- helpers -----------------------------------
def _guard_llm(fn, *args, **kwargs):
    """Run an LLM-backed call, mapping common failures to clean HTTP errors."""
    try:
        return fn(*args, **kwargs)
    except RuntimeError as exc:  # missing API key
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:  # parse / validation / upstream error
        raise HTTPException(status_code=502, detail=f"Model call failed: {exc}")


def _image_to_data_url(data: bytes, mime: str = "image/png") -> str:
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


@dataclass
class LLMConfig:
    """The LLM connection the web app asked for on this request. Any field left
    unset falls back to the .env defaults (a Groq key, if configured there)."""
    key: Optional[str]
    kind: str
    base_url: Optional[str]
    text_model: Optional[str]
    vision_model: Optional[str]


def get_llm_config(
    x_llm_key: Optional[str] = Header(default=None),
    x_llm_kind: Optional[str] = Header(default=None),
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_text_model: Optional[str] = Header(default=None),
    x_llm_vision_model: Optional[str] = Header(default=None),
) -> LLMConfig:
    kind = x_llm_kind if x_llm_kind == llm.ANTHROPIC else llm.OPENAI_COMPATIBLE
    return LLMConfig(
        key=x_llm_key, kind=kind, base_url=x_llm_base_url,
        text_model=x_llm_text_model, vision_model=x_llm_vision_model,
    )


def _ocr_image(data: bytes, mime: str, method: str, cfg: LLMConfig) -> tuple[str, str]:
    """Return (ocr_text, method_used). 'classic' uses RapidOCR (computer vision);
    'vision' uses the multimodal model. Falls back to vision if classic is absent."""
    if method == "classic" and ocr.classic_available():
        return ocr.classic_ocr(data), "classic"
    text = _guard_llm(
        ocr.lmm_ocr, _image_to_data_url(data, mime),
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.vision_model, kind=cfg.kind,
    )
    return text, "vision"


# ------------------------------- endpoints ---------------------------------
@app.get("/")
def root():
    return {"service": "PolicyForge", "docs": "/docs"}


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "has_api_key": config.has_api_key(),
        "text_model": config.TEXT_MODEL,
        "vision_model": config.VISION_MODEL,
        "classic_ocr": ocr.classic_available(),
    }


@app.get("/api/models")
def models(cfg: LLMConfig = Depends(get_llm_config)):
    result = _guard_llm(llm.list_models, kind=cfg.kind, api_key=cfg.key, base_url=cfg.base_url)
    return {"models": result}


@app.get("/api/validate-key")
def validate_key(cfg: LLMConfig = Depends(get_llm_config)):
    """Confirm a key actually works and return its available models in one
    round trip, so the UI can show '✓ key set' and fill a model dropdown."""
    if not cfg.key and not (cfg.kind == llm.OPENAI_COMPATIBLE and config.has_api_key()):
        raise HTTPException(status_code=400, detail="No API key provided.")
    result = _guard_llm(llm.list_models, kind=cfg.kind, api_key=cfg.key, base_url=cfg.base_url)
    return {"valid": True, "models": result}


@app.get("/api/samples")
def samples():
    v1 = (SAMPLE_DIR / "policy_v1.txt").read_text(encoding="utf-8")
    v2 = (SAMPLE_DIR / "policy_v2.txt").read_text(encoding="utf-8")
    claims = json.loads((SAMPLE_DIR / "claims.json").read_text(encoding="utf-8"))
    return {"policy_v1": v1, "policy_v2": v2, "claims": claims,
            "has_scan": (SAMPLE_DIR / "policy_scan.png").exists()}


@app.get("/api/examples")
def examples():
    """Library of example policies (each with a v1, an updated v2, and sample claims)."""
    path = EXAMPLES_DIR / "examples.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="No examples. Run scripts/build_examples.py")
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/api/examples/{example_id}/pdf")
def example_pdf(example_id: str, version: str = "v1"):
    """Serve an example policy as a PDF for the 'view policy' links."""
    if version not in ("v1", "v2") or not example_id.isalnum():
        raise HTTPException(status_code=400, detail="Bad example id or version.")
    path = EXAMPLES_DIR / f"{example_id}_{version}.pdf"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Example PDF not found.")
    return FileResponse(path, media_type="application/pdf", filename=f"{example_id}_{version}.pdf")


@app.get("/api/scan-image")
def scan_image():
    """Serve the bundled scanned-policy image so the UI can show what the vision model read."""
    path = SAMPLE_DIR / "policy_scan.png"
    if not path.exists():
        raise HTTPException(status_code=404, detail="No scan image. Run scripts/make_sample_image.py")
    return FileResponse(path, media_type="image/png")


@app.post("/api/extract")
def extract_text(req: ExtractTextReq, cfg: LLMConfig = Depends(get_llm_config)):
    ir = _guard_llm(
        extractor.extract_from_text, req.text,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )
    return {"ir": ir, "raw_text": req.text}


@app.post("/api/extract-file")
async def extract_file(
    file: UploadFile = File(...),
    method: str = "vision",
    cfg: LLMConfig = Depends(get_llm_config),
):
    data = await file.read()
    name = (file.filename or "").lower()
    if name.endswith(".pdf") or (file.content_type or "") == "application/pdf":
        with fitz.open(stream=data, filetype="pdf") as doc:
            text = "\n".join(page.get_text() for page in doc)
        ir = _guard_llm(
            extractor.extract_from_text, text,
            api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
        )
        return {"ir": ir, "raw_text": text, "ocr_text": "", "ocr_method": "pdf-text"}
    # Image -> OCR (visible) -> structure
    ocr_text, used = _ocr_image(data, file.content_type or "image/png", method, cfg)
    ir = _guard_llm(
        extractor.extract_from_text, ocr_text,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )
    return {"ir": ir, "raw_text": ocr_text, "ocr_text": ocr_text, "ocr_method": used}


@app.post("/api/extract-sample-scan")
def extract_sample_scan(method: str = "vision", cfg: LLMConfig = Depends(get_llm_config)):
    """Read the bundled scanned policy in two visible steps: OCR the image to text
    (classic engine or multimodal model), then structure that text."""
    path = SAMPLE_DIR / "policy_scan.png"
    if not path.exists():
        raise HTTPException(status_code=404, detail="No bundled scan. Run scripts/make_sample_image.py")
    if method == "classic" and not ocr.classic_available():
        raise HTTPException(status_code=400, detail="Classic OCR engine is not installed.")
    ocr_text, used = _ocr_image(path.read_bytes(), "image/png", method, cfg)
    ir = _guard_llm(
        extractor.extract_from_text, ocr_text,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )
    return {"ir": ir, "raw_text": ocr_text, "ocr_text": ocr_text, "ocr_method": used}


@app.post("/api/generate")
def generate(req: GenerateReq, cfg: LLMConfig = Depends(get_llm_config)):
    rule = _guard_llm(
        generator.generate_rule, req.ir,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )
    return {"rule": rule}


@app.post("/api/run")
def run(req: RunReq) -> dict:
    verdicts: List[Verdict] = [evaluate(req.rule, c) for c in req.claims]
    return {"verdicts": verdicts}


@app.post("/api/sample-claims")
def sample_claims(req: SampleClaimsReq) -> dict:
    """Synthesize illustrative claims from a rule (used for uploaded policies)."""
    return {"claims": claimgen.sample_claims(req.rule)}


@app.post("/api/diff")
def diff(req: DiffReq, cfg: LLMConfig = Depends(get_llm_config)):
    ir_v2 = _guard_llm(
        extractor.extract_from_text, req.policy_v2_text,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )
    changes = differ.structural_diff(req.ir_v1, ir_v2)
    summary = _guard_llm(
        differ.summarize_changes, ir_v2, changes,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )

    rule_v1 = generator.to_executable_rule(req.ir_v1)
    rule_v2_exec = generator.to_executable_rule(ir_v2)
    rule_v2 = _guard_llm(  # with display code
        generator.generate_rule, ir_v2,
        api_key=cfg.key, base_url=cfg.base_url, model=cfg.text_model, kind=cfg.kind,
    )

    comparisons = []
    for claim in req.claims:
        before = evaluate(rule_v1, claim)
        after = evaluate(rule_v2_exec, claim)
        comparisons.append({
            "claim_id": claim.claim_id,
            "before": before.decision,
            "before_reason": before.reason,
            "after": after.decision,
            "after_reason": after.reason,
            "flipped": before.decision != after.decision,
        })

    return {"ir_v2": ir_v2, "rule_v2": rule_v2, "changes": changes,
            "summary": summary, "comparisons": comparisons}
