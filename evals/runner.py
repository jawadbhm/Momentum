"""Run and replay the paired single-shot Gemini / MOMENTUM benchmark."""

import argparse
import asyncio
import json
import math
import os
import statistics
from collections.abc import Iterable
from contextlib import nullcontext
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
from typing import Any, Literal

import httpx
from google import genai
from google.genai import types
from momentum_agent.agent import DEFAULT_MODEL, SYNTHESIS_MAX_TOKENS, generation_config
from momentum_agent.api import create_app
from momentum_agent.prompts import PROMPT_VERSION, SYNTHESIZE
from momentum_agent.schemas import ActionableSpec, AmbiguityAnalysis, Contract
from momentum_agent.telemetry import Trace
from pydantic import Field

from .scoring import Case, load_dataset, precision, recovery, turn_efficient
from .simulator import SIMULATOR_VERSION, answer_questions

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "evals" / "results"
START_MARKER = "<!-- momentum-benchmark:start -->"
END_MARKER = "<!-- momentum-benchmark:end -->"
PRICING = {DEFAULT_MODEL: (0.25, 1.50)}
Arm = Literal["baseline", "momentum"]
ARMS: tuple[Arm, ...] = ("baseline", "momentum")


class Attempt(Contract):
    arm: Arm
    case_id: str
    analysis: AmbiguityAnalysis | None = None
    spec: ActionableSpec | None = None
    questions: list[str] = Field(default_factory=list)
    answers: list[str] = Field(default_factory=list)
    rounds: int = 0
    latency_ms: int = 0
    synthesis_ttft_ms: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    simulator_ms: int | None = None
    error: str | None = None

    @property
    def valid(self) -> bool:
        return (
            self.error is None
            and self.spec is not None
            and (self.arm == "baseline" or self.analysis is not None)
        )


class Benchmark(Contract):
    dataset_sha256: str
    started_at_utc: str
    generation_model: str
    simulator_model: str
    prompt_version: str
    simulator_version: str
    sdk_versions: dict[str, str]
    transport: Literal["in_process", "remote"]
    input_usd_per_million: float | None
    output_usd_per_million: float | None
    attempts: list[Attempt]


def ms_since(start: float) -> int:
    return round((perf_counter() - start) * 1_000)


async def baseline(client: genai.Client, model_id: str, case: Case) -> Attempt:
    attempt = Attempt(arm="baseline", case_id=case.id)
    start = perf_counter()
    try:
        response = await client.aio.models.generate_content(
            model=model_id,
            contents=case.vague_prompt,
            config=generation_config(model_id, SYNTHESIS_MAX_TOKENS).model_copy(
                update={
                    "system_instruction": SYNTHESIZE,
                    "response_mime_type": "application/json",
                    "response_schema": ActionableSpec,
                }
            ),
        )
        if response.usage_metadata:
            attempt.input_tokens = response.usage_metadata.prompt_token_count
            output = response.usage_metadata.candidates_token_count
            if output is not None:
                attempt.output_tokens = output + (response.usage_metadata.thoughts_token_count or 0)
        attempt.spec = ActionableSpec.model_validate_json(response.text or "")
    except Exception as exc:
        attempt.error = error_name(exc)
    attempt.latency_ms = ms_since(start)
    return attempt


class ProtocolError(Exception):
    pass


def error_name(exc: Exception) -> str:
    code = getattr(exc, "code", None)
    return f"{type(exc).__name__}:{code}" if isinstance(code, int) else type(exc).__name__


async def api_turn(
    http: httpx.AsyncClient, path: str, body: dict[str, Any], attempt: Attempt, model_id: str
) -> tuple[str, dict[str, Any]]:
    started = perf_counter()
    try:
        async with http.stream("POST", path, json=body) as response:
            if not response.is_success:
                return "error", {"code": f"http_{response.status_code}"}

            label = None
            async for line in response.aiter_lines():
                if line.startswith("event: "):
                    label = line[7:]
                elif label and line.startswith("data: "):
                    data = json.loads(line[6:])
                    kind, label = label, None
                    trace = Trace.model_validate(data["trace"])
                    if trace.model_id != model_id:
                        raise ProtocolError("The API is running a different Gemini model.")
                    if kind == "analysis":
                        attempt.analysis = AmbiguityAnalysis.model_validate(data["analysis"])
                    if kind in ("clarification", "spec", "error"):
                        attempt.synthesis_ttft_ms = trace.synthesis_ttft_ms
                        attempt.input_tokens = trace.input_tokens if trace.usage_complete else None
                        attempt.output_tokens = trace.output_tokens if trace.usage_complete else None
                        return kind, data
            raise ProtocolError("The SSE stream closed without a terminal event.")
    finally:
        attempt.latency_ms += ms_since(started)


