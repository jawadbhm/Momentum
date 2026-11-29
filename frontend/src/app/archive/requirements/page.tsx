import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft, Layers3 } from "lucide-react";
import { Evaluation } from "./evaluation";
import { Samples } from "./samples";
import styles from "./workspace.module.css";

export const metadata: Metadata = { title: "Requirements archive | Momentum" };

export default async function RequirementsArchive({
  searchParams,
}: {
  searchParams: Promise<{ view?: string }>;
}) {
  const evaluation = (await searchParams).view === "evaluation";
  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <Link href="/workspace" className={styles.brand}>
            <span className={styles.logo}><Layers3 size={18} aria-hidden="true" /></span>
            Momentum
          </Link>
          <nav aria-label="Archive navigation" className={styles.nav}>
            <Link href="/archive/requirements" aria-current={evaluation ? undefined : "page"}>Samples</Link>
            <Link href="/archive/requirements?view=evaluation" aria-current={evaluation ? "page" : undefined}>
              Archived evaluation
            </Link>
          </nav>
          <Link href="/workspace" className={styles.prototypeLink}><ArrowLeft size={14} aria-hidden="true" /> Workspace</Link>
        </div>
      </header>
      <main className={styles.container}>
        {evaluation ? <Evaluation /> : <Samples />}
      </main>
    </div>
  );
}
