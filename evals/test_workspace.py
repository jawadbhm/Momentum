import copy
import json
from pathlib import Path
import unittest

from infra.requirements_workflow.models import Delivery, WorkspaceInput
from infra.requirements_workflow.pipeline import BedrockSettings, assess, number_source, run_workflow

from .benchmark import evaluate, load_cases

DEMO_FILE = Path(__file__).resolve().parents[1] / "src/lib/workspace/demos.json"
DEMOS = json.loads(DEMO_FILE.read_text())


class FixtureRunner:
    settings = BedrockSettings.from_env()

    def __init__(self, demo):
        self.demo = demo["result"]
        self.calls = []

    def invoke(self, _system, data, schema):
        self.calls.append((schema.__name__, data))
        sample = {
            "Intake": self.demo["delivery"]["intake"],
            "Spec": self.demo["draft"],
            "Review": {"final": self.demo["delivery"]["final"],
                       "findings": self.demo["findings"], "extra_decisions": []},
            "Delivery": self.demo["delivery"],
        }[schema.__name__]
        return schema.model_validate(sample), {"duration_ms": 100, "input_tokens": 100, "output_tokens": 100}


class WorkspaceTests(unittest.TestCase):
    def test_public_demos_match_structural_qa(self):
        for demo in DEMOS:
            with self.subTest(demo=demo["id"]):
                result = demo["result"]
                excerpts = number_source(WorkspaceInput(source=demo["source"]))
                self.assertEqual(result["excerpts"], excerpts)
                delivery = Delivery.model_validate(result["delivery"])
                self.assertEqual(assess(delivery, excerpts), result["qa"])
                self.assertEqual(result["qa"]["status"], "decisions_pending")
                self.assertIsNone(result["telemetry"])

    def test_workflow_hands_off_its_own_draft_and_uses_revised_package(self):
        demo = DEMOS[0]
        runner = FixtureRunner(demo)
        result = run_workflow(WorkspaceInput(source=demo["source"]), runner)
        self.assertEqual([schema for schema, _ in runner.calls], ["Intake", "Spec", "Review"])
        self.assertEqual(runner.calls[2][1]["draft"], result["draft"])
        self.assertEqual(result["delivery"], demo["result"]["delivery"])
        self.assertEqual(result["telemetry"]["input_tokens"], 300)
        self.assertEqual(result["telemetry"]["output_tokens"], 300)
        self.assertIsNone(result["delivery"]["final"]["service_levels"][0]["target"])

    def test_baseline_is_one_invocation_and_receives_followup(self):
        demo = DEMOS[0]
        runner = FixtureRunner(demo)
        request = WorkspaceInput(source=demo["source"], clarification="The pilot begins with Northeast only.")
        result = run_workflow(request, runner, "baseline")
        self.assertEqual([schema for schema, _ in runner.calls], ["Delivery"])
        self.assertEqual(result["excerpts"]["S07"]["origin"], "follow-up")
        self.assertNotIn("intake", runner.calls[0][1])

    def test_qa_holds_cycles_and_invalid_evidence(self):
        demo = DEMOS[1]["result"]
        raw = copy.deepcopy(demo["delivery"])
        raw["final"]["milestones"][0]["depends_on"] = ["M-03"]
        raw["intake"]["facts"][0]["quote"] = "A quote with no source."
        report = assess(Delivery.model_validate(raw), demo["excerpts"])
        self.assertEqual(report["status"], "review_required")
        self.assertEqual(report["passed"], 3)

    def test_benchmark_scores_requirements_and_seeded_assumptions(self):
        cases, _ = load_cases()
        self.assertEqual(len(cases), 30)
        demo = copy.deepcopy(DEMOS[0]["result"])
        case = {
            "requirements": [
                {"label": "Linked roster", "terms": [["roster"], ["northeast"]], "source_ids": ["S04"]},
                {"label": "Same claim but a wrong citation", "terms": [["roster"], ["northeast"]], "source_ids": ["S01"]},
                {"label": "Existing renewals excluded", "terms": [["renewals"]], "section": "out_of_scope"},
            ],
            "questions": [{"label": "Accept window", "terms": [["acceptance"], ["window"]]}],
            "unsupported": [{"label": "Invented SLA", "pattern": "four business hours"}],
        }
        scores = evaluate(case, demo)
        self.assertAlmostEqual(scores["requirement_hit_rate"], 2 / 3)
        self.assertEqual(scores["ambiguity_hit_rate"], 1)
        self.assertFalse(scores["unsupported_trap_hit"])
        demo["delivery"]["final"]["service_levels"][0]["target"] = "Within four business hours"
        self.assertTrue(evaluate(case, demo)["unsupported_trap_hit"])


if __name__ == "__main__":
    unittest.main()
