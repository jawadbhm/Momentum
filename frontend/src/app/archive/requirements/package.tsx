"use client";

import { useState, type ReactNode } from "react";
import { ArrowRight, Check, CircleAlert, ClipboardList, Download, FileText, ScanLine } from "lucide-react";
import { pending, QA_STATUS, saveDownload, toCsv, toMarkdown } from "@/lib/workspace/export";
import type { Change, RunResult } from "@/lib/workspace/types";
import styles from "./workspace.module.css";

const tabs = ["Requirements", "RACI", "Milestones", "Risks & handoffs", "Agent trace", "Evidence"] as const;
type ArtifactTab = typeof tabs[number];

function Table({ headings, rows, label }: { headings: string[]; rows: ReactNode[][]; label: string }) {
  if (!rows.length) return <p className={styles.muted}>None recorded.</p>;
  return (
    <div className={styles.tableScroll} tabIndex={0} role="region" aria-label={label}>
      <table className={styles.table}>
        <thead><tr>{headings.map((heading) => <th key={heading} scope="col">{heading}</th>)}</tr></thead>
        <tbody>{rows.map((row, index) =>
          <tr key={index}>{row.map((cell, column) => <td key={column}>{cell}</td>)}</tr>
        )}</tbody>
      </table>
    </div>
  );
}

function Identifier({ children }: { children: ReactNode }) {
  return <span className={styles.identifier}>{children}</span>;
}

function join(values: string[]) {
  return values.length ? values.join(", ") : "—";
}

function formatDuration(milliseconds: number) {
  return (milliseconds / 1_000).toFixed(1) + " s";
}

function Finding({ item }: { item: Change }) {
  return (
    <div className={styles.finding}>
      <div><span className={styles.badge}>{item.severity}</span> <span className={styles.identifier}>{item.section.replaceAll("_", " ")}</span></div>
      <strong>{item.defect}</strong>
      <div className={styles.change}>
        <div><small>First draft</small><p>{item.before ?? "Missing from draft"}</p></div>
        <ArrowRight size={16} aria-hidden="true" />
        <div><small>After review</small><p>{item.after ?? "Removed from package"}</p></div>
      </div>
    </div>
  );
}

function Trace({ result }: { result: RunResult }) {
  const { facts, decisions } = result.delivery.intake;
  const stages = result.telemetry?.stages;
  const elapsed = (id: string) => {
    const stage = stages?.find((item) => item.id === id);
    return stage ? formatDuration(stage.duration_ms) : null;
  };
  return (
    <div className={styles.trace}>
      <details>
        <summary><span className={styles.step}>1</span><strong>Intake &amp; Ambiguity Analyst</strong>
          <small>{facts.length} facts · {decisions.length} open decisions {elapsed("intake") && `· ${elapsed("intake")}`}</small></summary>
        <ul>{facts.map((item, index) => <li key={index}><Identifier>{item.source_id}</Identifier> {item.statement}</li>)}</ul>
        {decisions.map((item) => <p key={item.id}><Identifier>{item.id}</Identifier> {item.question}</p>)}
      </details>
      <details>
        <summary><span className={styles.step}>2</span><strong>Process &amp; Spec Architect</strong>
          <small>{result.draft?.requirements.length ?? 0} initial requirements {elapsed("spec") && `· ${elapsed("spec")}`}</small></summary>
        {result.draft && (
          <ul>{result.draft.requirements.map((item) =>
            <li key={item.id}><Identifier>{item.id}</Identifier> {item.statement}</li>)}</ul>
        )}
      </details>
      <details open>
        <summary><span className={styles.step}>3</span><strong>QA &amp; Risk Critic</strong>
          <small>{result.findings.length} revisions {elapsed("qa") && `· ${elapsed("qa")}`}</small></summary>
        {result.findings.length
          ? result.findings.map((item, index) => <Finding key={index} item={item} />)
          : <p>The critic recorded no revisions.</p>}
      </details>
      <details>
        <summary><span className={styles.step}><Check size={15} /></span><strong>Structural QA checks</strong>
          <small>{result.qa.passed}/{result.qa.total} passed</small></summary>
        <ul>{result.qa.checks.map((check) => <li key={check.name}>{check.passed ? "Pass" : "Review"} · {check.name}</li>)}</ul>
      </details>
    </div>
  );
}

