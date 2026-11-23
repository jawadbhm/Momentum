import type { Metadata } from "next";
import Link from "next/link";
import { ArrowUpRight, Layers3 } from "lucide-react";
import { workflowAvailable } from "@/lib/workspace/config";
import { Evaluation } from "./evaluation";
import { Workspace } from "./workspace";
import styles from "./workspace.module.css";

export const metadata: Metadata = {
  title: "Requirements Workspace | Momentum",
  description: "Turn stakeholder notes into a scoped requirements package with decisions, a RACI, milestones and a three-agent QA review.",
};

export default async function WorkspacePage({ searchParams }: { searchParams: Promise<{ view?: string }> }) {
  const evaluation = (await searchParams).view === "evaluation";
  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <Link href="/workspace" className={styles.brand}>
            <span className={styles.logo}><Layers3 size={18} aria-hidden="true" /></span>
            <span>Momentum</span>
          </Link>
          <nav aria-label="Workspace navigation" className={styles.nav}>
            <Link href="/workspace" aria-current={evaluation ? undefined : "page"}>Workspace</Link>
            <Link href="/workspace?view=evaluation" aria-current={evaluation ? "page" : undefined}>Eval &amp; Architecture</Link>
          </nav>
          <Link href="/dashboard" className={styles.prototypeLink}>Original demo <ArrowUpRight size={14} aria-hidden="true" /></Link>
        </div>
      </header>
      <main className={styles.container}>
        {evaluation ? <Evaluation /> : <Workspace liveEnabled={workflowAvailable()} />}
      </main>
    </div>
  );
}
