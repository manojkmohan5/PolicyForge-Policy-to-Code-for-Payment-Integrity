import type { Claim, ClaimField, DecisionLabels, Verdict } from "@/lib/api";
import DecisionBadge from "./DecisionBadge";

function humanize(name: string) {
  return name.replace(/_/g, " ");
}

export default function ClaimsTable({
  claims,
  verdicts,
  claimFields,
  decisionLabels,
}: {
  claims: Claim[];
  verdicts: Verdict[];
  claimFields?: ClaimField[];
  decisionLabels?: DecisionLabels;
}) {
  const byId = new Map(verdicts.map((v) => [v.claim_id, v]));
  const fields =
    claimFields && claimFields.length
      ? claimFields.map((f) => f.name)
      : Array.from(new Set(claims.flatMap((c) => Object.keys(c.attributes))));

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200">
      <table className="w-full border-collapse text-sm">
        <caption className="sr-only">Decision and reason for each sample record</caption>
        <thead className="bg-slate-50">
          <tr className="border-b border-slate-200 text-left">
            <th scope="col" className="py-2 pr-3">Record</th>
            {fields.map((f) => (
              <th key={f} scope="col" className="py-2 pr-3 capitalize">{humanize(f)}</th>
            ))}
            <th scope="col" className="py-2 pr-3">Decision</th>
            <th scope="col" className="py-2">Reason</th>
          </tr>
        </thead>
        <tbody>
          {claims.map((c) => {
            const v = byId.get(c.claim_id);
            return (
              <tr key={c.claim_id} className="border-b border-slate-200 align-top">
                <th scope="row" className="py-2 pr-3 font-medium">{c.claim_id}</th>
                {fields.map((f) => (
                  <td key={f} className="py-2 pr-3">
                    {c.attributes[f] === undefined || c.attributes[f] === null
                      ? "—"
                      : String(c.attributes[f])}
                  </td>
                ))}
                <td className="py-2 pr-3">
                  {v ? <DecisionBadge decision={v.decision} labels={decisionLabels} /> : "—"}
                </td>
                <td className="py-2 text-slate-700">{v?.reason}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
