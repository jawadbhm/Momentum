"use client";

import type { FormEvent } from "react";
import { saveDownload } from "@/lib/workspace/export";
import styles from "./workspace.module.css";

export function PilotFeedback({ active, seconds, busy, start, stop }: {
  active: boolean;
  seconds: number | null;
  busy: boolean;
  start: () => void;
  stop: () => void;
}) {
  function download(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const code = String(fields.get("code")).trim().toUpperCase();
    const manual = Number(fields.get("manual"));
    if (!/^[A-Z0-9-]{3,24}$/.test(code) || !Number.isFinite(manual) || manual <= 0 || seconds === null) return;
    const feedback = {
      schema: 1,
      participant_code: code,
      manual_minutes: manual,
      ai_draft_seconds: seconds,
      usability: fields.get("usability"),
    };
    saveDownload(`momentum-pilot-${code}.json`, JSON.stringify(feedback, null, 2), "application/json");
  }

  return (
    <details className={styles.pilot}>
      <summary>Pilot feedback</summary>
      {!active && (
        <>
          <p>Have your anonymized request and measured manual draft time ready. Starting clears the editor and begins the live draft timer.</p>
          <button type="button" className={styles.outlineButton} onClick={start} disabled={busy}>Start timed pilot</button>
        </>
      )}
      {active && seconds === null && <p role="status">Timer started. Paste your request and generate a live draft.</p>}
      {active && seconds !== null && (
        <form onSubmit={download} className={styles.pilotForm}>
          <p>First QA-valid draft in <strong>{(seconds / 60).toFixed(2)} min</strong>.</p>
          <label className={styles.fieldLabel}>Participant code
            <input name="code" placeholder="P07" required pattern="[A-Za-z0-9\-]{3,24}" maxLength={24} />
          </label>
          <label className={styles.fieldLabel}>Measured manual draft time (minutes)
            <input type="number" name="manual" min={0.1} step="any" required />
          </label>
          <label className={styles.fieldLabel}>Output usability
            <select name="usability" defaultValue="" required>
              <option value="" disabled>Choose a rating</option>
              <option value="ready">Ready to share as-is</option>
              <option value="minor_edits">Ready to share with minor edits</option>
              <option value="major_rework">Needs substantial rework</option>
              <option value="unusable">Unusable</option>
            </select>
          </label>
          <button type="submit" className={styles.outlineButton}>Download anonymous feedback</button>
        </form>
      )}
      {active && <button type="button" className={styles.textButton} onClick={stop} disabled={busy}>End pilot session</button>}
    </details>
  );
}
