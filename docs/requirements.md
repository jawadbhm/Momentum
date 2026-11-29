# MOMENTUM v2 requirements

| ID | Requirement | Verification |
| --- | --- | --- |
| R1 | Accept an anonymized workplace request in a public, zero-login Next.js workspace. | Verify the production Vercel URL in a browser without an account. |
| R2 | Analyze the request into `AmbiguityAnalysis` and ask up to three questions when the score is at least 0.60. | Exercise the clear and ambiguous routes and validate their schemas. |
| R3 | Resume the same ADK invocation with the original request and answers. | Verify that Stage 1 runs once and that Stage 2 receives the requested context. |
| R4 | Stream synthesis over SSE and render the validated execution plan and stakeholder reply in separate, copyable tabs. | Observe a partial delta before the final plan and test both copy controls. |
| R5 | Attach transition, model, timing, and usage metadata to application responses. | Open Inspect Trace during a run and compare it with the HTTP stream. |
| R6 | Target less than 1,500 ms to the first synthesis content. | Measure P50 and P95 synthesis TTFT against live Gemini. |
| R7 | Compare raw Gemini with MOMENTUM on 40 hidden-context cases. | Run the manual benchmark and reproduce its scores from the saved attempts. |
| R8 | Run frontend and backend lint and type checks plus five deterministic smoke tests on PRs. | Verify both GitHub jobs on the migration PR. |
| R9 | Remove the AWS source and vendored binaries from the deployed revision and keep the clean checkout below 2 MB before dependency install. | Measure a shallow clone and verify the absence of `infra/`, AWS runtime dependencies and committed environments. |
| R10 | Retire the dedicated AWS deployment after validating the public cutover and handling retained data. | Confirm the CloudFormation stacks and their recorded dependencies after teardown. |

The scope is a zero-login request-to-plan demo with transient runs. The prior BRD and tracker CSV examples remain available in the requirements archive.
