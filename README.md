# MOMENTUM v2

Momentum turns an ambiguous workplace request into an execution plan and a stakeholder reply. It asks up to three questions when critical facts are missing, then drafts a structured plan with confirmed constraints, ordered work, and open risks.

## Demo

The v2 workspace runs on Next.js and talks directly to a Cloud Run API over server-sent events. The public v2 URL is pending Cloud Run deployment. The workspace includes three sample requests, inline clarification fields, copyable output tabs, and an **Inspect Trace** drawer.

## Architecture

```mermaid
flowchart TD
    UI["Next.js workspace"] --> API["Cloud Run API"]
    API --> Analyze["ADK AmbiguityAnalyzer"]
    Analyze -->|Critical gaps| Clarify["Pause for up to three answers"]
    Clarify -->|Resume saved invocation| Synthesize["ADK SpecSynthesizer"]
    Analyze -->|Clear request| Synthesize
    Synthesize -->|SSE and trace| UI
```

## Run locally

Use Python 3.12, uv, Node.js 24 and a Google AI Studio key. Run the backend and frontend in separate terminals.

```sh
cd backend
cp .env.example .env
# Set GOOGLE_API_KEY in .env.
uv sync --locked
uv run --locked uvicorn momentum_agent.api:app --host 0.0.0.0 --port 8080 --env-file .env
```

```sh
cd frontend
cp .env.example .env.local
npm ci
npm run dev
```

Open [the local workspace](http://localhost:3000/workspace). From `backend/`, run `uv run --locked adk web` for the native ADK trace viewer. See the [deployment runbook](docs/deployment.md) for the public service and AWS cutover.

## Hidden-context benchmark

Both arms use the same Gemini model and `ActionableSpec` contract. The baseline receives the original request once. Momentum may ask up to three questions in one round. The simulator releases only relevant, verbatim facts from the case. The suite includes 40 synthetic workplace requests and 158 hidden facts.

<!-- momentum-benchmark:start -->

| Metric | Raw Gemini | MOMENTUM |
| --- | ---: | ---: |
| Valid plans / attempted | Pending | Pending |
| Constraint recovery | Pending | Pending |
| Question precision | N/A | Pending |
| Turn efficiency | Pending | Pending |
| First-attempt schema compliance | Pending | Pending |
| P50 / P95 active latency (ms) | Pending | Pending |
| P50 / P95 synthesis first token (ms) | N/A | Pending |
| Mean estimated USD per valid request | Pending | Pending |

[Benchmark report](evals/results/BENCHMARKS.md) · [Scoring method](docs/design.md#benchmark)

<!-- momentum-benchmark:end -->

```sh
uv sync --project backend --locked
uv run --project backend --locked pytest -q tests/test_smoke.py
uv run --project backend --locked python -m evals.runner --validate
uv run --project backend --locked python -m evals.runner --case-delay-seconds 15 --publish
```

The final command needs `GOOGLE_API_KEY` in the environment or authorized Vertex credentials. It regenerates this table and saves the attempt data for model-free replay. The manual GitHub workflow can commit the results where branch permissions allow it. PR checks use five offline smoke tests and never call Gemini.

## Tradeoffs and failure modes

- **Session lifetime.** The demo keeps paused invocations in one Cloud Run instance, with a 15-minute idle limit. Instance replacement or scale-to-zero can require starting over.
- **Structured output.** Gemini sends deltas while drafting. The client enables copying after Pydantic validates the final object. Provider timeouts and malformed output end the run with a trace.
- **Latency.** The target is a first synthesis token within 1.5 seconds after synthesis starts. Stage 1, network delay, and cold starts add to what visitors experience. The live benchmark reports the observed percentiles.
- **Ambiguity routing.** Momentum asks only about high-impact missing facts. A low ambiguity score can leave a material fact unresolved, and the specification marks unresolved facts as open risks.
- **Public demo capacity.** The API bounds request length and new runs per minute. The in-memory limit is shared by all visitors to the instance.

[Technical design](docs/design.md) · [Requirements](docs/requirements.md) · [Hackathon article](docs/archive/AIDEAS_SUBMISSION_ARTICLE.md)
