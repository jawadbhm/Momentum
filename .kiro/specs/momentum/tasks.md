# Momentum — Implementation Plan

> **Total Duration**: 24 hours · **Start**: T+0:00
> **MVP Focus**: Diplomat Agent

---

## Phase 1: Scaffolding (T+0:00 → T+4:00)

> **Goal**: CDK infrastructure deployed, DynamoDB table live, all Lambda stubs wired.

| # | Task | Duration | Dependencies | Implementation Notes |
|---|------|----------|-------------|-----------------------------------|
| 1.1 | Initialize CDK project | 30 min | — | `npx -y aws-cdk@latest init app --language python --generate-only ./` in `momentum-infra/` directory. |
| 1.2 | Install Python dependencies | 15 min | 1.1 | `pip install strands-agents strands-agents-builder boto3 aws-cdk-lib constructs` into a virtual environment. |
| 1.3 | Define DynamoDB single-table in CDK | 30 min | 1.1 | Create `momentum-main` table in `momentum_stack.py`: PK (S), SK (S), GSI-1 (GSI1PK/GSI1SK), BillingMode PAY_PER_REQUEST, TTL attribute `ttl`. |
| 1.4 | Create `webhook_handler` Lambda stub | 30 min | 1.1 | Write `lambda/webhook_handler.py`: accept POST, verify HMAC placeholder, emit EventBridge event `{ source: "momentum", detail-type: "message.received" }`. Return 200. |
| 1.5 | Create `agent_orchestrator` Lambda stub | 30 min | 1.1 | Write `lambda/agent_orchestrator.py`: EventBridge event consumer, log event, return `{ "status": "received" }`. |
| 1.6 | Create REST API Gateway in CDK | 30 min | 1.4 | Define API Gateway REST API with `POST /webhook` route pointing to `webhook_handler` Lambda. Add API Key and usage plan. |
| 1.7 | Wire EventBridge rule in CDK | 15 min | 1.4, 1.5 | Create rule matching `source: "momentum"`, `detail-type: "message.received"` → target: `agent_orchestrator` Lambda. |
| 1.8 | Deploy CDK stack | 30 min | 1.3–1.7 | `cdk bootstrap && cdk deploy --require-approval never`. Verify all resources in AWS Console. |
| 1.9 | Smoke test webhook endpoint | 15 min | 1.8 | `curl -X POST <api-gateway-url>/webhook -d '{"text":"hello"}' -H "Content-Type: application/json"`. Verify CloudWatch logs show event received in orchestrator. |

---

## Phase 2: Agent Core — Diplomat MVP (T+4:00 → T+12:00)

> **Goal**: Diplomat agent fully functional. Decodes ambiguity, analyzes tone, checks memory, drafts responses.

| # | Task | Duration | Dependencies | Implementation Notes |
|---|------|----------|-------------|-----------------------------------|
| 2.1 | Create `agents/base.py` | 30 min | 1.2 | Implement shared Bedrock model factories `get_haiku_model()` and `get_nova_model()`, DynamoDB table reference. See `design.md` §4.1. |
| 2.2 | Write `agents/diplomat.py` — tone analysis tool | 45 min | 2.1 | Implement `@tool analyze_tone(message)` using keyword-matching heuristic: aggressive signals (`!!!`, `ASAP`, `NOW`), passive signals (`maybe`, `could you`). Returns `{ label, score }`. |
| 2.3 | Write `agents/diplomat.py` — conversation memory tools | 45 min | 2.1 | Implement `@tool load_conversation_memory(user_id, thread_id)` and `@tool save_conversation_memory(user_id, thread_id, memory)`. Query/Put on `PK=USER#<id>`, `SK=CONVO#<threadId>`. |
| 2.4 | Write `agents/diplomat.py` — draft response tool | 30 min | 2.1 | Implement `@tool save_draft_response(user_id, draft)`. Write to DDB with `SK=DRAFT#<uuid>`, status `pending`. |
| 2.5 | Assemble Diplomat agent with system prompt | 30 min | 2.2–2.4 | Construct `diplomat_agent = Agent(model=get_haiku_model(), system_prompt=DIPLOMAT_SYSTEM_PROMPT, tools=[...])`. Prompt spec: FIRM/GENTLE/BALANCED logic, 2-interpretation rule, memory-check-first rule. |
| 2.6 | Write `agents/decoder.py` — message parser | 60 min | 2.1 | Implement Decoder agent: system prompt instructs Claude to extract `{ action, context, hard_deadline, ambiguity_flag, ambiguous_elements }`. Implement `@tool save_task(user_id, task_payload)`. |
| 2.7 | Write `agents/orchestrator.py` | 45 min | 2.5, 2.6 | Implement `handle_message(event)`: call Decoder → if `ambiguity_flag` route to Diplomat, else route to Architect (stub for now). See `design.md` §4.5. |
| 2.8 | Integrate orchestrator into `agent_orchestrator` Lambda | 30 min | 2.7 | Update `lambda/agent_orchestrator.py` to parse EventBridge detail, call `orchestrator.handle_message(event)`, return result. |
| 2.9 | Write unit tests for Diplomat — tone analysis | 30 min | 2.2 | `tests/test_diplomat.py`: Assert aggressive message → FIRM, passive → GENTLE, neutral → BALANCED. |
| 2.10 | Write unit tests for Diplomat — memory | 30 min | 2.3 | `tests/test_diplomat_memory.py`: Mock DDB, assert follow-up messages use cached context, no re-ask of resolved questions. |
| 2.11 | Write unit tests for Decoder | 30 min | 2.6 | `tests/test_decoder.py`: Assert multi-action split, relative deadline resolution, ambiguity detection. |
| 2.12 | End-to-end test: ambiguous message → draft response | 45 min | 2.8 | Send `"Can you handle the thing?"` to deployed webhook. Verify: Decoder flags ambiguity → Diplomat drafts response → DraftResponse appears in DynamoDB with status `pending`. |
| 2.13 | End-to-end test: aggressive tone → FIRM draft | 30 min | 2.8 | Send `"GET THIS DONE NOW!!!"` to webhook. Verify DraftResponse `tone_mode` = `FIRM`. |

