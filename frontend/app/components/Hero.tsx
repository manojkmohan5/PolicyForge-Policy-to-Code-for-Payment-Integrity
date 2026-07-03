"use client";

import { motion } from "framer-motion";

import { EASE, fadeUp, stagger } from "@/lib/motion";
import { useReducedMotion } from "@/lib/useReducedMotion";

const PREVIEW: { who: string; decision: "PAY" | "DENY"; label: string }[] = [
  { who: "Member 47 · average risk", decision: "DENY", label: "Deny" },
  { who: "Member 55 · high risk", decision: "PAY", label: "Pay" },
  { who: "Member 52 · average risk", decision: "PAY", label: "Pay" },
];

const BADGE: Record<string, string> = {
  PAY: "bg-green-50 text-green-800 border-green-400",
  DENY: "bg-red-50 text-red-800 border-red-400",
};

export default function Hero() {
  const reduce = useReducedMotion();
  const float = (dur: number, dy = 10) =>
    reduce ? undefined : { animate: { y: [0, -dy, 0] }, transition: { duration: dur, repeat: Infinity, ease: "easeInOut" as const } };

  return (
    <section className="relative overflow-hidden">
      {/* Soft animated background blobs (decorative) */}
      <div aria-hidden="true" className="pointer-events-none absolute inset-0 -z-10">
        <motion.div
          className="absolute -left-24 -top-24 h-72 w-72 rounded-full bg-violet-300/40 blur-3xl"
          animate={reduce ? undefined : { x: [0, 30, 0], y: [0, 20, 0] }}
          transition={{ duration: 16, repeat: Infinity, ease: "easeInOut" }}
        />
        <motion.div
          className="absolute right-0 top-20 h-80 w-80 rounded-full bg-pink-300/30 blur-3xl"
          animate={reduce ? undefined : { x: [0, -24, 0], y: [0, 30, 0] }}
          transition={{ duration: 18, repeat: Infinity, ease: "easeInOut" }}
        />
      </div>

      <div className="mx-auto grid w-full max-w-6xl items-center gap-10 px-4 py-16 md:grid-cols-2 md:py-24">
        {/* Left: copy */}
        <motion.div
          variants={reduce ? undefined : stagger}
          initial={reduce ? undefined : "hidden"}
          animate={reduce ? undefined : "show"}
        >
          <motion.p variants={reduce ? undefined : fadeUp} className="text-sm font-semibold tracking-widest text-violet-700">
            PAYMENT INTEGRITY, REIMAGINED
          </motion.p>
          <motion.h1
            variants={reduce ? undefined : fadeUp}
            className="mt-3 font-display text-4xl font-extrabold leading-[1.05] tracking-tight text-slate-900 sm:text-5xl md:text-6xl"
          >
            Turn healthcare policy into <span className="text-gradient">executable rules</span>.
          </motion.h1>
          <motion.p variants={reduce ? undefined : fadeUp} className="mt-5 max-w-xl text-lg text-slate-600">
            PolicyForge reads a written policy, coding edit, clinical guideline, or contract — then writes
            the rule, proves it on real records, and shows exactly what changes when the document is updated.
          </motion.p>
          <motion.div variants={reduce ? undefined : fadeUp} className="mt-7 flex flex-wrap gap-3">
            <a
              href="#tool"
              className="rounded-full bg-gradient-to-r from-violet-700 to-pink-700 px-6 py-3 font-semibold text-white shadow-sm transition hover:shadow-md hover:brightness-110"
            >
              Try the live demo <span aria-hidden="true">→</span>
            </a>
            <a
              href="#how"
              className="rounded-full border border-violet-700 px-6 py-3 font-semibold text-violet-700 transition hover:bg-violet-50"
            >
              See how it works
            </a>
          </motion.div>
          <motion.p variants={reduce ? undefined : fadeUp} className="mt-6 text-sm text-slate-500">
            4 document types · OCR + multimodal reading · deterministic, auditable engine
          </motion.p>
        </motion.div>

        {/* Right: animated preview card + geometric motifs */}
        <div className="relative">
          <div aria-hidden="true" className="pointer-events-none absolute inset-0">
            <motion.span className="absolute -right-2 -top-4 h-12 w-12 rounded-full border-2 border-pink-400" {...(float(5) ?? {})} />
            <motion.span className="absolute -left-5 top-1/3 h-6 w-6 rounded-full bg-violet-500" {...(float(6, 14) ?? {})} />
            <motion.span className="absolute bottom-4 right-8 h-3 w-16 rounded-full bg-pink-500/70" {...(float(7, 8) ?? {})} />
          </div>

          <motion.div
            initial={reduce ? false : { opacity: 0, scale: 0.96, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.15, ease: EASE }}
            className="relative rounded-3xl border border-violet-100 bg-gradient-to-br from-violet-50 to-pink-50 p-3 shadow-xl"
          >
            <div className="rounded-2xl bg-white p-5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span aria-hidden="true" className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-violet-600 to-pink-600 text-white">▦</span>
                  <div>
                    <p className="text-sm font-semibold">Screening Colonoscopy</p>
                    <p className="text-xs text-slate-500">Coverage policy · CPT 45378</p>
                  </div>
                </div>
                <span className="rounded-full bg-violet-100 px-2 py-0.5 text-xs font-medium text-violet-800">Rule ready</span>
              </div>

              <motion.ul
                className="mt-4 space-y-2"
                variants={reduce ? undefined : stagger}
                initial={reduce ? undefined : "hidden"}
                animate={reduce ? undefined : "show"}
              >
                {PREVIEW.map((r) => (
                  <motion.li
                    key={r.who}
                    variants={reduce ? undefined : fadeUp}
                    className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2"
                  >
                    <span className="text-sm text-slate-700">{r.who}</span>
                    <span className={`inline-flex items-center gap-1 rounded border px-2 py-0.5 text-xs font-semibold ${BADGE[r.decision]}`}>
                      <span aria-hidden="true">{r.decision === "PAY" ? "✓" : "✗"}</span>
                      {r.label}
                    </span>
                  </motion.li>
                ))}
              </motion.ul>

              <div className="mt-4 flex items-center gap-2 rounded-lg bg-amber-50 px-3 py-2 text-xs text-amber-900">
                <span aria-hidden="true">🔁</span>
                Policy updated: start age 50 → 45 · <span className="font-semibold">1 record flips Deny → Pay</span>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
