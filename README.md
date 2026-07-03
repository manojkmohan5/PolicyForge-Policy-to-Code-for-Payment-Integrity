# PolicyForge: Policy-to-Code for Payment Integrity

Transform written healthcare coverage policies into executable claim-evaluation rules. PolicyForge automates policy extraction, rule generation, and policy-change detection for payment integrity workflows.

## Overview

PolicyForge demonstrates the convergence of **clinical NLP** and **content management** by building an LLM-powered policy-to-code pipeline:

1. **Ingest** — Accept policies as text, PDF, or scanned images
2. **Extract** — OCR/vision + NLP to derive structured coverage logic with citations
3. **Generate** — Auto-create a declarative JSON rule (DSL) + Python code
4. **Prove** — Run the rule on synthetic claims; deterministic execution (no AI at runtime)
5. **Diff** — Detect policy changes and show which claims flip PAY ↔ DENY

**Why it matters:** Cotiviti's core business is Payment Accuracy. Their *Payment Policy Management* product converts payer policies into operational rules; PolicyForge is an LLM-accelerated POC of that workflow, with policy-change monitoring and expert review. Unlike text-only summaries, PolicyForge outputs an **executable, testable artifact**.

**Multi-provider LLM support:** Use Groq, OpenAI, Anthropic, or any OpenAI-compatible endpoint. Paste your API key in the app — no restart needed.

---

## Features

- **Vision + OCR:** Read scanned policy images via multimodal LLM or classic OCR
- **Structured extraction:** Policy IR (intermediate representation) with per-field citations to source text
- **Executable rules:** Generated JSON DSL + human-readable Python (display-only, not executed)
- **Deterministic proving:** Pure-Python rule interpreter; all decisions are auditable
- **Policy-change detection:** Compare v1 → v2 policies; summarize changes and identify flipped claims
- **WCAG 2.1 AA accessible:** High-contrast theme, keyboard navigation, semantic HTML, proper ARIA
- **Multi-LLM:** Groq, OpenAI, Anthropic, OpenRouter, local servers, or custom endpoints

---

## Technology Stack

**Frontend:**
- Next.js 16+ (App Router, TypeScript)
- Tailwind CSS
- React hooks (SSR-safe)

**Backend:**
- Python 3.13 + FastAPI
- Uvicorn ASGI server
- OpenAI SDK (for OpenAI-compatible endpoints: Groq, OpenRouter, custom)
- Anthropic SDK (native Claude support)
- PyMuPDF (PDF text extraction)
- Pydantic (data validation)

**Testing:**
- pytest (16 tests, interpreter + policy logic)

---

## Quick Start

### Prerequisites

- Python 3.13+
- Node.js 18+
- Git
- An LLM API key (free tier acceptable):
  - **Groq:** https://console.groq.com (free)
  - **OpenAI:** https://platform.openai.com/api-keys
  - **Anthropic:** https://console.anthropic.com/settings/keys

### Clone & Setup

```bash
git clone <repo-url>
cd PolicyForge

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Copy the example config and add your API key
cp .env.example .env
# Edit .env and paste your LLM API key (or leave empty to enter in the app)

# Frontend setup
cd ../frontend
npm install
```

### Run Locally

**Terminal 1: Backend**
```bash
cd backend
source venv/bin/activate
python -m uvicorn main:app --port 8000 --reload
```

**Terminal 2: Frontend**
```bash
cd frontend
npm run dev
```

Open **http://localhost:3000** in your browser.

---

## Using the App

1. **Set LLM key:** Top panel has a provider dropdown (Groq/OpenAI/Anthropic/Custom). Paste your API key and click "Save key". The app lists available models; select one for text and one for vision.

2. **Choose a document:** Pick a pre-loaded example (screening colonoscopy policy) or upload your own (PDF or image).

3. **Read:** Click "Read the document" → the LLM extracts coverage logic into a structured Policy IR with citations.

4. **Generate rule:** Click "Create the rule" → the LLM emits a JSON DSL + Python code. The Python is display-only; the JSON drives the deterministic interpreter.

5. **Test on claims:** Click "Check the sample records" → the app generates synthetic claims and evaluates them using the rule. Each verdict shows the decision, reason, and source citation.

