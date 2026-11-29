# Hidden-context benchmark

A live Gemini run is pending. The checked-in dataset contains 40 cases and 158 hidden constraints. Offline checks validate the dataset and exercise both workflow branches with a mocked model.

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

Run the manual **Hidden-context benchmark** workflow with a configured `GOOGLE_API_KEY` secret, or run the command below from the repository root with a Gemini key or Vertex credentials.

```sh
uv run --project backend --locked python -m evals.runner --case-delay-seconds 15 --publish
```

The command publishes a complete 40-case paired run to this file and the README. It records individual attempts and SDK versions in `golden_v1_run.json`.

```sh
uv run --project backend --locked python -m evals.runner --replay evals/results/golden_v1_run.json
```

[Scoring method](../../docs/design.md#benchmark) · [Golden dataset](../datasets/golden_v1.jsonl)
