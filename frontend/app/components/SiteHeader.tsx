"use client";

import { motion } from "framer-motion";

import { useReducedMotion } from "@/lib/useReducedMotion";
import BrandMark from "./BrandMark";

const NAV: [string, string][] = [
  ["How it works", "#how"],
  ["Documents", "#examples"],
  ["Live demo", "#tool"],
];

export default function SiteHeader() {
  const reduce = useReducedMotion();
  return (
    <motion.header
      initial={reduce ? false : { y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.4, delay: 0.05 }}
      className="sticky top-0 z-40 border-b border-slate-200 bg-white/85 backdrop-blur"
    >
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <a href="#main" className="text-2xl" aria-label="PolicyForge home">
          <BrandMark />
        </a>
        <nav aria-label="Primary" className="hidden items-center gap-7 md:flex">
          {NAV.map(([label, href]) => (
            <a key={href} href={href} className="text-sm font-medium text-slate-700 hover:text-violet-700">
              {label}
            </a>
          ))}
        </nav>
        <a
          href="#tool"
          className="rounded-full bg-gradient-to-r from-violet-700 to-pink-700 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:shadow-md hover:brightness-110"
        >
          Try it <span aria-hidden="true">→</span>
        </a>
      </div>
    </motion.header>
  );
}
