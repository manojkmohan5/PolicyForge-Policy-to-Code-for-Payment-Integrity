"use client";

import { AnimatePresence, motion } from "framer-motion";
import { useState } from "react";

import { useReducedMotion } from "@/lib/useReducedMotion";

export default function TopBar() {
  const [open, setOpen] = useState(true);
  const reduce = useReducedMotion();

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={reduce ? false : { y: -44, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={reduce ? { opacity: 0 } : { y: -44, opacity: 0 }}
          transition={{ duration: 0.4 }}
          className="bg-gradient-to-r from-[#2e1065] via-[#4c1d95] to-[#831843] text-white"
        >
          <div className="mx-auto flex max-w-6xl items-center gap-3 px-4 py-2 text-sm">
            <span className="rounded-full bg-white/20 px-2 py-0.5 text-xs font-semibold tracking-wide">
              POC
            </span>
            <p className="flex-1">
              PolicyForge — turning written healthcare policy into executable rules.
            </p>
            <button
              type="button"
              onClick={() => setOpen(false)}
              aria-label="Dismiss announcement"
              className="rounded p-1 leading-none hover:bg-white/20"
            >
              <span aria-hidden="true">✕</span>
            </button>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
