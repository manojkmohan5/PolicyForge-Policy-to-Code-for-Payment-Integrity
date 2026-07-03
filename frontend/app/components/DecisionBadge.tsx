import type { DecisionLabels } from "@/lib/api";

// Accessible decision indicator: meaning via icon AND text, never color alone
// (WCAG 1.4.1). The text label is content-type aware (e.g. Pay / Compliant / Care met).
const STYLE: Record<string, { icon: string; cls: string }> = {
  PAY: { icon: "✓", cls: "bg-green-50 text-green-800 border-green-400" },
  DENY: { icon: "✗", cls: "bg-red-50 text-red-800 border-red-400" },
  REVIEW: { icon: "⚠", cls: "bg-amber-50 text-amber-900 border-amber-400" },
};

const DEFAULT_LABELS: Record<string, string> = { PAY: "Pay", DENY: "Deny", REVIEW: "Review" };

export default function DecisionBadge({
  decision,
  labels,
}: {
  decision: string;
  labels?: DecisionLabels;
}) {
  const style = STYLE[decision] ?? { icon: "•", cls: "bg-slate-100 text-slate-800 border-slate-400" };
  const text = labels?.[decision] ?? DEFAULT_LABELS[decision] ?? decision;
  return (
    <span className={`inline-flex items-center gap-1 rounded border px-2 py-0.5 text-sm font-semibold ${style.cls}`}>
      <span aria-hidden="true">{style.icon}</span>
      {text}
    </span>
  );
}
