"use client";

import { useState } from "react";
import { ArrowUpRight, FileText } from "lucide-react";
import demosJson from "@/lib/workspace/demos.json";
import type { Demo } from "@/lib/workspace/types";
import { OutputPackage } from "./package";
import styles from "./workspace.module.css";

const demos = demosJson as Demo[];

export function Samples() {
  const [selected, setSelected] = useState(demos[0]);

  return (
    <>
      <div className={styles.hero}>
        <div>
          <h1>Requirements archive</h1>
          <p>Explore the original sample packages and download a BRD or tracker CSV.</p>
        </div>
      </div>
      <section className={styles.scenarios} aria-label="Archived sample requests">
        <div className={styles.scenarioGrid}>
          {demos.map((demo) => (
            <button
              key={demo.id}
              type="button"
              className={styles.scenario}
              aria-pressed={selected.id === demo.id}
              onClick={() => setSelected(demo)}
            >
              <span className={styles.scenarioIcon}><FileText size={18} aria-hidden="true" /></span>
              <span className={styles.scenarioText}><strong>{demo.name}</strong><span>{demo.note}</span></span>
              <ArrowUpRight className={styles.scenarioArrow} size={16} aria-hidden="true" />
            </button>
          ))}
        </div>
      </section>
      <OutputPackage key={selected.id} result={selected.result} working={false} />
    </>
  );
}