---

## Phase 3: State & Memory (T+12:00 → T+18:00)

> **Goal**: Cognitive Profiles, Architect agent, and calendar integration operational.

| # | Task | Duration | Dependencies | Implementation Notes |
|---|------|----------|-------------|-----------------------------------|
| 3.1 | Seed default Cognitive Profile in DDB | 30 min | 1.8 | Write a `scripts/seed_profile.py` that puts a default `CognitiveProfile` item: `PK=USER#demo-user`, `SK=PROFILE#v0`, `focus_mode=pomodoro`, `adhd_mode=false`, `tone_preference=neutral`, `auto_send=false`, `timezone=America/New_York`. |
| 3.2 | Write `agents/architect.py` — profile loader tool | 30 min | 2.1 | Implement `@tool load_cognitive_profile(user_id)` — DDB GetItem on `PK=USER#<id>`, `SK=PROFILE#v0`. Return profile (including `adhd_mode`) or defaults. |
| 3.3 | Write `agents/architect.py` — block decomposition logic | 60 min | 3.2 | Implement `@tool save_work_blocks(task_id, blocks)`. System prompt instructs Nova Micro to split into ≤15-min blocks. Deep_work → cluster. Pomodoro → insert breaks. If total > deadline window → `at_risk: true`. |
| 3.4 | Assemble Architect agent | 30 min | 3.2, 3.3 | Construct `architect_agent = Agent(model=get_nova_model(), system_prompt=ARCHITECT_SYSTEM_PROMPT, tools=[...])`. Prompt must handle `adrh_mode` buffer blocks (FR-503). |
| 3.5 | Update orchestrator for Architect routing | 15 min | 3.4 | In `orchestrator.py`, replace Architect stub with real agent invocation. Route non-ambiguous Decoder output → Architect. |
| 3.6 | Create `lambda/calendar_sync.py` stub | 30 min | 3.4 | Lambda that receives work blocks from Architect (async invoke), logs "would create calendar event for block X". Placeholder for Google/Outlook API integration. |
| 3.7 | Wire `calendar_sync` Lambda in CDK | 15 min | 3.6, 1.8 | Add Lambda to CDK stack. Grant `agent_orchestrator` permission to invoke it asynchronously. Redeploy. |
| 3.8 | Write unit tests for Architect | 45 min | 3.4 | `tests/test_architect.py`: Assert pomodoro breaks exist, deep_work clusters, at_risk flagging when duration > deadline. |
| 3.9 | End-to-end test: clear message → scheduled blocks | 30 min | 3.5 | Send `"Write the Q3 report by Friday 5pm"` to webhook. Verify: Decoder extracts action + deadline → Architect creates work blocks in DDB → `calendar_sync` logs events. |
| 3.10 | Implement Cognitive Profile update API | 45 min | 3.1 | Add `PUT /profile` route to API Gateway → new `profile_handler` Lambda. Accepts JSON body, writes to DDB. CDK update + deploy. |
| 3.11 | Implement HMAC webhook verification | 30 min | 1.4 | Update `webhook_handler.py` to verify `X-Slack-Signature` header using `SLACK_SIGNING_SECRET` from SSM. Reject invalid signatures with 401. |

---

## Phase 4: Integration & Polish (T+18:00 → T+24:00)

> **Goal**: Dashboard connected, Slack bot registered, demo-ready.

