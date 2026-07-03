"use client";

import { useEffect, useState } from "react";

import { api, setLlmConfig, type LlmKind } from "@/lib/api";

const PROVIDERS = {
  groq: {
    label: "Groq",
    kind: "openai_compatible" as LlmKind,
    baseUrl: "https://api.groq.com/openai/v1",
    defaultTextModel: "llama-3.3-70b-versatile",
    defaultVisionModel: "meta-llama/llama-4-scout-17b-16e-instruct",
    keyHint: "gsk_… paste your Groq API key",
    keyUrl: "https://console.groq.com",
  },
  openai: {
    label: "OpenAI",
    kind: "openai_compatible" as LlmKind,
    baseUrl: "https://api.openai.com/v1",
    defaultTextModel: "gpt-4o-mini",
    defaultVisionModel: "gpt-4o-mini",
    keyHint: "sk-… paste your OpenAI API key",
    keyUrl: "https://platform.openai.com/api-keys",
  },
  anthropic: {
    label: "Anthropic (Claude)",
    kind: "anthropic" as LlmKind,
    baseUrl: "",
    defaultTextModel: "claude-sonnet-5",
    defaultVisionModel: "claude-sonnet-5",
    keyHint: "sk-ant-… paste your Anthropic API key",
    keyUrl: "https://console.anthropic.com/settings/keys",
  },
  custom: {
    label: "Custom (OpenAI-compatible)",
    kind: "openai_compatible" as LlmKind,
    baseUrl: "",
    defaultTextModel: "",
    defaultVisionModel: "",
    keyHint: "paste your API key",
    keyUrl: "",
  },
} as const;

type ProviderId = keyof typeof PROVIDERS;
const STORAGE_KEY = "policyforge_llm_config";

interface Saved {
  provider: ProviderId;
  baseUrl: string;
  apiKey: string;
  textModel: string;
  visionModel: string;
}

