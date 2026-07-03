"use client";

import { motion } from "framer-motion";
import type { ReactNode } from "react";

import { EASE } from "@/lib/motion";
import { useReducedMotion } from "@/lib/useReducedMotion";

/** Fades + slides content in when it scrolls into view. Renders the final
 *  state immediately for users who prefer reduced motion. */
export default function Reveal({
  children,
  className,
  delay = 0,
  y = 24,
}: {
  children: ReactNode;
  className?: string;
  delay?: number;
  y?: number;
}) {
  const reduce = useReducedMotion();

  if (reduce) return <div className={className}>{children}</div>;

  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.55, delay, ease: EASE }}
    >
      {children}
    </motion.div>
  );
}
