export type AmbiguityAnalysis = {
  is_ambiguous: boolean;
  ambiguity_score: number;
  detected_gaps: string[];
  clarifying_questions: string[];
};

export type ActionableSpec = {
  objective: string;
  confirmed_constraints: string[];
  execution_steps: string[];
  open_risks: string[];
  stakeholder_message: string;
};

export type Phase = "analyzing" | "awaiting_answers" | "synthesizing" | "completed" | "failed";

export type RunTrace = {
  model_id: string;
  stage_timings_ms: Record<string, number>;
  input_tokens: number | null;
  output_tokens: number | null;
  usage_complete: boolean;
  state_transitions: { state: Phase; elapsed_ms: number }[];
  synthesis_ttft_ms: number | null;
};

type Envelope = { run_id: string; trace: RunTrace };
type EventData = {
  trace: Envelope;
  analysis: Envelope & { analysis: AmbiguityAnalysis };
  clarification: Envelope & { questions: string[] };
  spec_delta: Envelope & { delta: string; preview: Partial<ActionableSpec> };
  spec: Envelope & { spec: ActionableSpec };
  error: Envelope & { code: string; message: string };
};

export type MomentumEvent = {
  [K in keyof EventData]: { kind: K; data: EventData[K] };
}[keyof EventData];

const eventKinds = new Set(["trace", "analysis", "clarification", "spec_delta", "spec", "error"]);
const terminalKinds = new Set(["clarification", "spec", "error"]);

const baseURL = process.env.NEXT_PUBLIC_API_URL?.trim().replace(/\/+$/, "");

export class MomentumError extends Error {
  constructor(message: string, public readonly trace?: RunTrace, public readonly code?: string) {
    super(message);
  }
}

export async function streamRun(
  path: string,
  body: { request: string } | { answers: string[] },
  onEvent: (event: MomentumEvent) => void,
  signal: AbortSignal,
) {
  if (!baseURL) throw new MomentumError("The Momentum API is awaiting deployment.");

  const response = await fetch(`${baseURL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
    body: JSON.stringify(body),
    signal,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new MomentumError(error.message || `The API returned HTTP ${response.status}.`, error.trace, error.code);
  }
  if (!response.body || !response.headers.get("content-type")?.includes("text/event-stream")) {
    throw new MomentumError("The API returned an unexpected response.");
  }

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let terminal = false;

  try {
    while (!terminal) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value;
      let boundary = /\r?\n\r?\n/.exec(buffer);

      while (boundary && !terminal) {
        const frame = buffer.slice(0, boundary.index);
        buffer = buffer.slice(boundary.index + boundary[0].length);
        const lines = frame.split(/\r?\n/);
        const kind = lines.find((line) => line.startsWith("event:"))?.slice(6).trim();
        const data = lines.filter((line) => line.startsWith("data:")).map((line) => line.slice(5).trimStart());
        if (kind && eventKinds.has(kind) && data.length) {
          onEvent({ kind, data: JSON.parse(data.join("\n")) } as MomentumEvent);
          terminal = terminalKinds.has(kind);
        }
        boundary = /\r?\n\r?\n/.exec(buffer);
      }
    }

    if (!terminal) throw new MomentumError("The connection ended before the run finished. Try again.");
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