export default function ApiKeyPanel({
  onHasKeyChange,
}: {
  onHasKeyChange: (hasKey: boolean) => void;
}) {
  const [provider, setProvider] = useState<ProviderId>("groq");
  const [baseUrl, setBaseUrl] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [models, setModels] = useState<string[]>([]);
  const [textModel, setTextModel] = useState("");
  const [visionModel, setVisionModel] = useState("");
  const [status, setStatus] = useState<"idle" | "checking" | "ok" | "error">("idle");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    try {
      const saved: Saved = JSON.parse(raw);
      // Intentional: hydrating from localStorage (a browser-only API) must happen
      // after mount, not during render or a lazy initializer — either of those
      // would also run during SSR, where localStorage doesn't exist, and would
      // make the server's HTML disagree with the client's first paint.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setProvider(saved.provider);
      setBaseUrl(saved.baseUrl ?? "");
      setApiKey(saved.apiKey ?? "");
      setTextModel(saved.textModel ?? "");
      setVisionModel(saved.visionModel ?? "");
      if (saved.apiKey) {
        void verify(saved.provider, saved.baseUrl, saved.apiKey, saved.textModel, saved.visionModel, true);
      }
    } catch {
      /* ignore malformed storage */
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function verify(
    p: ProviderId,
    bUrl: string,
    key: string,
    tModel: string,
    vModel: string,
    silent = false,
  ) {
    if (!key.trim()) {
      setStatus("error");
      setMessage("Enter an API key first.");
      onHasKeyChange(false);
      return;
    }

    const preset = PROVIDERS[p];
    const resolvedBaseUrl = p === "custom" ? bUrl : preset.baseUrl;

    setLlmConfig({
      key,
      kind: preset.kind,
      baseUrl: resolvedBaseUrl || undefined,
      textModel: tModel || preset.defaultTextModel || undefined,
      visionModel: vModel || preset.defaultVisionModel || undefined,
    });
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ provider: p, baseUrl: bUrl, apiKey: key, textModel: tModel, visionModel: vModel }),
    );

    if (!silent) {
      setStatus("checking");
      setMessage("Checking key…");
    }
    try {
      const r = await api.validateKey();
      setModels(r.models);
      const nextText = tModel || (r.models.includes(preset.defaultTextModel) ? preset.defaultTextModel : r.models[0]) || "";
      const nextVision = vModel || (r.models.includes(preset.defaultVisionModel) ? preset.defaultVisionModel : r.models[0]) || "";
      setTextModel(nextText);
      setVisionModel(nextVision);
      setLlmConfig({ key, kind: preset.kind, baseUrl: resolvedBaseUrl || undefined, textModel: nextText, visionModel: nextVision });
      setStatus("ok");
      setMessage(`API key is set${r.models.length ? ` — ${r.models.length} models available` : ""}.`);
      onHasKeyChange(true);
    } catch (err) {
      setStatus("error");
      setMessage(
        (err instanceof Error ? err.message : "Could not verify the key.") +
          " It's saved, but reading documents may fail until this is resolved.",
      );
      onHasKeyChange(true); // still usable — some providers/keys don't support listing models
    }
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    void verify(provider, baseUrl, apiKey, textModel, visionModel);
  }

  function handleProviderChange(p: ProviderId) {
    setProvider(p);
    setApiKey("");
    setBaseUrl("");
    setModels([]);
    setTextModel("");
    setVisionModel("");
    setStatus("idle");
    setMessage("");
    onHasKeyChange(false);
  }

  function handleModelChange(field: "text" | "vision", value: string) {
    const nextText = field === "text" ? value : textModel;
    const nextVision = field === "vision" ? value : visionModel;
    setTextModel(nextText);
    setVisionModel(nextVision);
    const preset = PROVIDERS[provider];
    const resolvedBaseUrl = provider === "custom" ? baseUrl : preset.baseUrl;
    setLlmConfig({ key: apiKey, kind: preset.kind, baseUrl: resolvedBaseUrl || undefined, textModel: nextText, visionModel: nextVision });
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ provider, baseUrl, apiKey, textModel: nextText, visionModel: nextVision }),
    );
  }

  const preset = PROVIDERS[provider];

  return (
    <form onSubmit={handleSubmit} className="mb-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="grid gap-3 sm:grid-cols-[200px_1fr]">
        <div>
          <label htmlFor="llm-provider" className="block text-sm font-medium">
            Provider
          </label>
          <select
            id="llm-provider"
            value={provider}
            onChange={(e) => handleProviderChange(e.target.value as ProviderId)}
            className="mt-1 w-full rounded-lg border border-slate-300 p-2 text-sm focus:border-violet-500"
          >
            {Object.entries(PROVIDERS).map(([id, p]) => (
              <option key={id} value={id}>
                {p.label}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="llm-key" className="block text-sm font-medium">
            API key
          </label>
          <div className="mt-1 flex gap-2">
            <input
              id="llm-key"
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder={preset.keyHint}
              autoComplete="off"
              aria-describedby="llm-key-help"
              className="w-full rounded-lg border border-slate-300 p-2 font-mono text-sm focus:border-violet-500"
            />
            <button
              type="submit"
              disabled={status === "checking"}
              className="shrink-0 rounded-lg bg-gradient-to-r from-violet-700 to-pink-700 px-4 py-2 text-sm font-semibold text-white transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {status === "checking" ? "Checking…" : "Save key"}
            </button>
          </div>
        </div>
      </div>

      {provider === "custom" && (
        <div className="mt-3">
          <label htmlFor="llm-base-url" className="block text-sm font-medium">
            Base URL (OpenAI-compatible endpoint)
          </label>
          <input
            id="llm-base-url"
            value={baseUrl}
            onChange={(e) => setBaseUrl(e.target.value)}
            placeholder="https://api.example.com/v1"
            className="mt-1 w-full rounded-lg border border-slate-300 p-2 font-mono text-sm focus:border-violet-500"
          />
        </div>
      )}

      {models.length > 0 && (
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <div>
            <label htmlFor="llm-text-model" className="block text-sm font-medium">
              Model
            </label>
            <select
              id="llm-text-model"
              value={textModel}
              onChange={(e) => handleModelChange("text", e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 p-2 text-sm focus:border-violet-500"
            >
              {models.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="llm-vision-model" className="block text-sm font-medium">
              Vision model <span className="font-normal text-slate-500">(reads scanned images)</span>
            </label>
            <select
              id="llm-vision-model"
              value={visionModel}
              onChange={(e) => handleModelChange("vision", e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 p-2 text-sm focus:border-violet-500"
            >
              {models.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>
        </div>
      )}

      <p id="llm-key-help" className="mt-2 text-sm text-slate-600">
        Works with Groq, OpenAI, Anthropic, or any other OpenAI-compatible endpoint (OpenRouter, Together,
        a local server, ...). Stored only in this browser.
        {preset.keyUrl && (
          <>
            {" "}
            Get a key at{" "}
            <a href={preset.keyUrl} target="_blank" rel="noreferrer" className="text-violet-700 underline">
              {preset.keyUrl.replace("https://", "")}
            </a>
            .
          </>
        )}
      </p>

      {status !== "idle" && (
        <p
          role="status"
          className={`mt-2 text-sm ${
            status === "ok" ? "text-green-800" : status === "error" ? "text-amber-900" : "text-slate-600"
          }`}
        >
          {status === "ok" && <span aria-hidden="true">✓ </span>}
          {status === "error" && <span aria-hidden="true">⚠ </span>}
          {message}
        </p>
      )}
    </form>
  );
}
