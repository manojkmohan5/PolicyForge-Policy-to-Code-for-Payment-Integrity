"use client";

import { motion } from "framer-motion";
import { useEffect, useState } from "react";

import { EASE } from "@/lib/motion";
import { useReducedMotion } from "@/lib/useReducedMotion";
import {
  api,
  scanImageUrl,
  type Claim,
  type Criterion,
  type DiffResult,
  type Example,
  type Health,
  type PolicyIR,
  type Rule,
  type Verdict,
} from "@/lib/api";
import ApiKeyPanel from "./components/ApiKeyPanel";
import ClaimsTable from "./components/ClaimsTable";
import DiffTable from "./components/DiffTable";
import ExampleGallery from "./components/ExampleGallery";
import FeatureStrip from "./components/FeatureStrip";
import Hero from "./components/Hero";

const TYPE_LABEL: Record<string, string> = {
  coverage_policy: "Coverage policy",
  coding_policy: "Coding policy",
  clinical_guideline: "Clinical guideline",
  payer_provider_contract: "Payer–provider contract",
};

function CoveredWhen({ items }: { items: Criterion[] }) {
  if (!items.length) return <p className="text-slate-600">No extra conditions.</p>;
  return (
    <ul className="space-y-1">
      {items.map((c, i) => (
        <li key={i}>
          <span className="font-medium">• {c.description}</span>
          {c.citation && (
            <span className="block pl-3 text-sm text-slate-600">from the policy: “{c.citation}”</span>
          )}
        </li>
      ))}
    </ul>
  );
}