async def momentum(http: httpx.AsyncClient, client: genai.Client, report: Benchmark, case: Case) -> Attempt:
    attempt = Attempt(arm="momentum", case_id=case.id)
    try:
        event, data = await api_turn(
            http, "/analyze", {"request": case.vague_prompt}, attempt, report.generation_model
        )
        if event == "clarification":
            attempt.questions = data["questions"]
            started = perf_counter()
            try:
                attempt.answers = await answer_questions(
                    client, report.simulator_model, case, attempt.questions
                )
            finally:
                attempt.simulator_ms = ms_since(started)

            attempt.rounds = 1
            event, data = await api_turn(
                http,
                f"/runs/{data['run_id']}/answers",
                {"answers": attempt.answers},
                attempt,
                report.generation_model,
            )

        if event == "spec":
            attempt.spec = ActionableSpec.model_validate(data["spec"])
        elif event == "error":
            attempt.error = data["code"]
        else:
            attempt.questions.extend(data["questions"])
            attempt.error = "extra_clarification"
    except Exception as exc:
        attempt.error = error_name(exc)
    return attempt


def summarize(report: Benchmark, cases: list[Case]) -> dict[Arm, dict[str, Any]]:
    by_id = {case.id: case for case in cases}
    summary: dict[Arm, dict[str, Any]] = {}
    for arm in ARMS:
        records = [attempt for attempt in report.attempts if attempt.arm == arm]
        valid = [attempt for attempt in records if attempt.valid]
        latency = sorted(attempt.latency_ms for attempt in valid)
        ttft = sorted(attempt.synthesis_ttft_ms for attempt in valid if attempt.synthesis_ttft_ms is not None)
        trials = [
            (
                by_id[attempt.case_id],
                attempt,
                recovery(by_id[attempt.case_id], attempt.spec if attempt.valid else None),
                precision(by_id[attempt.case_id], attempt.questions),
            )
            for attempt in records
        ]
        question_scores = [score for _, _, _, scores in trials for score in scores]
        costs = list(estimated_costs(report, valid))
        summary[arm] = {
            "attempted": len(records),
            "valid": len(valid),
            "recovery": ratio(
                sum(len(matches) for _, _, matches, _ in trials),
                sum(len(case.hidden_constraints) for case, _, _, _ in trials),
            ),
            "precision": ratio(sum(question_scores), len(question_scores)),
            "question_count": len(question_scores),
            "efficiency": ratio(
                sum(turn_efficient(attempt.rounds, attempt.questions, attempt.spec) for attempt in valid),
                len(records),
            ),
            "schema": ratio(len(valid), len(records)),
            "p50_ms": statistics.median(latency) if latency else None,
            "p95_ms": p95(latency),
            "p50_ttft_ms": statistics.median(ttft) if ttft else None,
            "p95_ttft_ms": p95(ttft),
            "mean_cost_usd": statistics.mean(costs) if costs else None,
            "cost_coverage": len(costs),
        }
    return summary


def ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def p95(values: list[int]) -> int | None:
    return values[math.ceil(0.95 * len(values)) - 1] if values else None


def estimated_costs(report: Benchmark, attempts: Iterable[Attempt]) -> Iterable[float]:
    if report.input_usd_per_million is None or report.output_usd_per_million is None:
        return
    for attempt in attempts:
        if attempt.input_tokens is not None and attempt.output_tokens is not None:
            yield (
                attempt.input_tokens * report.input_usd_per_million
                + attempt.output_tokens * report.output_usd_per_million
            ) / 1_000_000


