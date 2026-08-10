"use client";

import { AnimatePresence, motion } from "framer-motion";
import { useSwarmStore } from "@/lib/store";
import HeroScreen from "@/components/screens/HeroScreen";
import WorkingScreen from "@/components/screens/WorkingScreen";
import ResultsScreen from "@/components/screens/ResultsScreen";

export default function Home() {
  const screen = useSwarmStore((s) => s.screen);

  return (
    <main className="relative flex-1 overflow-hidden">
      <AnimatePresence mode="wait">
        {screen === "hero" && (
          <motion.div
            key="hero"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            className="absolute inset-0"
          >
            <HeroScreen />
          </motion.div>
        )}
        {screen === "working" && (
          <motion.div
            key="working"
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            className="absolute inset-0"
          >
            <WorkingScreen />
          </motion.div>
        )}
        {screen === "results" && (
          <motion.div
            key="results"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            className="absolute inset-0 overflow-y-auto"
          >
            <ResultsScreen />
          </motion.div>
        )}
      </AnimatePresence>
    </main>
  );
}
