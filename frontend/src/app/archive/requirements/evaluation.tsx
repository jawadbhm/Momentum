import { ArrowRight, ClipboardList, FileCheck2, ShieldCheck } from "lucide-react";
import summary from "@/lib/workspace/benchmark-summary.json";
import type { Scorecard } from "@/lib/workspace/types";
import styles from "./workspace.module.css";

const scorecard: Scorecard = summary as Scorecard;
const metrics = [
  { label: "Requirement completeness", key: "requirement_completeness", form: "pct", rule: "Case criteria matched in grounded requirements and documented exclusions." },
  { label: "Ambiguity detection", key: "ambiguity_detection", form: "pct", rule: "Expected gaps matched in targeted clarification questions." },
  { label: "Unsupported commitments ↓", key: "unsupported_assumption_rate", form: "pct", rule: "Share of paired cases triggering at least one predefined unsupported commitment." },
  { label: "Schema validity", key: "schema_validity", form: "pct", rule: "Valid structured packages divided by all attempts, including failed runs." },
  { label: "Structural QA pass rate", key: "structural_qa_pass_rate", form: "pct", rule: "Share of paired cases passing the same five deterministic checks." },
  { label: "Median / p95 runtime", key: "p50_latency_ms", form: "latency", rule: "Elapsed workflow time across successful runs." },
  { label: "Mean estimated token cost", key: "mean_cost_usd", form: "cost", rule: "Provider-reported tokens multiplied by configured model rates." },
] as const;

function display(arm: NonNullable<Scorecard["arms"]>["baseline"] | undefined, metric: typeof metrics[number]) {
  const value = arm?.[metric.key];
  if (value == null) return "—";
  if (metric.form === "pct") return `${(value * 100).toFixed(1)}%`;
  if (metric.form === "cost") return `$${value.toFixed(5)}`;
  const p95 = arm?.p95_latency_ms;
  return `${(value / 1_000).toFixed(1)} s / ${p95 == null ? "—" : `${(p95 / 1_000).toFixed(1)} s`}`;
}

export function Evaluation() {
  const { arms, case_count, domains, paired_cases } = scorecard;
  const state = { pending: "Awaiting live benchmark", incomplete: "Partial live results", complete: "Benchmark complete" }[scorecard.status];
  const stages = [
    { title: "Intake & Ambiguity Analyst", text: "Extracts evidence and surfaces stakeholder decisions.", icon: ClipboardList },
    { title: "Process & Spec Architect", text: "Drafts the requirements package and delivery artifacts.", icon: FileCheck2 },
    { title: "QA & Risk Critic", text: "Reviews the draft against the source and records corrections.", icon: ShieldCheck },
  ];
  return (
    <>
      <section className={styles.hero}>
        <div>
          <h1>Eval &amp; Architecture</h1>
          <p>A paired benchmark for the three-agent workflow and a single-prompt business analyst using the same Bedrock model.</p>
        </div>
      </section>
      <section className={styles.architecture} aria-label="Three-agent architecture">
        {stages.map((stage, index) => (
          <div className={styles.architectureStage} key={stage.title}>
            <span className={styles.scenarioIcon}><stage.icon size={20} aria-hidden="true" /></span>
            <div><h2>{stage.title}</h2><p>{stage.text}</p></div>
            {index < stages.length - 1 && <ArrowRight className={styles.architectureArrow} size={16} aria-hidden="true" />}
          </div>
        ))}
      </section>
      <section className={styles.scorecard} aria-labelledby="scorecard-title">
        <div className={styles.scorecardHead}>
          <div><h2 id="scorecard-title">Benchmark scorecard</h2>
            <p>{case_count} synthetic requests across {domains.length} operational domains · {paired_cases}/{case_count} paired cases scored</p>
          </div>
          <span className={styles.badge} data-status={scorecard.status === "complete" ? "passed" : "decisions_pending"}><span className={styles.dot} />{state}</span>
        </div>
        <div className={styles.tableScroll} role="region" aria-label="Baseline and workflow scores" tabIndex={0}>
          <table className={styles.table}>
            <thead><tr><th scope="col">Metric</th><th scope="col">Single prompt</th><th scope="col">Three agents</th></tr></thead>
            <tbody>
              {metrics.map((metric) => (
                <tr key={metric.key}>
                  <th scope="row"><strong>{metric.label}</strong><small>{metric.rule}</small></th>
                  <td>{display(arms?.baseline, metric)}</td>
                  <td>{display(arms?.workflow, metric)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {scorecard.run_date && <p className={styles.scorecardNote}>{scorecard.run_date} · {scorecard.model_id} · {scorecard.region} · Strands {scorecard.sdk_version}</p>}
      </section>
      <div className={styles.evalFoot}>
        <section><h2>Rubric &amp; controls</h2>
          <p>Both arms receive the same source and follow-up and must return the same delivery schema. The runner alternates arm order and scores expected concepts and seeded unsupported commitments with case-specific rules.</p>
          <p>The benchmark uses synthetic cases and rule-based scoring. Matching can miss paraphrases and unsupported claims beyond the seeded list.</p>
        </section>
        <section><h2>Runtime architecture</h2>
          <p>Next.js invokes a dedicated AWS Lambda. Three sequential Strands SDK agents use Amazon Bedrock and hand off typed artifacts. Five structural checks gate document and tracker export.</p>
          <p>Token cost uses reported usage and model rates. The estimate covers model inference.</p>
        </section>
      </div>
    </>
  );
}
