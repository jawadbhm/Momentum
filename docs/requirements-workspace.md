# Momentum requirements workspace

[Open the workspace](https://momentum-t55p.vercel.app/workspace) · [Eval & Architecture](https://momentum-t55p.vercel.app/workspace?view=evaluation)

The requirements workspace turns a stakeholder request and optional follow-up into a BRD, one RACI row per requirement, a milestone schedule, a cross-functional dependency log, and a risk register. The browser downloads a Markdown BRD and UTF-8 tracker CSV. A tracker importer can map Summary, Issue Type, Description, and Labels and retain the remaining fields as columns. Review the owner, release, and SLA decisions before acting on a draft.

## Review the demo

Open the workspace and choose CRM handoff breakdown, Post-merger HR policy alignment, or Cross-functional launch readiness. Select **View trace** to inspect corrections to the first draft. These are authored sample replays. The displayed QA count is calculated from the fixture and the runtime and token cost fields are empty.

Available source formats are pasted text and UTF-8 plain-text or Markdown files. Live mode accepts up to 25,000 characters of source material and 6,000 characters of stakeholder follow-up.

## Connect live runs

The new Lambda stack deploys independently of the original dashboard. Vercel uses a project-scoped AWS role through OpenID Connect. The role grants invocation of the requirements Lambda. The Lambda uses a US Nova Micro inference profile and has no storage integration. Provide only anonymized input. Use AWS and Vercel accounts with authority to deploy and invoke these resources.

1. Install the Python requirements from `infra/requirements.txt` and use Python 3.12 with the AWS CDK CLI.
2. Build the pinned Lambda package from the repository root.

   ```sh
   python -m infra.requirements_workflow.package_lambda /tmp/momentum-requirements.zip
   ```

3. Use an authenticated AWS profile in the intended account. Bootstrap the AWS CDK environment if it has no bootstrap stack. Match `vercelIssuerMode` to the project's OIDC mode. If the account already has the provider for that issuer, supply its ARN with `-c vercelOidcProviderArn=...`.

   ```sh
   cdk --app "python -m infra.requirements_workflow.stack" deploy MomentumRequirementsStack \
     -c lambdaArtifact=/tmp/momentum-requirements.zip \
     -c vercelTeam=YOUR_VERCEL_TEAM_SLUG \
     -c vercelProject=momentum-t55p \
     -c vercelIssuerMode=team
   ```

4. Set the following production environment variables in the existing Vercel project and deploy the same source.

   | Key | Value |
   |---|---|
   | `MOMENTUM_WORKFLOW_FUNCTION` | CDK output `FunctionName` |
   | `AWS_ROLE_ARN` | CDK output `InvokeRoleArn` |
   | `MOMENTUM_WORKFLOW_REGION` | AWS deployment region, default `us-east-1` |
   | `MOMENTUM_WORKFLOW_ACCESS_CODE` | A high-entropy code distributed privately to authorized live users |

5. Use one supplied sample with the live access code to verify a Bedrock run. Check the per-stage timing, token counts, QA checks, and exports. The public demo remains available to visitors through the sample replays.

[Vercel federation setup for AWS](https://vercel.com/docs/oidc/aws) · [Nova Micro model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-micro.html) · [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)

## Paired benchmark

The suite contains 30 synthetic workplace requests across six operations domains. Cases include ownership gaps, conflicting dates and SLA targets, handoff dependencies, and a stakeholder follow-up that supersedes an earlier instruction. The three public demo fixtures are separate from the benchmark.

Both arms use the same Bedrock model, region, temperature, per-invocation output ceiling, request and delivery schema. The baseline uses one Strands invocation with the same task and data-grounding instructions. MOMENTUM uses three sequential invocations. The SDK can make validation and retry calls within an invocation. The harness records token usage reported by the SDK and alternates arm order by case.

| Metric | Scoring rule |
|---|---|
| Requirement completeness | Mean expected-criterion coverage across valid pairs. A criterion requires terms in one requirement and its expected source ID. Exclusion criteria use the out-of-scope field. |
| Ambiguity detection | Mean question coverage across valid pairs. Each expected gap requires its terms to appear together in an intake question or issue. |
| Unsupported commitments | Share of valid paired cases where a seeded unsupported value appears in confirmed requirements, service targets, milestone dates, or RACI ownership. |
| Schema validity | Valid packages divided by attempted runs in each arm, with service and validation failures in the denominator. |
| Structural QA pass rate | Share of valid paired cases passing all five checks for evidence references, artifact references, RACI coverage, milestone graph and decision links. |
| Latency | Median and nearest-rank p95 elapsed time across successful runs in the arm. |
| Model token cost | Mean estimated inference cost across successful runs with complete usage and rates. |

Review a sample of matched and missed criteria for paraphrase errors and unsupported claims beyond the seeded values. Treat differences as descriptive for this synthetic suite. Each case contributes once to the paired quality averages. The report records failures, individual scores and full synthetic outputs to support review.

```sh
python -m pip install -r infra/requirements_workflow/requirements.txt
python -m evals.benchmark --validate
python -m evals.benchmark --limit 1 --output /tmp/momentum-benchmark-smoke.json
python -m evals.benchmark --output /tmp/momentum-benchmark-report.json --publish-summary
```

Use AWS credentials with `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` for the model or a scoped Bedrock bearer credential provided through the SDK environment. The benchmark runs locally against the same orchestration called by the web app. Commit the generated scorecard summary after reviewing the run and deploy it to publish results. The full report contains synthetic source and output and can be retained separately as an audit artifact. The default estimate uses published US Nova Micro on-demand rates. Custom models can supply both `BEDROCK_INPUT_USD_PER_MILLION` and `BEDROCK_OUTPUT_USD_PER_MILLION`.

## Pilot protocol

Recruit five to ten peers with operations, business analysis, or program delivery experience. Assign each one a participant code and ask for one real, anonymized stakeholder request. Each participant times both drafting methods from the point where the request and follow-up are available.

1. Ask the participant to time their usual process until they have a structured working draft with requirements, owners, milestones and dependencies.
2. Have them start **Pilot feedback → Start timed pilot** from the workspace, enter the source and run the live workflow. The app measures time to the first draft that passes structural QA, including time spent entering the request.
3. Have them rate whether they could share that draft as-is, share with minor edits, would need substantial rework, or found it unusable. Ask them to return the downloaded JSON using the same participant code. The file includes timing and rating. The source and generated spec stay out of the feedback file.
4. Run `python -m evals.pilot_report /path/to/feedback/*.json`. Report cohort size, paired median time saved, and the count and share who rated their draft ready with minor edits or better. A manual-first design can favor the second draft, so interpret the timing as pilot evidence.

### Invitation draft

> I’m testing Momentum, a tool that turns stakeholder notes into a requirements draft. Would you try it on one anonymized work request? I’m comparing your usual draft time with Momentum’s and asking whether the result is ready to share. I’ll only collect a participant code, the two timings, and your usability rating.
