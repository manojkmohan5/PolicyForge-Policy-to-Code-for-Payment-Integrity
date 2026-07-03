"use client";

import { motion } from "framer-motion";

import { fadeUp, stagger } from "@/lib/motion";
import { useReducedMotion } from "@/lib/useReducedMotion";

const FEATURES: { icon: string; title: string; body: string }[] = [
  {
    icon: "📄",
    title: "Read any document",
    body: "Coverage policies, coding edits, clinical guidelines, or contracts — typed, PDF, or scanned image (OCR + vision).",
  },
  {
    icon: "⚙️",
    title: "Write the rule",
    body: "The policy becomes a clear set of yes/no conditions — with a plain-English view and generated code.",
  },
  {
    icon: "✓",
    title: "Prove it on records",
    body: "A deterministic engine adjudicates sample records — Pay, Deny, or Review — each with a reason and citation.",
  },
  {
    icon: "🔁",
    title: "Track every change",
    body: "Compare a document to its update, see exactly what changed, and which records flip decisions.",
  },
];

export default function FeatureStrip() {
  const reduce = useReducedMotion();
  return (
    <section id="how" aria-labelledby="how-title" className="mx-auto w-full max-w-6xl px-4 py-14">
      <motion.h2
        id="how-title"
        className="font-display text-3xl font-bold tracking-tight"
        initial={reduce ? false : { opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.5 }}
      >
        From policy to proof in four steps
      </motion.h2>
      <p className="mt-2 max-w-2xl text-slate-600">
        The same pipeline works across every kind of healthcare document — read it, turn it into a rule,
        prove it on records, and keep it current.
      </p>

      <motion.ul
        className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4"
        variants={reduce ? undefined : stagger}
        initial={reduce ? undefined : "hidden"}
        whileInView={reduce ? undefined : "show"}
        viewport={{ once: true, margin: "-60px" }}
      >
        {FEATURES.map((f, i) => (
          <motion.li
            key={f.title}
            variants={reduce ? undefined : fadeUp}
            whileHover={reduce ? undefined : { y: -6 }}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition-shadow hover:shadow-md"
          >
            <span
              aria-hidden="true"
              className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-pink-600 text-xl"
            >
              {f.icon}
            </span>
            <h3 className="mt-4 font-semibold">
              <span className="mr-1 text-violet-700">{i + 1}.</span>
              {f.title}
            </h3>
            <p className="mt-1 text-sm text-slate-600">{f.body}</p>
          </motion.li>
        ))}
      </motion.ul>
    </section>
  );
}