6. **Compare versions:** Upload an updated policy document. Click "Compare to the updated version" → the app shows what changed and which claims now flip PAY ↔ DENY.

---

## API Endpoints

All endpoints accept per-request LLM config via HTTP headers (overriding `.env` defaults):
- `x-llm-kind`: `"openai_compatible"` or `"anthropic"` (defaults to `openai_compatible`)
- `x-llm-key`: API key (string)
- `x-llm-base-url`: Base URL for OpenAI-compatible endpoints (e.g., `https://api.openai.com/v1`)
- `x-llm-text-model`: Model ID for text (e.g., `llama-3.3-70b-versatile`)
- `x-llm-vision-model`: Model ID for vision/OCR (e.g., `gpt-4o-mini`)

### Health & Config

- **`GET /api/health`** — Server status, fallback models, OCR method availability
- **`GET /api/validate-key`** — Verify LLM key; returns available models
- **`GET /api/models`** — List models for the current LLM provider

### Examples & Samples

- **`GET /api/examples`** — List pre-loaded policy examples
- **`GET /api/examples/{id}/pdf`** — Download example as PDF (query param: `?version=v1` or `v2`)
- **`GET /api/samples`** — Sample policy v1/v2 text + synthetic claims
- **`GET /api/scan-image`** — Scanned image of the sample policy (for vision testing)

### Policy Extraction

- **`POST /api/extract`** — Extract policy from text (body: `{text: string}`)
- **`POST /api/extract-file`** — Extract from PDF/image file (multipart form, query: `?method=vision|classic`)
- **`POST /api/extract-sample-scan`** — Extract from the pre-loaded scanned image (query: `?method=vision|classic`)

Response: `{ir: PolicyIR, raw_text: string, ocr_text?: string, ocr_method?: string}`

### Rule Generation & Testing

- **`POST /api/generate`** — Generate rule + Python code from PolicyIR (body: `{ir: PolicyIR}`)

Response: `{rule: Rule}`

- **`POST /api/sample-claims`** — Generate synthetic claims for a rule (body: `{rule: Rule}`)

Response: `{claims: Claim[]}`

- **`POST /api/run`** — Evaluate claims against a rule (body: `{rule: Rule, claims: Claim[]}`)

Response: `{verdicts: Verdict[]}`

### Policy Comparison

- **`POST /api/diff`** — Compare two policies (body: `{ir_v1: PolicyIR, policy_v2_text: string, claims: Claim[]}`)

Response: `{ir_v2: PolicyIR, rule_v2: Rule, changes: Change[], summary: string, comparisons: Comparison[]}`

---

## Data Structures (TypeScript / Pydantic)

### PolicyIR (Intermediate Representation)
```typescript
{
  policy_id: string;
  title: string;
  content_type: "coverage_policy" | "coding_policy" | "clinical_guideline" | "payer_provider_contract";
  summary: string;
  applicable_codes: string[]; // CPT, ICD-10, etc.
  code_field: string; // which field in claims holds the code
  code_citation: string; // source: "line X of policy"
  branches: EligibilityBranch[];
  general_exclusions: Criterion[];
  claim_fields: ClaimField[];
  decision_labels: Record<string, string>; // "PAY" -> "Approved", etc.
  source_excerpt: string; // key quote from policy
}
```

### Criterion (Coverage Logic)
```typescript
{
  description: string; // "Age ≥ 45 and < 76"
  field: string; // "member_age"
  op: ">" | ">=" | "<" | "<=" | "==" | "in" | ...
  value: unknown; // 45, ["CPT45378", "G0121"], etc.
  citation: string; // source: "line Y"
}
```

### Rule (Executable DSL)
```typescript
{
  rule_id: string;
  content_type: string;
  applicable_codes: string[];
  code_field: string;
  branches: EligibilityBranch[];
  general_exclusions: Criterion[];
  claim_fields: ClaimField[];
  decision_labels: Record<string, string>;
  default_decision: string; // "DENY" if no branch matches
  python_code: string; // generated code (display-only)
  notes: string;
}
```

