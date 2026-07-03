"use client";

import { motion } from "framer-motion";

import { fadeUp, stagger } from "@/lib/motion";
import { useReducedMotion } from "@/lib/useReducedMotion";
import { type Example, examplePdfUrl } from "@/lib/api";

const TYPE_STYLE: Record<string, string> = {
  coverage_policy: "bg-violet-100 text-violet-800",
  coding_policy: "bg-blue-100 text-blue-800",
  clinical_guideline: "bg-emerald-100 text-emerald-800",
  payer_provider_contract: "bg-pink-100 text-pink-800",
};

export default function ExampleGallery({
  examples,
  activeId,
  onSelect,
}: {
  examples: Example[];
  activeId: string | null;
  onSelect: (ex: Example) => void;
}) {
  const reduce = useReducedMotion();
  return (
    <motion.ul
      className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"
      variants={reduce ? undefined : stagger}
      initial={reduce ? undefined : "hidden"}
      whileInView={reduce ? undefined : "show"}
      viewport={{ once: true, margin: "-40px" }}
    >
      {examples.map((ex) => {
        const active = ex.id === activeId;
        return (
          <motion.li
            key={ex.id}
            variants={reduce ? undefined : fadeUp}
            whileHover={reduce ? undefined : { y: -5 }}
            className={`flex flex-col rounded-2xl border bg-white p-5 shadow-sm transition-shadow hover:shadow-md ${
              active ? "border-violet-600 ring-2 ring-violet-200" : "border-slate-200"
            }`}
          >
            <span
              className={`inline-flex w-fit rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                TYPE_STYLE[ex.content_type] ?? "bg-slate-100 text-slate-700"
              }`}
            >
              {ex.category}
            </span>
            <h3 className="mt-2 font-semibold">{ex.title}</h3>
            <p className="mt-1 flex-1 text-sm text-slate-600">{ex.description}</p>
            <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2 text-sm">
              <button
                type="button"
                aria-pressed={active}
                onClick={() => onSelect(ex)}
                className="rounded-full bg-gradient-to-r from-violet-700 to-pink-700 px-3.5 py-1.5 font-medium text-white transition hover:brightness-110"
              >
                {active ? "Selected ✓" : "Use this"}
              </button>
              <a href={examplePdfUrl(ex.id, "v1")} target="_blank" rel="noreferrer" className="text-violet-700 underline">
                View PDF
              </a>
              <a href={examplePdfUrl(ex.id, "v2")} target="_blank" rel="noreferrer" className="text-violet-700 underline">
                Updated PDF
              </a>
              {ex.has_scan && (
                <span className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-700">has scan</span>
              )}
            </div>
          </motion.li>
        );
      })}
    </motion.ul>
  );
}