| # | Task | Duration | Dependencies | Implementation Notes |
|---|------|----------|-------------|---|
| 4.1 | Build dashboard API — list pending drafts | 30 min | 2.4 | Add `GET /drafts` route to API Gateway → `drafts_handler` Lambda. Query DDB: `PK=USER#<userId>`, `SK begins_with DRAFT#`, filter `status=pending`. |
| 4.2 | Build dashboard API — approve/reject draft | 30 min | 4.1 | Add `POST /drafts/{draftId}/approve` route. Update DDB item status to `approved`. If `approved`, trigger Slack message send (stub). |
| 4.3 | Build dashboard API — list active tasks | 30 min | 3.5 | Add `GET /tasks` route. Query DDB: `PK=USER#<userId>`, `SK begins_with TASK#`. Return with work blocks. |
| 4.4 | Update React dashboard frontend | 60 min | 4.1–4.3 | Update existing `frontend/index.html`: replace mocked agent simulator with real API calls to `/drafts`, `/tasks`, `/profile`. Implement high-visibility ADHD Mode and Pomodoro toggles. |
| 4.5 | Register Slack app & configure webhook URL | 30 min | 1.8 | In Slack API console: create app, enable Events API, set Request URL to `<api-gateway-url>/webhook`, subscribe to `message.channels` event. Copy Signing Secret to SSM. |
| 4.6 | End-to-end integration test: Slack → Dashboard | 45 min | 4.4, 4.5 | Post ambiguous message in Slack channel → verify Diplomat draft appears in dashboard → approve → verify response sent back (or logged). |
| 4.7 | Add CloudWatch dashboard | 30 min | 4.6 | CDK: create CloudWatch dashboard with widgets for Lambda invocations, errors, duration, DDB consumed capacity, Bedrock invocations. |
| 4.8 | Write `README.md` | 30 min | All | Project overview, architecture diagram link, setup instructions (CDK deploy, seed profile, Slack config), environment variable listing. |
| 4.9 | Final smoke test: full Diplomat flow | 30 min | All | Post 3 test messages to Slack: (1) ambiguous → GENTLE draft, (2) aggressive → FIRM draft, (3) clear → Architect blocks. Verify all in DDB and dashboard. |
| 4.10 | Final smoke test: full Architect flow | 30 min | All | Post `"Complete the design review by tomorrow 3pm"` → verify work blocks appear in DDB with correct durations and status. |
| 4.11 | Tag release & cleanup | 15 min | All | `git tag v0.1.0-hackathon && git push --tags`. Remove any test data from DDB. Document known limitations in README. |

---

## Milestone Summary

```mermaid
gantt
    title Momentum Build Timeline
    dateFormat HH:mm
    axisFormat %H:%M

    section Phase 1 - Scaffolding
    CDK Init & Table           :p1a, 00:00, 1h
    Lambda Stubs & API GW      :p1b, after p1a, 1.5h
    EventBridge Wiring         :p1c, after p1b, 0.5h
    Deploy & Smoke Test        :p1d, after p1c, 1h

    section Phase 2 - Agent Core (MVP)
    Base + Diplomat Agent      :p2a, 04:00, 3h
    Decoder Agent              :p2b, after p2a, 1h
    Orchestrator               :p2c, after p2b, 1.25h
    Unit Tests                 :p2d, after p2c, 1.5h
    E2E Tests                  :p2e, after p2d, 1.25h

    section Phase 3 - State & Memory
    Cognitive Profile + Seed   :p3a, 12:00, 1h
    Architect Agent            :p3b, after p3a, 2h
    Calendar Sync Stub         :p3c, after p3b, 0.75h
    Tests & Profile API        :p3d, after p3c, 2.25h

    section Phase 4 - Integration
    Dashboard APIs             :p4a, 18:00, 1.5h
    Frontend Update            :p4b, after p4a, 1h
    Slack Integration          :p4c, after p4b, 1.25h
    Monitoring & Docs          :p4d, after p4c, 1h
    Final Testing & Release    :p4e, after p4d, 1.25h
```

---

## Risk Register

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Bedrock cold starts → > 3s latency | P95 SLA breach | Use provisioned concurrency on `agent_orchestrator` if within Free Tier; fallback to smaller prompts |
| Free Tier DDB throttling | Dropped writes | Circuit-breaker (FR-401) + exponential backoff |
| Slack webhook retry storms | Duplicate processing | Idempotency key on `message_id` in DDB conditional put |
| Claude 3 Haiku hallucinated JSON | Agent crash | Strict JSON schema validation + retry with reprompt |
| CDK deploy failures | Phase 1 blocked | Pre-validate with `cdk synth` before deploy |

---

## Definition of Done

- [ ] All 4 phases complete
- [ ] Diplomat MVP: ambiguous message → draft response → user approval → send
- [ ] Architect: clear task → 15-min blocks → calendar sync (stub)
- [ ] All unit tests passing (`pytest tests/`)
- [ ] 3 end-to-end tests passing (ambiguous, aggressive, clear)
- [ ] Dashboard displays pending drafts and active tasks from live API
- [ ] DynamoDB consumed capacity < 80% of Free Tier limits
- [ ] CloudWatch dashboard operational
- [ ] README.md with setup and architecture documentation
