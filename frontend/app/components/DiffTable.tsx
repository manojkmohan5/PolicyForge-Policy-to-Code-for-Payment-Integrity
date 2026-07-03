import type { Comparison, DecisionLabels } from "@/lib/api";
import DecisionBadge from "./DecisionBadge";

export default function DiffTable({
  comparisons,
  decisionLabels,
}: {
  comparisons: Comparison[];
  decisionLabels?: DecisionLabels;
}) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200">
      <table className="w-full border-collapse text-sm">
        <caption className="sr-only">Record decisions before and after the policy change</caption>
        <thead className="bg-slate-50">
          <tr className="border-b border-slate-200 text-left">
            <th scope="col" className="py-2 pr-3">Record</th>
            <th scope="col" className="py-2 pr-3">Before (v1)</th>
            <th scope="col" className="py-2 pr-3">After (v2)</th>
            <th scope="col" className="py-2">Change</th>
          </tr>
        </thead>
        <tbody>
          {comparisons.map((c) => (
            <tr key={c.claim_id} className={`border-b border-slate-200 ${c.flipped ? "bg-amber-50" : ""}`}>
              <th scope="row" className="py-2 pr-3 font-medium">{c.claim_id}</th>
              <td className="py-2 pr-3"><DecisionBadge decision={c.before} labels={decisionLabels} /></td>
              <td className="py-2 pr-3"><DecisionBadge decision={c.after} labels={decisionLabels} /></td>
              <td className="py-2">
                {c.flipped ? (
                  <span className="font-semibold text-amber-900">Changed →</span>
                ) : (
                  <span className="text-slate-500">No change</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
