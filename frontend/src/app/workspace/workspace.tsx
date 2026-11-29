"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  Activity, ArrowRight, BriefcaseBusiness, Check, ClipboardList, Code2, Copy, FileText,
  Layers3, LoaderCircle, MessageSquareText, RadioTower, RotateCcw, Send,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  MomentumError, streamRun, type ActionableSpec, type AmbiguityAnalysis, type MomentumEvent, type Phase,
  type RunTrace,
} from "@/lib/momentum/api";
import styles from "./workspace.module.css";

const requestLimit = 8_000;
const answerLimit = 1_000;

const presets = [
  {
    title: "Vague exec request",
    icon: BriefcaseBusiness,
    request: "Can you pull together something on hiring for the leadership meeting? Keep it tight, please.",
    context: "The COO needs a one-page brief by Tuesday at 10 a.m. MT. Cover Denver warehouse hires only.",
  },
  {
    title: "Underspecified feature spec",
    icon: Code2,
    request: "We need a way for customers to export their reports. Can we get this into the next release?",
    context: "The first release is CSV only, for workspace admins. Cap each export at 50,000 rows.",
  },
  {
    title: "Chaotic ops escalation",
    icon: RadioTower,
    request: "Orders are stuck again and Support is getting hammered. Need an update to get everyone aligned ASAP.",
    context: "The EU checkout queue is affected. Operations owns the update and the next check-in is at 16:00 UTC.",
  },
] as const;

const phaseLabels: Record<Phase, string> = {
  analyzing: "Analyzing request",
  awaiting_answers: "Awaiting clarification",
  synthesizing: "Drafting your plan",
  completed: "Plan ready",
  failed: "Run interrupted",
};

type WorkspaceState = {
  phase: Phase | "idle";
  runId?: string;
  trace?: RunTrace;
  analysis?: AmbiguityAnalysis;
  questions: string[];
  preview: Partial<ActionableSpec>;
  spec?: ActionableSpec;
  error?: string;
};

const initial: WorkspaceState = { phase: "idle", questions: [], preview: {} };

function applyEvent(state: WorkspaceState, { kind, data }: MomentumEvent): WorkspaceState {
  const next = {
    ...state,
    runId: data.run_id,
    trace: data.trace,
    phase: data.trace.state_transitions.at(-1)?.state ?? state.phase,
  };

  switch (kind) {
    case "analysis":
      return { ...next, analysis: data.analysis };
    case "clarification":
      return { ...next, questions: data.questions };
    case "spec_delta":
      return { ...next, preview: data.preview };
    case "spec":
      return { ...next, spec: data.spec };
    case "error":
      return { ...next, error: data.message, phase: "failed" };
    default:
      return next;
  }
}

function planText(spec: ActionableSpec) {
  return [
    spec.objective,
    "Confirmed constraints",
    ...spec.confirmed_constraints.map((item) => `- ${item}`),
    "Execution steps",
    ...spec.execution_steps.map((item, index) => `${index + 1}. ${item}`),
    "Open risks",
    ...spec.open_risks.map((item) => `- ${item}`),
  ].join("\n");
}

function CopyButton({ text, label }: { text?: string; label: string }) {
  const [copied, setCopied] = useState(false);
  const [failed, setFailed] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => () => {
    if (timer.current) clearTimeout(timer.current);
  }, []);

  async function copy() {
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setFailed(false);
      if (timer.current) clearTimeout(timer.current);
      timer.current = setTimeout(() => setCopied(false), 1_600);
    } catch {
      setFailed(true);
    }
  }

  return (
    <div className={styles.copyControl}>
      <Button type="button" variant="outline" size="sm" onClick={copy} aria-label={label} disabled={!text}>
        {copied ? <Check aria-hidden="true" /> : <Copy aria-hidden="true" />}
        {copied ? "Copied" : "Copy"}
      </Button>
      {failed && <span role="status">Clipboard unavailable</span>}
    </div>
  );
}