### Verdict (Rule Output)
```typescript
{
  claim_id: string;
  decision: "PAY" | "DENY" | "REVIEW";
  reason: string;
  matched_branch?: string;
  failed_criteria: string[];
  citations: string[];
}
```

---

## Project Structure

```
PolicyForge/
├── README.md                      # This file
├── .gitignore
│
├── backend/
│   ├── main.py                    # FastAPI app + endpoints
│   ├── config.py                  # Environment variables + defaults
│   ├── schemas.py                 # Pydantic models (PolicyIR, Rule, etc.)
│   ├── llm.py                     # Provider dispatcher (Anthropic vs OpenAI-compatible)
│   ├── llm_client.py              # OpenAI-compatible client (Groq, OpenAI, OpenRouter, ...)
│   ├── anthropic_client.py        # Native Anthropic (Claude) client
│   ├── extractor.py               # Policy → PolicyIR extraction
│   ├── generator.py               # PolicyIR → Rule generation
│   ├── interpreter.py             # Rule evaluation (pure Python, deterministic)
│   ├── differ.py                  # Policy v1 → v2 comparison + change summary
│   ├── ocr.py                     # LMM-based OCR (vision model text extraction)
│   ├── sample_data/
│   │   ├── colonoscopy_v1.txt     # Example policy (original)
│   │   ├── colonoscopy_v2.txt     # Example policy (updated)
│   │   ├── colonoscopy_scan.png   # Scanned image for vision testing
│   │   └── claims.json            # Synthetic claims for testing
│   ├── requirements.txt            # Python dependencies
│   ├── .env.example                # Environment template
│   ├── pytest.ini                  # Test config
│   └── test_*.py                   # Unit tests (interpreter, policy logic)
│
├── frontend/
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.ts
│   ├── tailwind.config.ts
│   ├── .eslintrc.json
│   ├── .env.local (user-created)   # Paste NEXT_PUBLIC_API_URL=http://localhost:8000
│   ├── app/
│   │   ├── layout.tsx              # Root layout
│   │   ├── page.tsx                # Main app (all 5 steps)
│   │   ├── globals.css             # WCAG 2.1 AA styling
│   │   └── components/
│   │       ├── ApiKeyPanel.tsx     # Multi-provider LLM key + model selector
│   │       ├── Hero.tsx            # Landing section
│   │       ├── TopBar.tsx          # Header
│   │       ├── FeatureStrip.tsx    # Feature highlights
│   │       ├── ExampleGallery.tsx  # Example policies
│   │       ├── ClaimsTable.tsx     # Verdict results table
│   │       └── DiffTable.tsx       # Policy comparison results
│   └── lib/
│       ├── api.ts                  # Typed API client + LLM config
│       └── useReducedMotion.ts     # SSR-safe motion preference hook
│
├── docs/
│   └── architecture.png            # Pipeline diagram (for report + deck)
│
└── deliverables/ (generated)
    ├── Report.docx                 # 2-page APA report + bibliography
    ├── Presentation.pptx           # 10-slide accessible deck
    ├── video_script.md             # Narration + demo walkthrough
    └── demo.mp4                    # User-recorded video
```

---

## Testing

Run backend tests (no API key needed; tests use mock data):

```bash
cd backend
pytest -v
```

Expected: 16 tests pass, verifying interpreter, policy extraction, rule generation, and diff logic.

Frontend: `npm run lint && npm run build` (type-checking + linting).

---

## Accessibility (WCAG 2.1 Level AA)

✓ High-contrast light theme (4.5:1 minimum contrast)  
✓ Semantic HTML (`<header>`, `<nav>`, `<main>`, `<button>`)  
✓ Every input has a `<label>` or `aria-label`  
✓ Visible focus indicators (violet outline, 3px)  
✓ Decisions shown as icon + text + color (never color alone)  
✓ Keyboard-only navigation (no mouse required)  
✓ `lang="en"` on `<html>`  
✓ No flashing content (> 3 per second)  
✓ Form error messages identify the field  
✓ Alt text on images and diagrams  
✓ Respects `prefers-reduced-motion` (disables animations)

---

## Environment Variables

### Backend (`.env`)