METRICS = (
    ("Valid plans / attempted", ("valid", "attempted"), "{}/{}"),
    ("Constraint recovery", ("recovery",), "{:.1%}"),
    ("Question precision", ("precision",), "{:.1%}"),
    ("Turn efficiency", ("efficiency",), "{:.1%}"),
    ("First-attempt schema compliance", ("schema",), "{:.1%}"),
    ("P50 / P95 active latency (ms)", ("p50_ms", "p95_ms"), "{:,.0f} / {:,}"),
    ("P50 / P95 synthesis first token (ms)", ("p50_ttft_ms", "p95_ttft_ms"), "{:,.0f} / {:,}"),
    ("Mean estimated USD per valid request", ("mean_cost_usd",), "${:.6f}"),
)


def markdown_table(report: Benchmark, cases: list[Case]) -> str:
    summary = summarize(report, cases)
    lines = ["| Metric | Raw Gemini | MOMENTUM |", "| --- | ---: | ---: |"]
    for label, keys, pattern in METRICS:
        formatted = []
        for arm in ARMS:
            values = [summary[arm][key] for key in keys]
            formatted.append("—" if None in values else pattern.format(*values))
        lines.append(f"| {label} | {' | '.join(formatted)} |")
    return "\n".join(lines)


def write_results(report: Benchmark, cases: list[Case], output: Path, publish: bool) -> None:
    serialized = report.model_dump_json(indent=2) + "\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(serialized, encoding="utf-8")
    table = markdown_table(report, cases)
    print(table)
    if not publish:
        return

    expected = {(arm, case.id) for arm in ARMS for case in cases}
    actual = {(attempt.arm, attempt.case_id) for attempt in report.attempts}
    if len(report.attempts) != len(expected) or actual != expected:
        raise ValueError("Publishing requires both arms on every golden case.")
    if any(not any(record.valid and record.arm == arm for record in report.attempts) for arm in ARMS):
        raise ValueError("Publishing requires valid Gemini results in both arms. Review the raw attempt log.")

    date = report.started_at_utc[:10]
    report_path = RESULTS / "golden_v1_run.json"
    results_file = RESULTS / "BENCHMARKS.md"
    readme_file = ROOT / "README.md"
    readme = readme_file.read_text(encoding="utf-8")
    before, start, tail = readme.partition(START_MARKER)
    _, end, after = tail.partition(END_MARKER)
    if not (start and end):
        raise ValueError("README benchmark markers are missing.")

    summary = summarize(report, cases)
    token_counts = ", ".join(f"{arm} {summary[arm]['cost_coverage']}/{summary[arm]['valid']}" for arm in ARMS)
    attempts = {(attempt.case_id, attempt.arm): attempt for attempt in report.attempts}
    paired = sum(all(attempts[(case.id, arm)].valid for arm in ARMS) for case in cases)
    report_path.write_text(serialized, encoding="utf-8")
    results_file.write_text(
        f"# Hidden-context benchmark\n\n"
        f"Run on {date} UTC with `{report.generation_model}` for both arms and "
        f"`{report.simulator_model}` for the simulated clarification.\n\n"
        f"40 cases per arm. {paired} cases produced valid plans in both arms. "
        f"Cost coverage among valid plans was {token_counts}.\n\n"
        f"{table}\n\n"
        f"Dataset SHA-256 `{report.dataset_sha256}`.\n\n"
        "[Raw attempts and run metadata](golden_v1_run.json) · "
        "[Scoring method](../../docs/design.md#benchmark)\n",
        encoding="utf-8",
    )
    readme_file.write_text(
        f"{before}{start}\n\n{table}\n\n"
        f"Run on {date} UTC with `{report.generation_model}` on 40 cases per arm. "
        f"[Report and raw attempts](evals/results/BENCHMARKS.md)\n\n{end}{after}",
        encoding="utf-8",
    )


def require_gemini_access() -> None:
    if any(os.getenv(name) for name in ("GOOGLE_API_KEY", "GEMINI_API_KEY")):
        return
    if os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("true", "1") or (
        os.getenv("GOOGLE_GENAI_USE_ENTERPRISE", "").lower() in ("true", "1")
    ):
        return
    raise SystemExit("Set GOOGLE_API_KEY for Gemini or configure Vertex project, location and credentials.")


