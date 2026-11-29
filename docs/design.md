# MOMENTUM v2 technical design

## Workflow

The native ADK `Workflow` contains two Gemini `LlmAgent` nodes and deterministic Python steps to capture the original request and decide whether to pause.

1. **AmbiguityAnalyzer** extracts gaps from the request. The flat `AmbiguityAnalysis` contract bounds the score to 0–1 and permits at most three distinct questions. A score of 0.60 or higher requires a flag, a gap, and a question.
2. The clarification node emits ADK `RequestInput` at the threshold. ADK checkpoints the invocation in its session event history. The API returns the questions and holds the invocation and interrupt IDs. An answer submission resumes that invocation with a matching function response.
3. **SpecSynthesizer** receives the original request and the ordered clarification exchange. It generates one `ActionableSpec` with an objective, confirmed constraints, execution steps, risks, and a stakeholder reply. The structured contracts travel through ADK's `output_schema`, which maps to Gemini's `response_schema`.

The domain instructions preserve the original Decoder's distinction between hard deadlines and urgency, the Architect's focus on small actionable steps, and the Diplomat's guidance on calm, contextual replies.

## HTTP contract

| Method and path | Input | Result |
| --- | --- | --- |
| `POST /analyze` | `{"request":"…"}`, up to 8,000 characters | SSE ending in `clarification`, `spec`, or `error` |
| `POST /runs/{run_id}/answers` | `{"answers":["…"]}`, one slot per question, up to 1,000 characters each | SSE ending in `spec` or `error` |
| `GET /healthz` | None | Process health and a trace envelope |

Each SSE frame contains a `run_id` and `trace`. `analysis` carries the validated intake. `spec_delta` contains a raw Gemini text fragment and the displayable fields decoded so far. `spec` delivers the authoritative Pydantic model. Expected HTTP errors return a JSON trace envelope. The health endpoint checks the process independently of Gemini.

The trace records model ID, phase transitions, stage wall times, token counts when available, and synthesis time to first content. Output token counts include reported thinking tokens. Synthesis timing starts when the run enters that phase. First content can be a JSON fragment. For a single final message it is the time to that message. Frontend-to-API latency and time spent answering are outside that measurement.

The public API runs one worker and retains up to 256 active or recent runs. The default rate cap is 45 new runs per minute across the instance. A submitted answer array is bound to its run ID and exact question count. Empty slots are allowed and remain unresolved. Duplicate answer submissions after a completed run can replay the existing result while it is retained. Concurrent answer submissions are rejected. The run ID is an anonymous capability. Sessions containing request text and answers are removed at completion, expiration, or terminal failure. The API may retain the validated plan and trace until the replay window ends.

## Benchmark

The 40 synthetic cases span eight domains. Each case has three to five hidden constraints, annotated question topics, and required value aliases. Reviewers can inspect the answers and outputs in the raw report.

| Metric | Scoring rule |
| --- | --- |
| Constraint recovery | Share of all hidden constraints whose required alias groups occur together in a single confirmed constraint. Failed runs recover zero facts. |
| Question precision | Share of questions that target a new hidden topic without asking for a topic already supplied. Cases with no questions add no denominator. |
| Turn efficiency | Share of attempts yielding a valid spec after at most one clarification round and three questions. |
| First-attempt schema compliance | Share of all attempts that produce the required valid Pydantic models during their original calls. Failed calls count in the denominator. |
| Active latency | Median and nearest-rank P95 across valid attempts, summing the two API turns when needed. Simulator time and time between cases are excluded. |
| Synthesis first token | Median and nearest-rank P95 across valid Momentum runs with recorded synthesis content. |
| Cost | Mean estimated Gemini token cost across valid attempts with complete usage. Includes reported thinking tokens and excludes hosting and simulator costs. |

The two arms alternate order across cases. Both use the same model, synthesis instruction, output contract, sampling settings, and synthesis token limit. The baseline gets only the vague request. The simulator sees the hidden facts and selects a fact index for each asked question. An index passes a deterministic topic check before its verbatim fact is released. When the simulator cannot ground an answer, the slot remains empty.

The scoring is conservative about paraphrases. Topic and alias annotations can miss valid wording and sometimes recognize overlapping questions. They are available alongside the prompts for audit. Three questions can recover at most three separately supplied hidden facts through the simulator, though the initial request may be sufficient for the model to infer some facts. Rerunning against a hosted model can vary. Replay uses stored outputs and the dataset checksum to reproduce scoring.

[Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing) · [ADK workflow human input](https://adk.dev/workflows/human-input/)