```bash
# LLM defaults (optional; users can override in the app per request)
GROQ_API_KEY=your_groq_key_here          # Groq API key (free tier: https://console.groq.com)
GROQ_BASE_URL=https://api.groq.com/openai/v1
TEXT_MODEL=llama-3.3-70b-versatile        # Model for text/codegen
VISION_MODEL=meta-llama/llama-4-scout-17b-16e-instruct  # Model for vision/OCR
TEMPERATURE=0

# Optional: Anthropic defaults (if using Claude)
# ANTHROPIC_API_KEY=your_anthropic_key

# FastAPI
CORS_ORIGINS=["http://localhost:3000","http://localhost:3001"]
```

### Frontend (`.env.local`)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Deployment

### Backend (Python/FastAPI)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

For production: use a process manager (systemd, supervisor, or PM2) and a reverse proxy (nginx, Apache).

### Frontend (Next.js)

```bash
cd frontend
npm install
npm run build
npm start
```

Or deploy to Vercel: `vercel deploy`.

---

## Multi-LLM Support

**Groq (Default, Free):**
- Key: https://console.groq.com
- Base URL: `https://api.groq.com/openai/v1`
- Text model: `llama-3.3-70b-versatile`
- Vision: `meta-llama/llama-4-scout-17b-16e-instruct`

**OpenAI:**
- Key: https://platform.openai.com/api-keys
- Base URL: `https://api.openai.com/v1`
- Text model: `gpt-4o-mini`
- Vision: `gpt-4o-mini`

**Anthropic (Claude):**
- Key: https://console.anthropic.com/settings/keys
- Provider kind: `anthropic`
- Model: `claude-sonnet-5` (or `claude-opus-4-8`, `claude-haiku-4-5-20251001`, `claude-fable-5`)

**Custom (e.g., OpenRouter, Together, local vLLM):**
- Provider kind: `openai_compatible`
- Base URL: Your endpoint (e.g., `https://api.together.ai/v1`, `http://localhost:8000/v1`)
- Paste any OpenAI-compatible key

---

## Troubleshooting

**"No API key provided"**
→ Open the app, set your LLM key in the top panel, and click "Save key".

**"Model call failed: 401"**
→ Your API key is invalid or expired. Check it at your provider's dashboard.

**"Backend not responding"**
→ Ensure `uvicorn` is running on port 8000: `python -m uvicorn main:app --port 8000`.

**"Frontend can't reach backend"**
→ Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `frontend/.env.local` (on localhost).

**Vision/OCR not working**
→ Ensure your provider/model supports vision (Groq, OpenAI, and Anthropic all do). Classic OCR (pytesseract) is optional.

---

## Performance Notes

- **Policy extraction:** ~5–15s (LLM call depends on policy length + provider latency)
- **Rule generation:** ~3–8s
- **Rule evaluation:** <100ms (deterministic Python, no LLM)
- **Image OCR:** ~5–10s (vision model call)

For large policies (>10k words), chunking or multi-step extraction may be needed (future enhancement).

---

## Contributing

This is a Cotiviti internship assessment project. Contributions via pull request are welcome for bug fixes, accessibility improvements, and documentation.

---

## License

Internal — Cotiviti assessment project.

---

## Contact & Submission

**For the Cotiviti internship:**
1. Push this repo to GitHub
2. Add `jesus.hurtado@cotiviti.com` as a collaborator
3. Email the same address with:
   - Subject: `INTERN - <Your Full Name> - <Your University>`
   - Body: Link to the repo + link to the recorded demo video

---

## Key Resources

- **Groq Console:** https://console.groq.com
- **OpenAI API:** https://platform.openai.com/api-keys
- **Anthropic Console:** https://console.anthropic.com/settings/keys
- **Next.js Docs:** https://nextjs.org/docs
- **FastAPI Docs:** https://fastapi.tiangolo.com
- **WCAG 2.1 AA Checklist:** https://www.w3.org/WAI/WCAG21/quickref/

---

**Built with:** Next.js, FastAPI, Groq/OpenAI/Anthropic, Tailwind CSS  
**Accessibility:** WCAG 2.1 Level AA  
**Last updated:** 2026-07-02