function Artifact({ result, tab }: { result: RunResult; tab: ArtifactTab }) {
  const { intake, final } = result.delivery;
  switch (tab) {
    case "Requirements":
      return (
        <div className={styles.artifact}>
          <p className={styles.objective}>{final.objective}</p>
          <div className={styles.scope}>
            <div><h3>In scope</h3><ul>{final.in_scope.map((item, index) => <li key={index}>{item}</li>)}</ul></div>
            <div><h3>Out of scope</h3>{final.out_of_scope.length
              ? <ul>{final.out_of_scope.map((item, index) => <li key={index}>{item}</li>)}</ul>
              : <p className={styles.muted}>None recorded.</p>}</div>
          </div>
          <h3>Business &amp; functional requirements</h3>
          <div className={styles.requirements}>
            {final.requirements.map((item) => (
              <article className={styles.requirement} key={item.id}>
                <div className={styles.rowHead}><Identifier>{item.id}</Identifier><span className={styles.badge} data-status={item.status}>{item.status}</span></div>
                <h4>{item.statement}</h4>
                <p><strong>Acceptance</strong> {item.acceptance}</p>
                <small>Evidence {join(item.source_ids)}{item.decision_ids.length ? ` · Decisions ${join(item.decision_ids)}` : ""}</small>
              </article>
            ))}
          </div>
          <h3>Leadership decisions</h3>
          {intake.decisions.length ? (
            <div className={styles.requirements}>
              {intake.decisions.map((item) => (
                <article className={styles.requirement} key={item.id}>
                  <div className={styles.rowHead}><Identifier>{item.id}</Identifier><span className={styles.badge}>{item.category}</span></div>
                  <h4>{item.question}</h4><p>{item.issue}</p>
                  <small>Decision owner · {item.decision_owner ?? pending} · Evidence {join(item.source_ids)}</small>
                </article>
              ))}
            </div>
          ) : <p className={styles.muted}>The intake recorded no open decisions.</p>}
        </div>
      );
    case "RACI":
      return (
        <div className={styles.artifact}>
          <h3>Responsibility assignment matrix</h3>
          <Table label="RACI matrix" headings={["Requirement", "Responsible", "Accountable", "Consulted", "Informed"]}
            rows={final.raci.map((item) => [
              <Identifier key={item.requirement_id}>{item.requirement_id}</Identifier>, item.responsible ?? pending,
              item.accountable ?? pending, join(item.consulted), join(item.informed),
            ])} />
        </div>
      );
    case "Milestones":
      return (
        <div className={styles.artifact}>
          <h3>Milestone schedule</h3>
          <Table label="Milestone schedule" headings={["Milestone", "Target", "Exit criteria", "Predecessors", "Requirements", "Decisions"]}
            rows={final.milestones.map((item) => [
              <><Identifier>{item.id}</Identifier><br />{item.name}</>, item.timing ?? pending, item.exit_criteria,
              join(item.depends_on), join(item.requirement_ids), join(item.decision_ids),
            ])} />
        </div>
      );
    case "Risks & handoffs":
      return (
        <div className={styles.artifact}>
          <h3>Cross-functional dependency log</h3>
          <Table label="Dependencies" headings={["Dependency", "Receiving team", "Effect", "Requirements", "Evidence"]}
            rows={final.dependencies.map((item) => [
              <><Identifier>{item.id}</Identifier><br />{item.prerequisite}</>, item.receiving_team ?? pending,
              item.effect, join(item.requirement_ids), join(item.source_ids),
            ])} />
          <h3>Service levels</h3>
          <Table label="Service levels" headings={["Requirement", "Measure", "Target", "Evidence"]}
            rows={final.service_levels.map((item) => [item.requirement_id, item.measure, item.target ?? pending, join(item.source_ids)])} />
          <h3>Risk register</h3>
          <Table label="Risk register" headings={["Condition", "Impact", "Mitigation", "Decisions"]}
            rows={final.risks.map((item) => [item.condition, item.effect, item.mitigation, join(item.decision_ids)])} />
        </div>
      );
    case "Agent trace":
      return <div className={styles.artifact}><Trace result={result} /></div>;
    case "Evidence":
      return (
        <div className={styles.artifact}>
          <h3>Source excerpts</h3>
          <div className={styles.requirements}>
            {Object.entries(result.excerpts).map(([id, item]) => (
              <article key={id} className={styles.requirement}>
                <div className={styles.rowHead}><Identifier>{id}</Identifier><span className={styles.badge}>{item.origin}</span></div>
                <p>{item.text}</p>
              </article>
            ))}
          </div>
        </div>
      );
  }
}

