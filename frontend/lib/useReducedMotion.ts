"use client";

import { useEffect, useState } from "react";

/**
 * SSR-safe replacement for framer-motion's `useReducedMotion`.
 *
 * Framer Motion's own hook can resolve the OS preference synchronously on the
 * client's first render (a module-level `matchMedia` check) while the server
 * always falls back to a default — the two disagree and React reports a
 * hydration mismatch (sometimes on a seemingly unrelated attribute downstream).
 *
 * This version always returns `false` for the server render and the client's
 * first paint (matching exactly), then updates from `useEffect` — which runs
 * only after hydration completes, so it can never cause a mismatch.
 */
export function useReducedMotion(): boolean {
  const [reduce, setReduce] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    // Intentional: this is the one-time read of a browser API on mount that the
    // whole hook exists for (see the SSR-safety note above). Computing it during
    // render or via a lazy useState initializer would run on the server too,
    // where matchMedia doesn't exist — trading this lint warning for a real
    // hydration-mismatch bug.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setReduce(mq.matches);
    const handler = () => setReduce(mq.matches);
    mq.addEventListener("change", handler);
    return () => mq.removeEventListener("change", handler);
  }, []);

  return reduce;
}