function TraceInspector({ state }: { state: WorkspaceState }) {
  const { trace, analysis, spec } = state;
  return (
    <Dialog>
      <DialogTrigger
        render={<Button type="button" variant="outline" className={styles.traceButton} />}
      >
        <Activity aria-hidden="true" /> Inspect Trace
      </DialogTrigger>
      <DialogContent className={styles.traceDrawer}>
        <DialogTitle className={styles.drawerTitle}>Run trace</DialogTitle>
        <DialogDescription className={styles.drawerDescription}>
          {trace?.model_id ?? "Run a request to inspect its trace."}
        </DialogDescription>
        {trace && (
          <div className={styles.drawerBody}>
            <dl className={styles.traceStats}>
              <div><dt>Input tokens</dt><dd>{trace.input_tokens?.toLocaleString() ?? "—"}</dd></div>
              <div><dt>Output tokens</dt><dd>{trace.output_tokens?.toLocaleString() ?? "—"}</dd></div>
              <div><dt>Synthesis first token</dt><dd>{trace.synthesis_ttft_ms == null ? "—" : `${trace.synthesis_ttft_ms} ms`}</dd></div>
            </dl>
            <section className={styles.traceSection}>
              <h3>Stage latency</h3>
              {Object.entries(trace.stage_timings_ms).length ? (
                <dl className={styles.traceRows}>
                  {Object.entries(trace.stage_timings_ms).map(([stage, ms]) => (
                    <div key={stage}><dt>{stage}</dt><dd>{ms.toLocaleString()} ms</dd></div>
                  ))}
                </dl>
              ) : <p>Timing will appear as each stage completes.</p>}
            </section>
            <section className={styles.traceSection}>
              <h3>State transitions</h3>
              <ol className={styles.traceRows}>
                {trace.state_transitions.map(({ state, elapsed_ms }, index) => (
                  <li key={`${state}-${index}`}><span>{phaseLabels[state]}</span><span>+{elapsed_ms.toLocaleString()} ms</span></li>
                ))}
              </ol>
            </section>
            <section className={styles.traceSection}>
              <h3>AmbiguityAnalysis</h3>
              {analysis ? <pre>{JSON.stringify(analysis, null, 2)}</pre> : <p>Awaiting analysis.</p>}
            </section>
            <section className={styles.traceSection}>
              <h3>ActionableSpec</h3>
              {spec ? <pre>{JSON.stringify(spec, null, 2)}</pre> : <p>Awaiting a validated plan.</p>}
            </section>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}

function Output({ state }: { state: WorkspaceState }) {
  const { preview, spec, phase } = state;
  const draft = spec ?? preview;
  const hasPreview = Object.keys(draft).length > 0;
  const isStreaming = phase === "synthesizing";
  const showOutput = Boolean(spec || isStreaming && hasPreview);

  return (
    <Card className={styles.output} aria-labelledby="output-heading">
      <header className={styles.panelHeading}>
        <div className={styles.panelTitle}>
          <ClipboardList aria-hidden="true" />
          <h2 id="output-heading">Output</h2>
        </div>
        {phase !== "idle" && (
          <span className={styles.phase} data-phase={phase} role="status">
            <span aria-hidden="true" /> {phaseLabels[phase]}
          </span>
        )}
      </header>
      <Tabs defaultValue="plan" className={styles.tabs}>
        <TabsList aria-label="Output format" className={styles.tabList}>
          <TabsTrigger value="plan"><FileText aria-hidden="true" /> Execution Plan</TabsTrigger>
          <TabsTrigger value="reply"><MessageSquareText aria-hidden="true" /> Stakeholder Reply</TabsTrigger>
        </TabsList>
        <TabsContent value="plan" className={styles.tabContent}>
          {showOutput ? (
            <article className={styles.spec}>
              <div className={styles.specHeader}>
                <h3>{draft.objective || "Drafting the objective…"}</h3>
                <CopyButton key={state.runId} text={spec ? planText(spec) : undefined} label="Copy execution plan" />
              </div>
              {Boolean(draft.confirmed_constraints?.length) && (
                <section><h4>Confirmed constraints</h4><ul>{draft.confirmed_constraints?.map(
                  (item, index) => <li key={index}>{item}</li>
                )}</ul></section>
              )}
              {Boolean(draft.execution_steps?.length) && (
                <section><h4>Execution steps</h4><ol>{draft.execution_steps?.map(
                  (item, index) => <li key={index}>{item}</li>
                )}</ol></section>
              )}
              {Boolean(draft.open_risks?.length) && (
                <section><h4>Open risks</h4><ul>{draft.open_risks?.map(
                  (item, index) => <li key={index}>{item}</li>
                )}</ul></section>
              )}
            </article>
          ) : <OutputStatus phase={phase} />}
        </TabsContent>
        <TabsContent value="reply" className={styles.tabContent}>
          {showOutput && draft.stakeholder_message ? (
            <article className={styles.spec}>
              <div className={styles.specHeader}>
                <h3>Stakeholder reply</h3>
                <CopyButton key={state.runId} text={spec?.stakeholder_message} label="Copy stakeholder reply" />
              </div>
              <p className={styles.reply}>{draft.stakeholder_message}</p>
            </article>
          ) : <OutputStatus phase={phase} />}
        </TabsContent>
      </Tabs>
    </Card>
  );
}

function OutputStatus({ phase }: { phase: WorkspaceState["phase"] }) {
  const busy = phase === "analyzing" || phase === "synthesizing";
  const label = phase === "awaiting_answers" ? "Answer the clarification questions to continue."
    : phase === "failed" ? "Analyze the request again to retry."
    : busy ? phaseLabels[phase] : "Analyze a request to see the result here.";
  return (
    <div className={styles.empty}>
      <span className={styles.emptyIcon}>
        {busy ? <LoaderCircle className={styles.spinner} aria-hidden="true" /> : <Layers3 aria-hidden="true" />}
      </span>
      <p>{label}</p>
    </div>
  );
}

export function Workspace() {
  const [request, setRequest] = useState("");
  const [selected, setSelected] = useState<(typeof presets)[number]>();
  const [answers, setAnswers] = useState<string[]>([]);
  const [state, setState] = useState<WorkspaceState>(initial);
  const active = useRef<AbortController | null>(null);
  const isBusy = state.phase === "analyzing" || state.phase === "synthesizing";

  useEffect(() => () => active.current?.abort(), []);

  function reset() {
    active.current?.abort();
    active.current = null;
    setState(initial);
    setAnswers([]);
  }

  async function submit(path: string, body: { request: string } | { answers: string[] }) {
    if (active.current) return;
    const controller = new AbortController();
    active.current = controller;
    const starting = "request" in body;
    const previous = state;
    setState((current) => starting
      ? { ...initial, phase: "analyzing" }
      : { ...current, phase: "synthesizing", error: undefined });
    if (starting) setAnswers([]);

    try {
      await streamRun(path, body, (event) => {
        if (active.current !== controller) return;
        if (event.kind === "clarification") {
          setAnswers(event.data.questions.map(() => ""));
        }
        setState((current) => applyEvent(current, event));
      }, controller.signal);
    } catch (error) {
      if (controller.signal.aborted || active.current !== controller) return;
      const detail = error instanceof MomentumError ? error.message : "Could not reach Momentum. Try again.";
      const errorTrace = error instanceof MomentumError ? error.trace : undefined;
      const code = error instanceof MomentumError ? error.code : undefined;
      const retryAnswers = !starting && previous.questions.length > 0
        && (code == null || code === "answer_count" || code === "run_busy");
      setState((current) => ({
        ...current,
        trace: errorTrace ?? current.trace,
        phase: retryAnswers ? "awaiting_answers" : "failed",
        error: detail,
      }));
    } finally {
      if (active.current === controller) active.current = null;
    }
  }

  return (
    <div className={styles.shell}>
      <header className={styles.topbar}>
        <div className={styles.topInner}>
          <Link href="/workspace" className={styles.brand}>
            <span><Layers3 size={19} aria-hidden="true" /></span>
            Momentum
          </Link>
          <TraceInspector state={state} />
        </div>
      </header>

      <main className={styles.container}>
        <div className={styles.hero}>
          <h1>Turn requests into plans.</h1>
          <p>Start with a workplace message. Momentum clarifies the gaps and drafts a plan and reply.</p>
        </div>

        <div className={styles.columns}>
          <Card className={styles.request} aria-labelledby="request-heading">
            <header className={styles.panelHeading}>
              <div className={styles.panelTitle}>
                <MessageSquareText aria-hidden="true" />
                <h2 id="request-heading">Request</h2>
              </div>
              {state.phase !== "idle" && (
                <Button type="button" variant="ghost" size="sm" onClick={reset}>
                  <RotateCcw aria-hidden="true" /> Start over
                </Button>
              )}
            </header>

            <div className={styles.requestBody}>
              <div className={styles.presets} role="group" aria-label="Messy request presets">
                {presets.map((preset) => (
                  <Button
                    key={preset.title}
                    type="button"
                    variant="outline"
                    className={styles.preset}
                    aria-pressed={selected === preset}
                    disabled={isBusy}
                    onClick={() => {
                      setSelected(preset);
                      setRequest(preset.request);
                      void submit("/analyze", { request: preset.request });
                    }}
                  >
                    <preset.icon aria-hidden="true" />
                    <span>{preset.title}</span>
                    <ArrowRight className={styles.presetArrow} aria-hidden="true" />
                  </Button>
                ))}
              </div>
              <form className={styles.requestForm} onSubmit={(event) => {
                event.preventDefault();
                if (request.trim()) void submit("/analyze", { request: request.trim() });
              }}>
                <label htmlFor="request-text">Workplace request</label>
                <textarea
                  id="request-text"
                  placeholder="Paste a Slack message, feature request, or operations ticket…"
                  value={request}
                  maxLength={requestLimit}
                  rows={5}
                  disabled={isBusy}
                  onChange={(event) => {
                    setSelected(undefined);
                    setRequest(event.target.value);
                    if (state.phase !== "idle") reset();
                  }}
                />
                <div className={styles.formFooter}>
                  <span>Use anonymized text.</span>
                  <Button type="submit" size="lg" className={styles.primary} disabled={isBusy || !request.trim()}>
                    {state.phase === "analyzing" ? <LoaderCircle className={styles.spinner} aria-hidden="true" /> : <ArrowRight aria-hidden="true" />}
                    Analyze request
                  </Button>
                </div>
              </form>

              {state.phase === "awaiting_answers" && state.runId && (
                <form className={styles.clarifications} onSubmit={(event) => {
                  event.preventDefault();
                  void submit(`/runs/${state.runId}/answers`, { answers });
                }}>
                  <h3>Clarify the request</h3>
                  {selected && <details className={styles.context}><summary>Sample context</summary><p>{selected.context}</p></details>}
                  {state.questions.map((question, index) => (
                    <div className={styles.answer} key={question}>
                      <label htmlFor={`answer-${index}`}>{question}</label>
                      <input
                        id={`answer-${index}`}
                        type="text"
                        maxLength={answerLimit}
                        placeholder="Optional answer"
                        value={answers[index] ?? ""}
                        onChange={(event) => setAnswers((items) => items.map(
                          (answer, i) => i === index ? event.target.value : answer
                        ))}
                      />
                    </div>
                  ))}
                  <Button type="submit" size="lg" className={styles.primary}>
                    <Send aria-hidden="true" /> Draft plan
                  </Button>
                </form>
              )}
              {state.error && <p className={styles.error} role="alert">{state.error}</p>}
            </div>
          </Card>

          <Output state={state} />
        </div>

        <footer className={styles.footer}>
          <Link href="/archive/requirements">Requirements archive <ArrowRight size={14} aria-hidden="true" /></Link>
        </footer>
      </main>
    </div>
  );
}