export function OutputPackage({ result, working }: { result: RunResult | null; working: boolean }) {
  const [tab, setTab] = useState<ArtifactTab>("Requirements");
  if (working || !result) {
    return (
      <section id="requirements-package" className={styles.empty} aria-live="polite">
        <span className={styles.emptyIcon}>{working ? <ScanLine size={24} /> : <ClipboardList size={24} />}</span>
        <h2>{working ? "Generating the requirements package" : "Requirements package"}</h2>
        <p>{working ? "Intake, drafting, and QA are running in sequence." : "Choose a sample or run your source text to view the package."}</p>
      </section>
    );
  }

  const { final } = result.delivery;
  const { telemetry, qa } = result;
  const firstChange = result.findings.find((item) => item.severity === "blocker") ?? result.findings[0];
  const released = qa.status !== "review_required";
  const base = final.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 75) || "requirements";
  return (
    <section id="requirements-package" className={styles.output} aria-label="Requirements package">
      <div className={styles.outputTop}>
        <div className={styles.outputTitle}>
          <div><div className={styles.kicker}>{result.mode === "sample" ? "Sample replay" : "Live Bedrock run"}</div><h2>{final.title}</h2></div>
          <span className={styles.badge} data-status={qa.status}><span className={styles.dot} />{QA_STATUS[qa.status]}</span>
        </div>
        <div className={styles.telemetry}>
          <div><small>Runtime</small><strong>{telemetry ? formatDuration(telemetry.duration_ms) : "—"}</strong></div>
          <div><small>Est. token cost</small><strong>{telemetry?.estimated_cost_usd != null ? `$${telemetry.estimated_cost_usd.toFixed(5)}` : "—"}</strong></div>
          <div><small>QA checks passed</small><strong>{qa.passed}<span> / {qa.total}</span></strong></div>
        </div>
        {telemetry && (
          <p className={styles.tokenMeta}>{telemetry.model_id} · {telemetry.input_tokens?.toLocaleString("en-US") ?? "—"} input / {telemetry.output_tokens?.toLocaleString("en-US") ?? "—"} output tokens</p>
        )}
        {firstChange && (
          <div className={styles.qaCallout}>
            <CircleAlert size={18} aria-hidden="true" />
            <div><strong>QA correction</strong><p>{firstChange.defect}</p></div>
            <button type="button" className={styles.textButton} onClick={() => {
              setTab("Agent trace");
              requestAnimationFrame(() => document.getElementById("package-artifact-navigation")?.scrollIntoView({ block: "nearest" }));
            }}>View trace <ArrowRight size={14} aria-hidden="true" /></button>
          </div>
        )}
        <div className={styles.outputActions}>
          <button type="button" className={styles.outlineButton} disabled={!released}
            onClick={() => saveDownload(`momentum-${base}.md`, toMarkdown(result), "text/markdown;charset=utf-8")}>
            <FileText size={15} aria-hidden="true" /> BRD Markdown
          </button>
          <button type="button" className={styles.outlineButton} disabled={!released}
            onClick={() => saveDownload(`momentum-${base}.csv`, "\uFEFF" + toCsv(result), "text/csv;charset=utf-8")}>
            <Download size={15} aria-hidden="true" /> Tracker CSV
          </button>
          {!released && <span className={styles.muted}>Resolve the failed checks to export.</span>}
        </div>
      </div>
      <nav id="package-artifact-navigation" className={styles.artifactTabs} aria-label="Package sections">
        {tabs.map((item) => (
          <button key={item} type="button" aria-pressed={tab === item} onClick={() => setTab(item)}>{item}</button>
        ))}
      </nav>
      <Artifact result={result} tab={tab} />
    </section>
  );
}
