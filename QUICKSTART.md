# PolicyForge — Quick Start (2 minutes)

Transform healthcare policies into executable rules.

## 1. Clone & Install

```bash
git clone <repo-url>
cd PolicyForge

# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

# Frontend
cd ../frontend
npm install
```

## 2. Get an LLM API Key (Free)

Pick one:
- **Groq** (recommended, free): https://console.groq.com → copy key
- **OpenAI**: https://platform.openai.com/api-keys → copy key
- **Anthropic (Claude)**: https://console.anthropic.com/settings/keys → copy key

## 3. Run Locally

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

## 4. Use the App

1. **Top panel:** Select your LLM provider, paste your API key, click "Save key"
2. **Choose a document:** Pick "Screening Colonoscopy" example or upload your own
3. **Read** → "Read the document" (extracts policy logic with citations)
4. **Generate** → "Create the rule" (generates DSL + Python code)
5. **Test** → "Check the sample records" (runs rule on synthetic claims)
6. **Compare** → Upload a new version to see what changed

## 5. Run Tests

```bash
cd backend
pytest -v
# Expected: 16 tests pass
```

---

## Multi-LLM Support

**Groq (Default):** Free, fast
```
Provider: Groq
Key: gsk_...
```

**OpenAI:** Excellent quality
```
Provider: OpenAI
Key: sk-...
Base URL: https://api.openai.com/v1
```

**Anthropic (Claude):** Native support
```
Provider: Anthropic
Key: sk-ant-...
```

**Custom:** Any OpenAI-compatible endpoint
```
Provider: Custom
Base URL: https://api.your-server.com/v1
Key: your_key
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| "Backend not responding" | Check `uvicorn` is running on port 8000 |
| "No API key provided" | Paste key in top panel, click "Save key" |
| "Model call failed: 401" | Your API key is invalid; check your provider's dashboard |
| "Vision/OCR not working" | Ensure your provider/model supports vision (all do: Groq, OpenAI, Anthropic) |

---

## What It Does

1. **Extracts** policy logic from text/PDF/scanned images → structured JSON with citations
2. **Generates** executable rules (DSL) + human-readable Python code
3. **Tests** rules on synthetic claims → PAY/DENY/REVIEW decisions
4. **Compares** policy v1 vs v2 → shows what changed + which claims flip

No hallucination. No guessing. Deterministic execution. Auditable.

---

## Key Features

✓ Multi-provider LLM support (Groq, OpenAI, Anthropic, custom)  
✓ Vision + OCR (read scanned policy images)  
✓ Structured extraction with citations  
✓ Executable rule generation (JSON DSL)  
✓ Deterministic claim evaluation (pure Python, no AI at runtime)  
✓ Policy-change detection (diff)  
✓ WCAG 2.1 AA accessible  
✓ Full type safety (Python + TypeScript)  

---

## Documentation

- **README.md** — Full guide (setup, API, deployment)
- **AUDIT_REPORT.md** — Production readiness (9.5/10)
- **This file** — Quick start (2 minutes)

---

## Next Steps

1. ✅ Run locally (you're here)
2. Test with different policies (examples provided)
3. Read [README.md](README.md) for API docs + deployment
4. Read [AUDIT_REPORT.md](AUDIT_REPORT.md) for production readiness

---

**Built with:** Next.js, FastAPI, Groq/OpenAI/Anthropic, Tailwind CSS  
**Accessibility:** WCAG 2.1 Level AA  
**Status:** Production-ready ✓
