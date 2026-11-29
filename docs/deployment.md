# Deploy and cut over

## Cloud Run

Use a Google Cloud project with source deployment enabled and an existing runtime service account that can read the `momentum-gemini-key` Secret Manager secret. Set the project and service account in the shell, then deploy from the repository root.

```sh
gcloud run deploy momentum-api \
  --source=backend \
  --project="$GOOGLE_CLOUD_PROJECT" \
  --region=us-central1 \
  --service-account="$MOMENTUM_RUNTIME_SERVICE_ACCOUNT" \
  --set-secrets=GOOGLE_API_KEY=momentum-gemini-key:latest \
  --set-env-vars=MOMENTUM_WEB_ORIGINS=https://momentum-t55p.vercel.app \
  --allow-unauthenticated \
  --min=0 --max=1 --concurrency=16 --timeout=75s
```

The Python buildpack uses `pyproject.toml`, `uv.lock`, and `Procfile` to start the public API. The one-instance cap is required while pause state lives in memory. For Vertex, configure `GOOGLE_GENAI_USE_VERTEXAI=TRUE`, `GOOGLE_CLOUD_PROJECT`, and `GOOGLE_CLOUD_LOCATION` for the existing runtime identity with Vertex access, and omit the API-key secret.

The stock `adk deploy cloud_run` CLI launches ADK's own API and Web UI. For a private developer console, run the command below from `backend/`. It is a separate service and starts its own ADK sessions.

```sh
uv run --locked adk deploy cloud_run \
  --project="$GOOGLE_CLOUD_PROJECT" --region=us-central1 \
  --service_name=momentum-adk-dev --app_name=momentum \
  --adk_version=2.15.1 --with_ui ./momentum_agent \
  -- --no-allow-unauthenticated \
  --update-secrets=GOOGLE_API_KEY=momentum-gemini-key:latest \
  --service-account="$MOMENTUM_RUNTIME_SERVICE_ACCOUNT"
```

[Cloud Run source deploy](https://cloud.google.com/run/docs/deploying-source-code) · [Python buildpack](https://docs.cloud.google.com/docs/buildpacks/python) · [ADK Cloud Run guide](https://adk.dev/deploy/cloud-run/)

## Vercel and verification

1. Set the `momentum-t55p` project's Root Directory to `frontend`. Set `NEXT_PUBLIC_API_URL` to the verified Cloud Run origin and rebuild the preview. Allow the specific preview origin on Cloud Run if the preview needs to call it.
2. Verify both the clear and ambiguous paths and a streamed reply on the preview. Confirm the trace shows both stages. Use `curl -N` to check that the API sends deltas before the final event.
3. Promote the verified deployment to the existing production domain. Verify anonymously on the public URL and update the README with that URL.
4. Run the 40-case benchmark, review errors and measured latency, and publish its report. The **Hidden-context benchmark** workflow can be dispatched once the workflow is on the default branch and the `GOOGLE_API_KEY` Actions secret is configured.

## AWS retirement

Legacy source defines `MomentumStack` and `MomentumRequirementsStack` in `us-east-1` by default. Confirm the deployed account, region, stack status, actual dependencies and active traffic before deletion.

1. List CloudFormation resources for both stacks. Inventory the legacy API Gateway endpoint, webhooks, EventBridge rule, Lambdas, DynamoDB table and Vercel invocation role.
2. Confirm data retention, export any required `momentum-main` DynamoDB data, and verify the backup or export. The legacy CDK stack specifies a destructive table removal policy. Check inbound Slack or Teams integrations and external consumers before removing the endpoint.
3. After verifying the public GCP cutover, disconnect old webhooks and invocation paths. Delete the dedicated stacks in the confirmed account. Preserve shared IAM or OIDC resources still used by other deployments. Confirm CloudFormation reports deletion and inspect for retained resources that need explicit disposition.
4. Remove obsolete AWS deployment variables from the Vercel project after the rollback window and verify that traffic no longer reaches the old endpoint.

[AWS CloudFormation stack deletion](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cfn-console-delete-stack.html)