async def run(args: argparse.Namespace, cases: list[Case], checksum: str) -> Benchmark:
    require_gemini_access()
    rates = PRICING.get(args.model, (None, None))
    report = Benchmark(
        dataset_sha256=checksum,
        started_at_utc=datetime.now(UTC).isoformat(timespec="seconds"),
        generation_model=args.model,
        simulator_model=args.simulator_model or args.model,
        prompt_version=PROMPT_VERSION,
        simulator_version=SIMULATOR_VERSION,
        sdk_versions={dist: version(dist) for dist in ("google-adk", "google-genai", "pydantic")},
        transport="remote" if args.api_url else "in_process",
        input_usd_per_million=args.input_usd_per_million
        if args.input_usd_per_million is not None
        else rates[0],
        output_usd_per_million=args.output_usd_per_million
        if args.output_usd_per_million is not None
        else rates[1],
        attempts=[],
    )

    # Exercise the same public route handlers using the local ASGI app by default.
    api = None if args.api_url else create_app(model_id=args.model)
    transport = httpx.ASGITransport(app=api) if api else None
    lifespan = api.router.lifespan_context(api) if api else nullcontext()
    with genai.Client(http_options=types.HttpOptions(timeout=55_000)) as gemini:
        async with (
            lifespan,
            gemini.aio,
            httpx.AsyncClient(
                base_url=args.api_url or "http://momentum", transport=transport, timeout=65
            ) as http,
        ):
            selected = cases[: args.limit]
            for index, case in enumerate(selected):
                order = ARMS if index % 2 == 0 else ARMS[::-1]
                for arm in order:
                    result = (
                        await baseline(gemini, report.generation_model, case)
                        if arm == "baseline"
                        else await momentum(http, gemini, report, case)
                    )
                    report.attempts.append(result)
                    print(f"{case.id} · {arm} · {result.error or 'ok'} · {result.latency_ms} ms", flush=True)
                if args.case_delay_seconds and index + 1 < len(selected):
                    await asyncio.sleep(args.case_delay_seconds)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--validate", action="store_true", help="Validate the dataset without model calls.")
    modes.add_argument("--replay", type=Path, help="Recompute scores from an existing raw run.")
    parser.add_argument("--model", default=os.getenv("MOMENTUM_MODEL", DEFAULT_MODEL))
    parser.add_argument("--simulator-model", help="Defaults to the same Gemini model as both benchmark arms.")
    parser.add_argument("--api-url", help="Use a deployed Momentum API instead of the in-process instance.")
    parser.add_argument("--limit", type=int, choices=range(1, 41), default=40)
    parser.add_argument("--case-delay-seconds", type=float, default=0)
    parser.add_argument("--input-usd-per-million", type=float)
    parser.add_argument("--output-usd-per-million", type=float)
    parser.add_argument("--output", type=Path, default=RESULTS / "runs" / "golden_v1_run.json")
    parser.add_argument(
        "--publish", action="store_true", help="Update the README, Markdown report and raw evidence."
    )
    args = parser.parse_args()
    if args.publish and args.limit != 40:
        parser.error("--publish requires a full 40-case run.")
    for option in ("case_delay_seconds", "input_usd_per_million", "output_usd_per_million"):
        value = getattr(args, option)
        if value is not None and (not math.isfinite(value) or value < 0):
            parser.error(f"--{option.replace('_', '-')} must be finite and nonnegative.")

    cases, checksum = load_dataset()
    if args.validate:
        fact_count = sum(len(case.hidden_constraints) for case in cases)
        print(f"Validated {len(cases)} golden cases and {fact_count} hidden facts.")
        print(f"Dataset SHA-256 {checksum}")
        return

    if args.replay:
        report = Benchmark.model_validate_json(args.replay.read_bytes())
        if report.dataset_sha256 != checksum:
            parser.error("The dataset does not match the replay's SHA-256.")
    else:
        report = asyncio.run(run(args, cases, checksum))
    write_results(report, cases, args.output, args.publish)
    if not any(attempt.valid for attempt in report.attempts):
        parser.exit(1, "No valid model responses. See the raw attempt log.\n")


if __name__ == "__main__":
    main()
