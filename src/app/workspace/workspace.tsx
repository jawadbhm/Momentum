"use client";

import { useRef, useState, type ChangeEvent, type FormEvent } from "react";
import { ArrowUpRight, Check, FileUp, GitPullRequest, ListChecks, UsersRound, WandSparkles } from "lucide-react";
import { MAX_FOLLOWUP_LENGTH, MAX_SOURCE_LENGTH, MIN_SOURCE_LENGTH } from "@/lib/workspace/config";
import demosJson from "@/lib/workspace/demos.json";
import type { Demo, RunResult } from "@/lib/workspace/types";
import { OutputPackage } from "./package";
import { PilotFeedback } from "./pilot";
import styles from "./workspace.module.css";

const demos = demosJson as Demo[];
const scenarioIcons = [GitPullRequest, UsersRound, ListChecks];

export function Workspace({ liveEnabled }: { liveEnabled: boolean }) {
  const [source, setSource] = useState(demos[0].source);
  const [followup, setFollowup] = useState("");
  const [accessCode, setAccessCode] = useState("");
  const [selected, setSelected] = useState<string | null>(demos[0].id);
  const [result, setResult] = useState<RunResult | null>(demos[0].result);
  const [working, setWorking] = useState(false);
  const [error, setError] = useState("");
  const [fileName, setFileName] = useState("");
  const [pilotActive, setPilotActive] = useState(false);
  const [pilotSeconds, setPilotSeconds] = useState<number | null>(null);
  const pilotStart = useRef<number | null>(null);
  const upload = useRef<HTMLInputElement>(null);

  function loadSample(demo: Demo) {
    setSource(demo.source);
    setFollowup("");
    setFileName("");
    setSelected(demo.id);
    setResult(demo.result);
    setError("");
    stopPilot();
    if (window.matchMedia("(max-width: 690px)").matches) {
      requestAnimationFrame(() => document.getElementById("requirements-package")?.scrollIntoView());
    }
  }

  function updateSource(value: string, name = "") {
    setSource(value);
    setFileName(name);
    setSelected(null);
    setResult(null);
    setError("");
  }

  function stopPilot() {
    pilotStart.current = null;
    setPilotActive(false);
    setPilotSeconds(null);
  }

  function startPilot() {
    updateSource("");
    setFollowup("");
    setPilotSeconds(null);
    pilotStart.current = performance.now();
    setPilotActive(true);
  }

  async function uploadSource(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    if (!/\.(txt|md)$/i.test(file.name)) {
      setError("Choose a plain-text (.txt) or Markdown (.md) file.");
      return;
    }
    if (file.size > MAX_SOURCE_LENGTH * 4) {
      setError("Use a document with up to 25,000 characters.");
      return;
    }
    try {
      const contents = (await file.text()).trim();
      if (contents.length < MIN_SOURCE_LENGTH || contents.length > MAX_SOURCE_LENGTH) {
        setError("Use a document with 30–25,000 characters of text.");
        return;
      }
      updateSource(contents, file.name);
      setFollowup("");
    } catch {
      setError("The file could not be read. Paste its text or choose another file.");
    }
  }

  async function run(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!liveEnabled || working || source.trim().length < MIN_SOURCE_LENGTH) return;
    setWorking(true);
    setError("");
    try {
      const response = await fetch("/api/workspace/run", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Momentum-Access-Code": accessCode.trim() },
        body: JSON.stringify({ source, clarification: followup }),
      });
      const payload = await response.json() as RunResult & { error?: string };
      if (!response.ok || payload.mode !== "live") {
        throw new Error(payload.error ?? "The live run could not finish. Try again.");
      }
      setResult(payload);
      if (pilotStart.current !== null && payload.qa.status !== "review_required" && pilotSeconds === null) {
        setPilotSeconds(Math.max(0.1, Math.round((performance.now() - pilotStart.current) / 100) / 10));
      }
    } catch (failure) {
      setError(failure instanceof Error && !(failure instanceof SyntaxError)
        ? failure.message
        : "The live run could not finish. Try again.");
    } finally {
      setWorking(false);
    }
  }

  return (
    <>
      <section className={styles.hero}>
        <div>
          <h1>Requirements workspace</h1>
          <p>Turn stakeholder notes into a requirements brief, ownership matrix, and delivery plan with an independent QA pass.</p>
        </div>
        <div className={styles.recognition}><span /> Amazon 10,000 AIdeas Semifinalist</div>
      </section>

      <section className={styles.scenarios} aria-label="Sample scenarios">
        <div className={styles.scenarioHeading}><h2>Try a sample</h2><span>Illustrative replays</span></div>
        <div className={styles.scenarioGrid}>
          {demos.map((demo, index) => {
            const Icon = scenarioIcons[index];
            return (
              <button key={demo.id} type="button" onClick={() => loadSample(demo)} aria-pressed={selected === demo.id}
                className={styles.scenario} disabled={working}>
                <span className={styles.scenarioIcon}><Icon size={19} aria-hidden="true" /></span>
                <span className={styles.scenarioText}><small>{demo.area}</small><strong>{demo.name}</strong><span>{demo.note}</span></span>
                <span className={styles.scenarioArrow}>{selected === demo.id ? <Check size={16} /> : <ArrowUpRight size={16} />}</span>
              </button>
            );
          })}
        </div>
      </section>

      <div className={styles.columns}>
        <section className={styles.sourcePanel} aria-labelledby="source-heading">
          <div className={styles.panelHeading}>
            <div><h2 id="source-heading">Stakeholder request</h2><p>Paste an email, thread, or transcript.</p></div>
            <button type="button" className={styles.outlineButton} onClick={() => upload.current?.click()} disabled={working}>
              <FileUp size={15} aria-hidden="true" /> Upload
            </button>
            <input ref={upload} type="file" accept=".txt,.md,text/plain,text/markdown" hidden onChange={uploadSource} />
          </div>
          <form onSubmit={run} className={styles.sourceForm}>
            <label htmlFor="stakeholder-text" className={styles.srOnly}>Stakeholder source text</label>
            <textarea id="stakeholder-text" placeholder="Paste anonymized workplace notes…" maxLength={MAX_SOURCE_LENGTH}
              value={source} onChange={(event) => updateSource(event.target.value)} disabled={working} rows={11} spellCheck={false} />
            <div className={styles.fieldMeta}>
              <span>{fileName || "Text or Markdown"}</span>
              <span>{source.length.toLocaleString("en-US")} / 25,000</span>
            </div>

            <details className={styles.followup}>
              <summary>Stakeholder follow-up <small>Optional</small></summary>
              <label htmlFor="followup-text" className={styles.srOnly}>Stakeholder follow-up</label>
              <textarea id="followup-text" rows={4} value={followup} maxLength={MAX_FOLLOWUP_LENGTH} disabled={working}
                onChange={(event) => setFollowup(event.target.value)}
                placeholder="Paste decisions, approvals, or answers to the open questions." />
            </details>

            {liveEnabled && (
              <label className={styles.fieldLabel}>Live-run access code
                <input aria-label="Live-run access code" type="password" autoComplete="off" maxLength={256} required
                  value={accessCode} onChange={(event) => setAccessCode(event.target.value)} disabled={working} />
              </label>
            )}
            {error && <p className={styles.error} role="alert">{error}</p>}
            <button type="submit" className={styles.primaryButton}
              disabled={!liveEnabled || working || source.trim().length < MIN_SOURCE_LENGTH}>
              <WandSparkles size={16} aria-hidden="true" /> {working ? "Agents running…" : "Generate live requirements"}
            </button>
            <p className={styles.formHelp} role="status">
              {liveEnabled ? "Live runs send your text to Amazon Bedrock. Use anonymized material." : "Live Bedrock runs are awaiting connection."}
            </p>
          </form>
          {liveEnabled && <PilotFeedback active={pilotActive} seconds={pilotSeconds} busy={working} start={startPilot} stop={stopPilot} />}
        </section>
        <OutputPackage key={selected ?? (result?.delivery.final.title || "new")} result={result} working={working} />
      </div>
    </>
  );
}
