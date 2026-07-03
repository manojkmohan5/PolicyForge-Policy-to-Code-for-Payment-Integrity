// Typed client for the PolicyForge FastAPI backend.

export type DecisionLabels = Record<string, string>;

export interface Criterion {
  description: string;
  field: string;
  op: string;
  value: unknown;
  citation: string;
}

export interface EligibilityBranch {
  label: string;
  selector: Criterion[];
  requirements: Criterion[];
}

export interface ClaimField {
  name: string;
  description: string;
  type: string;
}

export interface PolicyIR {
  policy_id: string;
  title: string;
  content_type: string;
  summary: string;
  applicable_codes: string[];
  code_field: string;
  code_citation: string;
  branches: EligibilityBranch[];
  general_exclusions: Criterion[];
  claim_fields: ClaimField[];
  decision_labels: DecisionLabels;
  source_excerpt: string;
}

export interface Rule {
  rule_id: string;
  content_type: string;
  applicable_codes: string[];
  code_field: string;
  branches: EligibilityBranch[];
  general_exclusions: Criterion[];
  claim_fields: ClaimField[];
  decision_labels: DecisionLabels;
  default_decision: string;
  python_code: string;
  notes: string;
}

export interface Claim {
  claim_id: string;
  attributes: Record<string, unknown>;
  note?: string;
}

export interface Verdict {
  claim_id: string;
  decision: string;
  reason: string;
  matched_branch?: string | null;
  failed_criteria: string[];
  citations: string[];
}

export interface Change {
  type: string;
  branch?: string;
  field?: string;
  before: unknown;
  after: unknown;
  description: string;
}

export interface Comparison {
  claim_id: string;
  before: string;
  before_reason: string;
  after: string;
  after_reason: string;
  flipped: boolean;
}

export interface DiffResult {
  ir_v2: PolicyIR;
  rule_v2: Rule;
  changes: Change[];
  summary: string;
  comparisons: Comparison[];
}

export interface Health {
  status: string;
  has_api_key: boolean;
  text_model: string;
  vision_model: string;
  classic_ocr: boolean;
}

export interface ExtractResult {
  ir: PolicyIR;
  raw_text: string;
  ocr_text?: string;
  ocr_method?: string;
}

export interface Samples {
  policy_v1: string;
  policy_v2: string;
  claims: Claim[];
  has_scan: boolean;
}

export interface Example {
  id: string;
  title: string;
  category: string;
  content_type: string;
  description: string;
  has_scan: boolean;
  v1_text: string;
  v2_text: string;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// "anthropic" is Claude's native API (different wire protocol). Every other
// provider (Groq, OpenAI, OpenRouter, Together, local servers, ...) speaks the
// same OpenAI-compatible protocol, so they all share "openai_compatible".
export type LlmKind = "anthropic" | "openai_compatible";

export interface LlmConfig {
  key: string;
  kind: LlmKind;
  baseUrl?: string;
  textModel?: string;
  visionModel?: string;
}

// LLM connection entered in the app. Sent to the local backend per request;
// the backend falls back to its .env key when no key is set here.
let llmConfig: LlmConfig = { key: "", kind: "openai_compatible" };

export function setLlmConfig(cfg: LlmConfig) {
  llmConfig = cfg;
}

function authHeaders(base: Record<string, string> = {}): Record<string, string> {
  const headers: Record<string, string> = { ...base, "x-llm-kind": llmConfig.kind };
  if (llmConfig.key) headers["x-llm-key"] = llmConfig.key;
  if (llmConfig.baseUrl) headers["x-llm-base-url"] = llmConfig.baseUrl;
  if (llmConfig.textModel) headers["x-llm-text-model"] = llmConfig.textModel;
  if (llmConfig.visionModel) headers["x-llm-vision-model"] = llmConfig.visionModel;
  return headers;
}

async function getJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { headers: authHeaders() });
  if (!res.ok) throw new Error(res.statusText);
  return (await res.json()) as T;
}

async function readError(res: Response): Promise<string> {
  let detail = res.statusText;
  try {
    const data = await res.json();
    if (data?.detail) detail = data.detail;
  } catch {
    /* keep statusText */
  }
  return detail;
}

async function postJSON<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await readError(res));
  return (await res.json()) as T;
}

async function postForm<T>(path: string, form: FormData): Promise<T> {
  // Do not set Content-Type; the browser adds the multipart boundary.
  const res = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: authHeaders(),
    body: form,
  });
  if (!res.ok) throw new Error(await readError(res));
  return (await res.json()) as T;
}

export function examplePdfUrl(id: string, version: "v1" | "v2"): string {
  return `${API_URL}/api/examples/${id}/pdf?version=${version}`;
}

export const scanImageUrl = `${API_URL}/api/scan-image`;

export const api = {
  health: () => getJSON<Health>("/api/health"),
  validateKey: () => getJSON<{ valid: boolean; models: string[] }>("/api/validate-key"),
  samples: () => getJSON<Samples>("/api/samples"),
  examples: () => getJSON<{ examples: Example[] }>("/api/examples"),
  extract: (text: string) => postJSON<ExtractResult>("/api/extract", { text }),
  extractScan: (method: "vision" | "classic") =>
    postJSON<ExtractResult>(`/api/extract-sample-scan?method=${method}`, {}),
  extractFile: (file: File, method: "vision" | "classic" = "vision") => {
    const form = new FormData();
    form.append("file", file);
    return postForm<ExtractResult>(`/api/extract-file?method=${method}`, form);
  },
  sampleClaims: (rule: Rule) =>
    postJSON<{ claims: Claim[] }>("/api/sample-claims", { rule }),
  generate: (ir: PolicyIR) => postJSON<{ rule: Rule }>("/api/generate", { ir }),
  run: (rule: Rule, claims: Claim[]) =>
    postJSON<{ verdicts: Verdict[] }>("/api/run", { rule, claims }),
  diff: (irV1: PolicyIR, policyV2Text: string, claims: Claim[]) =>
    postJSON<DiffResult>("/api/diff", {
      ir_v1: irV1,
      policy_v2_text: policyV2Text,
      claims,
    }),
};