function Step({
  n,
  id,
  title,
  hint,
  done,
  children,
}: {
  n: number;
  id: string;
  title: string;
  hint: string;
  done: boolean;
  children: React.ReactNode;
}) {
  const reduce = useReducedMotion();
  return (
    <motion.section
      aria-labelledby={id}
      initial={reduce ? false : { opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.5, ease: EASE }}
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <h2 id={id} className="flex items-center gap-3 text-xl font-semibold">
        <span
          className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-semibold text-white ${
            done ? "bg-green-600" : "bg-gradient-to-br from-violet-700 to-pink-700"
          }`}
        >
          {done ? "✓" : n}
        </span>
        {title}
      </h2>
      <p className="mt-1 ml-11 text-sm text-slate-600">{hint}</p>
      <div className="mt-4 ml-11">{children}</div>
    </motion.section>
  );
}

const btn =
  "inline-flex items-center gap-1 rounded-full bg-gradient-to-r from-violet-700 to-pink-700 px-5 py-2.5 font-semibold text-white shadow-sm transition hover:brightness-110 disabled:cursor-not-allowed disabled:from-slate-300 disabled:to-slate-300 disabled:text-slate-600 disabled:shadow-none";
const btnSecondary =
  "inline-flex items-center gap-1 rounded-full border border-violet-700 px-5 py-2.5 font-semibold text-violet-700 transition hover:bg-violet-50 disabled:cursor-not-allowed disabled:border-slate-300 disabled:text-slate-400";

function OcrMethodPicker({
  name,
  method,
  onChange,
  showClassic,
}: {
  name: string;
  method: "vision" | "classic";
  onChange: (method: "vision" | "classic") => void;
  showClassic: boolean;
}) {
  return (
    <fieldset className="mt-2">
      <legend className="text-sm font-medium">How to read an image</legend>
      <div className="mt-1 flex flex-wrap gap-4 text-sm">
        <label className="flex items-center gap-2">
          <input type="radio" name={name} value="vision" checked={method === "vision"} onChange={() => onChange("vision")} />
          Multimodal model (LMM)
        </label>
        {showClassic && (
          <label className="flex items-center gap-2">
            <input type="radio" name={name} value="classic" checked={method === "classic"} onChange={() => onChange("classic")} />
            Classic OCR (computer vision)
          </label>
        )}
      </div>
    </fieldset>
  );
}

export default function Home() {
  const reduce = useReducedMotion();
  const [health, setHealth] = useState<Health | null>(null);
  const [examples, setExamples] = useState<Example[]>([]);
  const [active, setActive] = useState<Example | null>(null);
  const [policyText, setPolicyText] = useState("");
  const [ir, setIr] = useState<PolicyIR | null>(null);
  const [rule, setRule] = useState<Rule | null>(null);
  const [claims, setClaims] = useState<Claim[] | null>(null);
  const [verdicts, setVerdicts] = useState<Verdict[] | null>(null);
  const [diff, setDiff] = useState<DiffResult | null>(null);

  const [usedVision, setUsedVision] = useState(false);
  const [ocrMethod, setOcrMethod] = useState<"vision" | "classic">("vision");
  const [ocrText, setOcrText] = useState("");
  const [ocrMethodUsed, setOcrMethodUsed] = useState("");

  const [customV2Text, setCustomV2Text] = useState<string | null>(null);
  const [uploadPreview, setUploadPreview] = useState<string | null>(null);

  const [hasKey, setHasKey] = useState(false);
  const [busy, setBusy] = useState("");
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth(null));
    api
      .examples()
      .then((r) => {
        setExamples(r.examples);
        if (r.examples[0]) {
          setActive(r.examples[0]);
          setPolicyText(r.examples[0].v1_text);
        }
      })
      .catch(() => setExamples([]));
  }, []);

  function resetResults() {
    setIr(null);
    setRule(null);
    setClaims(null);
    setVerdicts(null);
    setDiff(null);
    setUsedVision(false);
    setOcrText("");
    setOcrMethodUsed("");
    setCustomV2Text(null);
    setUploadPreview(null);
    setStatus("");
    setError("");
  }

  function clearDownstream() {
    setRule(null);
    setClaims(null);
    setVerdicts(null);
    setDiff(null);
  }

  function selectExample(ex: Example) {
    setActive(ex);
    setPolicyText(ex.v1_text);
    resetResults();
  }

  async function act<T>(name: string, fn: () => Promise<T>, onOk: (r: T) => void, okMsg: string) {
    setBusy(name);
    setError("");
    setStatus("");
    try {
      onOk(await fn());
      setStatus(okMsg);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy("");
    }
  }

  const anyBusy = busy !== "";
  const noKey = health !== null && !health.has_api_key && !hasKey;
  const v2text = active ? active.v2_text : customV2Text;
  const doneCount = [ir, rule, verdicts, diff].filter(Boolean).length;

  const doExtract = () =>
    act("extract", () => api.extract(policyText), (r) => {
      setIr(r.ir);
      clearDownstream();
      setUsedVision(false);
      setOcrText("");
      setOcrMethodUsed("");
    }, "Policy read.");

  const doScan = () =>
    act("scan", () => api.extractScan(ocrMethod), (r) => {
      setIr(r.ir);
      clearDownstream();
      setUsedVision(true);
      setOcrText(r.ocr_text ?? "");
      setOcrMethodUsed(r.ocr_method ?? ocrMethod);
    }, "Scanned policy read.");

  const doGenerate = () =>
    ir &&
    act("generate", async () => {
      const g = await api.generate(ir);
      const c = await api.sampleClaims(g.rule);
      return { rule: g.rule, claims: c.claims };
    }, (r) => {
      setRule(r.rule);
      setClaims(r.claims);
      setVerdicts(null);
      setDiff(null);
    }, "Rule created and sample records generated.");

  const doRun = () =>
    rule && claims && act("run", () => api.run(rule, claims), (r) => setVerdicts(r.verdicts),
      "Sample records checked.");

  const doDiff = () => {
    if (!ir || !rule || !claims) return;
    if (!v2text) {
      setError("To compare, pick an example or upload an updated policy file.");
      return;
    }
    act("diff", () => api.diff(ir, v2text, claims), setDiff, "Updated policy compared.");
  };

  function onUploadOriginal(file: File) {
    setActive(null);
    setUploadPreview(file.type.startsWith("image/") ? URL.createObjectURL(file) : null);
    act("upload-orig", () => api.extractFile(file, ocrMethod), (r) => {
      setIr(r.ir);
      setPolicyText(r.raw_text);
      setRule(null);
      setClaims(null);
      setVerdicts(null);
      setDiff(null);
      setCustomV2Text(null);
      setOcrText(r.ocr_text ?? "");
      setOcrMethodUsed(r.ocr_method ?? "");
      setUsedVision(!!r.ocr_text);
    }, "Uploaded policy read.");
  }

  function onUploadUpdated(file: File) {
    act("upload-v2", () => api.extractFile(file, ocrMethod), (r) => {
      setCustomV2Text(r.raw_text);
      setDiff(null);
    }, "Updated policy loaded.");
  }

  const label = (name: string, idle: string) => (busy === name ? "Working…" : idle);
  const appear = reduce
    ? {}
    : { initial: { opacity: 0, y: 10 }, animate: { opacity: 1, y: 0 }, transition: { duration: 0.4, ease: EASE } };

  const dsl = rule
    ? (() => {
        const { python_code, ...rest } = rule;
        void python_code;
        return rest;
      })()
    : null;

  return (
    <main id="main" className="flex-1">
      <Hero />
      <FeatureStrip />

      <section id="tool" className="mx-auto w-full max-w-6xl px-4 py-14">
        <div className="mb-8">
          <p className="text-sm font-semibold tracking-widest text-violet-700">LIVE DEMO</p>
          <h2 className="mt-1 font-display text-3xl font-bold tracking-tight">Try PolicyForge yourself</h2>
          <p className="mt-2 max-w-2xl text-slate-600">
            Pick a document (or upload your own), then walk the four steps. Connect an API key from any
            provider below to let it read.
          </p>
        </div>

        <ApiKeyPanel onHasKeyChange={setHasKey} />

        {health ? (
          <p className="mb-4 text-sm text-slate-600">● Connected to the local app.</p>
        ) : (
          <p className="mb-4 text-sm text-amber-900">The local app isn’t responding. Start the backend, then refresh.</p>
        )}

        {noKey && (
          <div role="alert" className="mb-4 rounded-xl border border-amber-400 bg-amber-50 p-3 text-amber-900">
            Add an API key above to read documents. The reading steps need it; the rest run on your computer.
          </div>
        )}

        <div aria-live="polite" className="sr-only">{status}</div>
        {status && <p className="mb-3 text-sm text-green-800">{status}</p>}
        {error && (
          <p role="alert" className="mb-3 rounded-xl border border-red-400 bg-red-50 p-3 text-red-800">{error}</p>
        )}

        {/* Choose a document */}
        <div id="examples" className="mb-6 scroll-mt-24">
          <h3 className="mb-3 text-xl font-semibold">Choose a document</h3>
          {examples.length ? (
            <ExampleGallery examples={examples} activeId={active?.id ?? null} onSelect={selectExample} />
          ) : (
            <p className="text-slate-600">Loading examples…</p>
          )}

          <div className="mt-4 rounded-2xl border border-dashed border-slate-300 p-4">
            <h4 className="font-semibold">Or upload your own</h4>
            <p className="mt-1 text-sm text-slate-600">
              Upload a PDF or image of a policy, coding edit, guideline, or contract — and (optionally) an
              updated version to compare. Ready-made sample files are in the{" "}
              <span className="font-mono">sample_uploads</span> folder.
            </p>
            <OcrMethodPicker
              name="ocr-upload"
              method={ocrMethod}
              onChange={setOcrMethod}
              showClassic={!!health?.classic_ocr}
            />
            <div className="mt-3 grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="up-orig" className="block text-sm font-medium">Document file (PDF or image)</label>
                <input id="up-orig" type="file" accept=".pdf,image/*" disabled={anyBusy}
                  onChange={(e) => { const f = e.target.files?.[0]; if (f) onUploadOriginal(f); }}
                  className="mt-1 block w-full cursor-pointer text-sm text-slate-600 file:mr-4 file:cursor-pointer file:rounded-full file:border-0 file:bg-gradient-to-r file:from-violet-700 file:to-pink-700 file:px-4 file:py-2 file:text-sm file:font-semibold file:text-white file:shadow-sm hover:file:brightness-110 disabled:cursor-not-allowed disabled:file:from-slate-300 disabled:file:to-slate-300" />
                {busy === "upload-orig" && <p className="mt-1 text-xs text-slate-600">Reading…</p>}
              </div>
              <div>
                <label htmlFor="up-v2" className="block text-sm font-medium">Updated version (optional)</label>
                <input id="up-v2" type="file" accept=".pdf,image/*" disabled={anyBusy || active !== null || !ir}
                  onChange={(e) => { const f = e.target.files?.[0]; if (f) onUploadUpdated(f); }}
                  className="mt-1 block w-full cursor-pointer text-sm text-slate-600 file:mr-4 file:cursor-pointer file:rounded-full file:border-0 file:bg-violet-100 file:px-4 file:py-2 file:text-sm file:font-semibold file:text-violet-800 hover:file:bg-violet-200 disabled:cursor-not-allowed disabled:file:bg-slate-100 disabled:file:text-slate-400" />
                {busy === "upload-v2" && <p className="mt-1 text-xs text-slate-600">Reading…</p>}
                {!active && customV2Text && <p className="mt-1 text-xs text-green-800">Updated version loaded.</p>}
                {active && <p className="mt-1 text-xs text-slate-500">Upload a document first to add its update.</p>}
              </div>
            </div>
          </div>
        </div>

        {/* Progress */}
        <nav aria-label="Progress" className="mb-6">
          <div className="h-2 overflow-hidden rounded-full bg-slate-200">
            <motion.div
              className="h-2 rounded-full bg-gradient-to-r from-violet-700 to-pink-700"
              initial={false}
              animate={{ width: `${(doneCount / 4) * 100}%` }}
              transition={{ duration: reduce ? 0 : 0.5, ease: EASE }}
            />
          </div>
          <ol className="mt-2 flex justify-between text-xs">
            {(
              [
                ["Read", !!ir],
                ["Rule", !!rule],
                ["Check", !!verdicts],
                ["Update", !!diff],
              ] as [string, boolean][]
            ).map(([name, done]) => (
              <li key={name} className={done ? "font-semibold text-green-800" : "text-slate-500"}>
                {done ? "✓ " : ""}
                {name}
              </li>
            ))}
          </ol>
        </nav>

        <div className="space-y-6">
          {/* Step 1 */}
          <Step n={1} id="s1" done={!!ir} title="Read the document" hint="The app reads the written document and explains, in plain language, what it requires.">
            <label htmlFor="policy" className="mb-1 block font-medium">
              Document text {active ? `— ${active.title}` : "— uploaded document"}
            </label>
            <textarea id="policy" value={policyText} onChange={(e) => setPolicyText(e.target.value)} rows={12}
              className="w-full rounded-lg border border-slate-300 p-3 font-mono text-sm focus:border-violet-500" />
            <div className="mt-3">
              <button type="button" className={btn} onClick={doExtract} disabled={anyBusy || !policyText.trim()} aria-busy={busy === "extract"}>
                {label("extract", "Read the document")}
              </button>
            </div>

            {active?.has_scan && (
              <div className="mt-4 rounded-xl border border-slate-200 p-3">
                <h3 className="font-semibold">Or read it from a scanned image</h3>
                <p className="mt-1 text-sm text-slate-600">
                  The image is first turned into text — by a classic OCR engine (computer vision) or a
                  multimodal model (LMM) — and that text is then understood by the language model.
                </p>
                <OcrMethodPicker
                  name="ocr-scan"
                  method={ocrMethod}
                  onChange={setOcrMethod}
                  showClassic={!!health?.classic_ocr}
                />
                <button type="button" className={`${btnSecondary} mt-3`} onClick={doScan} disabled={anyBusy} aria-busy={busy === "scan"}>
                  {label("scan", "Read the scanned version")}
                </button>
                <details open className="mt-3">
                  <summary className="cursor-pointer text-sm font-medium">View the scanned document</summary>
                  {/* eslint-disable-next-line @next/next/no-img-element -- image is served dynamically from the backend */}
                  <img src={scanImageUrl} alt={`Scanned image of the ${active.title} policy`} className="mt-2 max-w-full rounded border border-slate-200" />
                </details>
              </div>
            )}

            {uploadPreview && (
              <div className="mt-4">
                <p className="text-sm font-medium">Uploaded image</p>
                {/* eslint-disable-next-line @next/next/no-img-element -- preview of a user-selected local file */}
                <img src={uploadPreview} alt="Preview of the uploaded image" className="mt-1 max-w-full rounded border border-slate-200" />
              </div>
            )}

            {ocrText && (
              <div className="mt-4">
                <p className="text-sm font-medium">
                  Text read from the image
                  {ocrMethodUsed ? ` (via ${ocrMethodUsed === "classic" ? "classic OCR" : "multimodal model"})` : ""}
                </p>
                <pre className="mt-1 max-h-48 overflow-auto whitespace-pre-wrap rounded-lg border border-slate-200 bg-white p-3 text-xs">
                  {ocrText}
                </pre>
              </div>
            )}

            {ir && (
              <motion.div {...appear} className="mt-5 rounded-xl bg-slate-50 p-4">
                {usedVision && <p className="mb-2 text-sm text-violet-800">Read from the image, then understood by the language model.</p>}
                <h3 className="font-semibold">What the document says</h3>
                <p className="mt-1 text-slate-700">{ir.summary}</p>
                <dl className="mt-3 space-y-3 text-sm">
                  <div>
                    <dt className="font-medium">Type</dt>
                    <dd className="text-slate-700">{TYPE_LABEL[ir.content_type] ?? ir.content_type}</dd>
                  </div>
                  {ir.applicable_codes.length > 0 && (
                    <div>
                      <dt className="font-medium">Codes covered</dt>
                      <dd className="text-slate-700"><span className="font-mono">{ir.applicable_codes.join(", ")}</span></dd>
                    </div>
                  )}
                  <div>
                    <dt className="font-medium">Who/what it applies to, and the conditions</dt>
                    <dd>
                      <ul className="mt-1 space-y-1">
                        {ir.branches.map((b) => (
                          <li key={b.label}>
                            <span className="font-medium">{b.label}:</span>{" "}
                            {b.requirements.map((r) => r.description).join("; ") || "applies"}
                          </li>
                        ))}
                      </ul>
                    </dd>
                  </div>
                  {ir.general_exclusions.length > 0 && (
                    <div>
                      <dt className="font-medium">Does not apply when</dt>
                      <dd>
                        <ul className="mt-1 space-y-1">
                          {ir.general_exclusions.map((e, i) => <li key={i}>{e.description}</li>)}
                        </ul>
                      </dd>
                    </div>
                  )}
                  {ir.source_excerpt && (
                    <div>
                      <dt className="font-medium">Key line from the document</dt>
                      <dd className="text-slate-600">“{ir.source_excerpt}”</dd>
                    </div>
                  )}
                </dl>
              </motion.div>
            )}
          </Step>

          {/* Step 2 */}
          <Step n={2} id="s2" done={!!rule} title="Turn it into a rule" hint="The app converts the document into a clear set of yes/no conditions a computer can apply.">
            <button type="button" className={btn} onClick={doGenerate} disabled={anyBusy || !ir} aria-busy={busy === "generate"}>
              {label("generate", "Create the rule")}
            </button>
            {!ir && <p className="mt-2 text-sm text-slate-600">Read a document first (step 1).</p>}

            {rule && (
              <motion.div {...appear} className="mt-4 space-y-4">
                <div className="grid gap-4 md:grid-cols-2">
                  {rule.branches.map((b) => (
                    <div key={b.label} className="rounded-xl border border-slate-200 bg-white p-3">
                      <p className="text-sm font-medium text-slate-600">Applies to</p>
                      <p className="font-semibold">{b.label}</p>
                      <p className="mt-2 text-sm font-medium text-slate-600">Acceptable when (all are true)</p>
                      <CoveredWhen items={b.requirements} />
                    </div>
                  ))}
                </div>
                <details className="rounded-xl border border-slate-200 p-3">
                  <summary className="cursor-pointer text-sm font-medium text-slate-600">
                    For engineers: generated code &amp; machine-readable rule
                  </summary>
                  <p className="mt-2 text-sm font-medium">Generated Python</p>
                  <pre className="mt-1 overflow-x-auto rounded-lg bg-slate-900 p-3 text-xs text-slate-100">
                    <code>{rule.python_code}</code>
                  </pre>
                  <p className="mt-3 text-sm font-medium">Machine-readable rule (JSON)</p>
                  <pre className="mt-1 overflow-x-auto rounded-lg border border-slate-200 p-3 text-xs">
                    <code>{JSON.stringify(dsl, null, 2)}</code>
                  </pre>
                </details>
              </motion.div>
            )}
          </Step>

          {/* Step 3 */}
          <Step n={3} id="s3" done={!!verdicts} title="Check sample records" hint="The app applies the rule to sample records and gives a decision and a reason for each. The records are generated automatically from the rule.">
            <button type="button" className={btn} onClick={doRun} disabled={anyBusy || !rule} aria-busy={busy === "run"}>
              {label("run", "Check the sample records")}
            </button>
            {!rule && <p className="mt-2 text-sm text-slate-600">Create the rule first (step 2).</p>}

            {verdicts && claims && (
              <motion.div {...appear} className="mt-4">
                <ClaimsTable claims={claims} verdicts={verdicts} claimFields={rule?.claim_fields} decisionLabels={rule?.decision_labels} />
              </motion.div>
            )}
          </Step>

          {/* Step 4 */}
          <Step n={4} id="s4" done={!!diff} title="See what changes when the document is updated" hint="The app compares this document to its updated version, explains what changed, and shows which records now get a different decision.">
            <button type="button" className={btn} onClick={doDiff} disabled={anyBusy || !rule} aria-busy={busy === "diff"}>
              {label("diff", "Compare to the updated version")}
            </button>
            {!rule && <p className="mt-2 text-sm text-slate-600">Create the rule first (step 2).</p>}
            {rule && !v2text && (
              <p className="mt-2 text-sm text-slate-600">Pick an example, or upload an updated file above, to compare.</p>
            )}

            {diff && (
              <motion.div {...appear} className="mt-4 space-y-4">
                <div className="rounded-xl bg-slate-50 p-4">
                  <h3 className="font-semibold">What changed</h3>
                  <p className="mt-1 text-slate-700">{diff.summary}</p>
                  {diff.changes.length > 0 && (
                    <ul className="mt-2 list-disc pl-5 text-sm text-slate-700">
                      {diff.changes.map((c, i) => <li key={i}>{c.description}</li>)}
                    </ul>
                  )}
                </div>
                <div>
                  <h3 className="font-semibold">Effect on the sample records</h3>
                  <p className="mt-1 text-sm text-slate-600">Rows that now get a different decision are highlighted.</p>
                  <div className="mt-2">
                    <DiffTable comparisons={diff.comparisons} decisionLabels={rule?.decision_labels} />
                  </div>
                </div>
              </motion.div>
            )}
          </Step>
        </div>
      </section>
    </main>
  );
}
