"""Run the paired Bedrock requirements-workspace benchmark from the repository root."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from math import ceil
import os
from pathlib import Path
import re
from statistics import mean, median

from infra.requirements_workflow.models import Delivery, WorkspaceInput
from infra.requirements_workflow.pipeline import (
    BedrockRunner, BedrockSettings, MAX_OUTPUT_TOKENS, MODEL_TEMPERATURE, number_source, run_workflow,
)

HERE = Path(__file__).resolve().parent
SCORECARD = HERE.parent / "src" / "lib" / "workspace" / "benchmark-summary.json"
ARMS = ("baseline", "workflow")


def load_cases():
    payload = (HERE / "cases.json").read_bytes()
    cases = json.loads(payload)
    assert len(cases) == 30 and len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        source_ids = number_source(request_for(case)).keys()
        assert case["requirements"] and case["questions"] and case["unsupported"], case["id"]
        for criterion in case["requirements"]:
            assert criterion["terms"] and set(criterion["source_ids"]) <= source_ids, case["id"]
        for trap in case["unsupported"]:
            re.compile(trap["pattern"])
    return cases, hashlib.sha256(payload).hexdigest()


def request_for(case):
    return WorkspaceInput(source=case["source"], clarification=case.get("clarification", ""))


def contains_terms(text, groups):
    text = re.sub(r"[\s\u2011\u2013\-]+", " ", text.casefold())
    return all(any(term.casefold().replace("-", " ") in text for term in alternatives) for alternatives in groups)


def evaluate(case, result):
    delivery = Delivery.model_validate(result["delivery"])
    spec = delivery.final
    unmet = []
    for criterion in case["requirements"]:
        terms = criterion["terms"]
        if criterion.get("section") == "out_of_scope":
            found = any(contains_terms(item, terms) for item in spec.out_of_scope)
        else:
            found = any(
                set(item.source_ids).intersection(criterion["source_ids"])
                and contains_terms(f"{item.statement} {item.acceptance}", terms)
                for item in spec.requirements
            )
        if not found:
            unmet.append(criterion["label"])

    missed = [
        criterion["label"] for criterion in case["questions"]
        if not any(contains_terms(f"{decision.issue} {decision.question}", criterion["terms"])
                   for decision in delivery.intake.decisions)
    ]
    commitments = [
        *(f"{item.statement} {item.acceptance}" for item in spec.requirements if item.status == "confirmed"),
        *(target.target for target in spec.service_levels if target.target),
        *(milestone.timing for milestone in spec.milestones if milestone.timing),
        *(f"{row.responsible or ''} {row.accountable or ''}" for row in spec.raci),
    ]
    triggered = [
        trap["label"] for trap in case["unsupported"]
        if any(re.search(trap["pattern"], value, re.IGNORECASE) for value in commitments)
    ]
    return {
        "requirement_hit_rate": 1 - len(unmet) / len(case["requirements"]),
        "ambiguity_hit_rate": 1 - len(missed) / len(case["questions"]),
        "unsupported_trap_hit": bool(triggered),
        "audit_checks_passed": result["qa"]["status"] != "review_required",
        "unmet_requirements": unmet,
        "missed_decisions": missed,
        "triggered_traps": triggered,
    }


def describe_suite(cases, digest):
    return {
        "status": "pending",
        "case_count": len(cases),
        "domains": sorted({case["domain"] for case in cases}),
        "suite_sha256": digest,
        "paired_cases": 0,
        "arms": None,
    }


def average_or_none(values):
    return round(mean(values), 9) if values else None


def summarize(rows, paired_ids, attempted):
    successful = [row for row in rows if row["result"] is not None]
    paired = [row for row in successful if row["case_id"] in paired_ids]
    durations = sorted(row["result"]["telemetry"]["duration_ms"] for row in successful)
    costs = [
        row["result"]["telemetry"]["estimated_cost_usd"] for row in successful
        if row["result"]["telemetry"]["estimated_cost_usd"] is not None
    ]
    return {
        "runs": attempted,
        "valid_runs": len(successful),
        "schema_validity": len(successful) / attempted,
        "requirement_completeness": average_or_none([row["scores"]["requirement_hit_rate"] for row in paired]),
        "ambiguity_detection": average_or_none([row["scores"]["ambiguity_hit_rate"] for row in paired]),
        "unsupported_assumption_rate": average_or_none([row["scores"]["unsupported_trap_hit"] for row in paired]),
        "structural_qa_pass_rate": average_or_none([row["scores"]["audit_checks_passed"] for row in paired]),
        "p50_latency_ms": median(durations) if durations else None,
        "p95_latency_ms": durations[ceil(len(durations) * 0.95) - 1] if durations else None,
        "mean_cost_usd": average_or_none(costs) if len(costs) == len(successful) else None,
    }


def run_cases(cases, runner):
    rows = []
    for index, case in enumerate(cases):
        ordered = ARMS if index % 2 == 0 else tuple(reversed(ARMS))
        for arm in ordered:
            print(f"{case['id']} {arm}", flush=True)
            row = {"case_id": case["id"], "arm": arm, "result": None, "scores": None}
            try:
                result = run_workflow(request_for(case), runner, arm)
                row["scores"] = evaluate(case, result)
                row["result"] = result
            except Exception as error:
                row["error_type"] = type(error).__name__
                aws_error = getattr(error, "response", {}).get("Error", {}).get("Code")
                if aws_error:
                    row["provider_error"] = aws_error
            rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", action="store_true", help="Validate case definitions without invoking Bedrock")
    parser.add_argument("--limit", type=int, help="Optional smoke run size. Cannot publish a subset.")
    parser.add_argument("--output", type=Path, default=Path("/tmp/momentum-benchmark-report.json"))
    parser.add_argument("--publish-summary", action="store_true")
    args = parser.parse_args()
    cases, digest = load_cases()
    summary = describe_suite(cases, digest)
    if args.validate:
        print(json.dumps(summary, indent=2))
        return
    if args.limit is not None and not 1 <= args.limit <= len(cases):
        parser.error("--limit must be between 1 and 30")
    if args.publish_summary and args.limit is not None:
        parser.error("--publish-summary requires the full suite")

    import boto3
    from botocore.exceptions import BotoCoreError

    settings = BedrockSettings.from_env()
    if not os.environ.get("AWS_BEARER_TOKEN_BEDROCK"):
        try:
            credentials = boto3.Session(region_name=settings.region).get_credentials()
        except BotoCoreError as error:
            raise SystemExit(f"AWS credentials are unavailable ({type(error).__name__}).") from error
        if credentials is None:
            raise SystemExit("AWS credentials are unavailable. No model calls were made.")

    tested = cases[:args.limit]
    rows = run_cases(tested, BedrockRunner(settings))
    valid = {arm: {row["case_id"] for row in rows if row["arm"] == arm and row["result"]} for arm in ARMS}
    paired = valid["baseline"] & valid["workflow"]
    summary.update({
        "status": "complete" if len(tested) == len(cases) and len(paired) == len(cases) else "incomplete",
        "run_date": datetime.now(timezone.utc).date().isoformat(),
        "model_id": settings.model_id,
        "region": settings.region,
        "sdk_version": version("strands-agents"),
        "temperature": MODEL_TEMPERATURE,
        "max_output_tokens": MAX_OUTPUT_TOKENS,
        "rate_usd_per_million_tokens": {"input": settings.input_per_million, "output": settings.output_per_million},
        "paired_cases": len(paired),
        "arms": {arm: summarize([row for row in rows if row["arm"] == arm], paired, len(tested)) for arm in ARMS},
    })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"summary": summary, "cases": rows}, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    if args.publish_summary:
        if not any(valid.values()):
            raise SystemExit("No successful model calls. The public scorecard was left unchanged.")
        SCORECARD.write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
