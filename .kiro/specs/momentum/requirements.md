# Momentum — Requirements Specification

> **Methodology**: EARS (Easy Approach to Requirements Syntax)

---

## 1. Product Vision

Momentum is a neuro-adaptive cognitive middleware that intercepts workplace communication from Slack and Microsoft Teams, decodes corporate ambiguity, and reformats it into clear, actionable information tailored to each user's cognitive profile.

---

## 2. Business Requirements

| ID | Requirement | Priority |
|----|------------|----------|
| BR-01 | Reduce average task-clarification round-trips by ≥ 50% | P0 |
| BR-02 | Support at least 100 concurrent users under AWS Free Tier constraints | P0 |
| BR-03 | Achieve < 3 s end-to-end latency from message receipt to agent response | P1 |
| BR-04 | Operate at $0 infrastructure cost using strictly AWS Free Tier services | P0 |
| BR-05 | Provide a personalized cognitive profile per user, tunable over time | P1 |

---

## 3. Functional Requirements — EARS Syntax

### 3.1 Core Platform (Ubiquitous)

| ID | EARS Requirement |
|----|-----------------|
| FR-001 | The **system** shall authenticate all inbound webhook payloads using HMAC-SHA256 signature verification. |
| FR-002 | The **system** shall store every processed message event in DynamoDB with a TTL of 30 days. |
| FR-003 | The **system** shall enforce per-user rate limits of 60 requests per minute via API Gateway throttling. |
| FR-004 | The **system** shall log all agent invocations and outputs to Amazon CloudWatch with structured JSON formatting. |
| FR-005 | The **system** shall encrypt all data at rest using AWS-managed KMS keys. |

### 3.2 The Decoder Agent (Event-Driven)

| ID | EARS Requirement |
|----|-----------------|
| FR-100 | **When** a new Slack or Teams message webhook is received, **the Decoder agent** shall parse the message body and extract exactly three fields: `Action`, `Context`, and `Hard_Deadline`. |
| FR-101 | **When** the Decoder extracts a deadline containing a relative time reference (e.g., "EOD", "next week"), **the system** shall resolve it to an absolute ISO-8601 timestamp using the user's configured timezone. |
| FR-102 | **When** the Decoder cannot identify a clear `Action` from the message, **the system** shall tag the message with `ambiguity_flag: true` and route it to the Diplomat agent. |
| FR-103 | **When** the Decoder identifies multiple discrete actions in a single message, **the system** shall split them into separate `Task` items, each with its own `Action`, `Context`, and `Hard_Deadline`. |

### 3.3 The Architect Agent (Event-Driven + State-Driven)

| ID | EARS Requirement |
|----|-----------------|
| FR-200 | **When** a new `Task` item is created by the Decoder, **the Architect agent** shall decompose it into granular work blocks of ≤ 15 minutes each, referencing the user's Cognitive Profile stored in DynamoDB. |
| FR-201 | **When** the Architect generates a schedule, **the system** shall create calendar events via the Google Calendar or Outlook Calendar API. |
| FR-202 | **While** the user's Cognitive Profile indicates `focus_mode: deep_work`, **the Architect agent** shall cluster all generated work blocks into a single contiguous time slot and suppress notification delivery. |
| FR-203 | **While** the user's Cognitive Profile indicates `focus_mode: pomodoro`, **the Architect agent** shall insert 5-minute breaks between every two consecutive work blocks. |
| FR-204 | **When** a task's estimated total duration exceeds the time remaining before its `Hard_Deadline`, **the Architect agent** shall flag the task as `at_risk` and notify the user with a revised priority ranking. |

### 3.4 The Diplomat Agent (Event-Driven — MVP)

| ID | EARS Requirement |
|----|-----------------|
| FR-300 | **When** the Decoder tags a message with `ambiguity_flag: true`, **the Diplomat agent** shall generate a polite clarification request addressed to the original message sender. |
| FR-301 | **When** drafting a clarification request, **the Diplomat agent** shall include the specific ambiguous element(s) identified by the Decoder and suggest two concrete interpretations for the sender to choose from. |
| FR-302 | **When** the Diplomat detects an `Aggressive` tone score ≥ 0.7 in the inbound message, **the system** shall draft a `FIRM` response that acknowledges urgency while requesting specific deliverable details. |
| FR-303 | **When** the Diplomat detects a `Passive` tone score ≤ 0.3 in the inbound message, **the system** shall draft a `GENTLE` response that proactively proposes a timeline and asks for confirmation. |
| FR-304 | **When** the Diplomat has previously processed a message from the same sender within the current conversation thread, **the system** shall reference prior context from the Conversation Memory store instead of re-asking resolved questions. |
| FR-305 | **When** the Diplomat generates a draft response, **the system** shall present it to the user for approval before sending, unless the user's profile has `auto_send: true` enabled. |

### 3.5 Unwanted Behavior Handling

| ID | EARS Requirement |
|----|-----------------|
| FR-400 | **If** a Lambda function execution exceeds 25 seconds, **then the system** shall terminate the invocation, return a `504 Gateway Timeout`, and enqueue a retry event to an SQS dead-letter queue. |
| FR-401 | **If** the DynamoDB consumed read/write capacity exceeds 80% of the Free Tier provisioned limit, **then the system** shall activate a circuit-breaker that queues non-critical writes and serves reads from a local cache. |
| FR-402 | **If** the Decoder receives a message in an unsupported language, **then the system** shall respond with a user-friendly error message and log the event for future language-support planning. |
| FR-403 | **If** the Diplomat agent fails to generate a response after 3 retry attempts, **then the system** shall escalate the message to the user's dashboard with a manual-review flag. |
| FR-404 | **If** the inbound webhook payload fails HMAC signature verification, **then the system** shall reject the request with HTTP 401 and log the source IP for security audit. |

### 3.6 Cognitive Profile Management (Event-Driven)

| ID | EARS Requirement |
|----|-----------------|
| FR-500 | **When** a user updates their cognitive preferences via the dashboard, **the system** shall persist the changes to the `CognitiveProfile` entity in DynamoDB within 500 ms. |
| FR-501 | **When** a new user is onboarded, **the system** shall initialize a default Cognitive Profile with `focus_mode: pomodoro`, `adhd_mode: false`, `tone_preference: neutral`, and `auto_send: false`. |
| FR-502 | **While** `adhd_mode` is enabled, **the Decoder agent** shall enforce a strict "High-Granularity" decomposition, splitting tasks into steps of ≤ 10 minutes instead of the default 15. |
| FR-503 | **While** `adhd_mode` is enabled, **the Diplomat agent** shall intercept all incoming "ASAP" or "Urgent" keywords and provide a "Social Buffer" response to clarify the exact hour of the deadline. |
| FR-504 | **When** `adhd_mode` is enabled, **the system** shall reformat all task descriptions into 2nd-person imperative checklists (e.g., "Do X", "Call Y"). |

---

## 4. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|------------|
| NFR-01 | **Latency** | P95 end-to-end response time ≤ 3 seconds (cold start inclusive). |
| NFR-02 | **Scalability** | Support 100 concurrent users with 0 provisioned capacity (on-demand DynamoDB + Lambda). |
| NFR-03 | **Cost** | Total monthly infrastructure cost = $0.00 (AWS Free Tier only). |
| NFR-04 | **Availability** | 99.5% uptime SLA (aligned with AWS Lambda SLA). |
| NFR-05 | **Security** | All API endpoints authenticated via API Gateway API keys + HMAC webhook verification. |
| NFR-06 | **Observability** | Structured JSON logs in CloudWatch; X-Ray tracing enabled on all Lambda functions. |
| NFR-07 | **Compliance** | No PII stored beyond user-provided display name and timezone. |

---

## 5. Acceptance Criteria Summary

| Feature | Test Scenario | Expected Outcome |
|---------|--------------|------------------|
| Decoder | Send `"Get the report to me by EOD Friday"` | Extracts `Action: deliver report`, `Deadline: <Friday 17:00 ISO>` |
| Decoder | Send `"Update docs and also fix the tests"` | Creates 2 separate Task items |
| Diplomat (MVP) | Send ambiguous `"Can you handle this?"` | Drafts gentle clarification with 2 interpretations |
| Diplomat (MVP) | Send aggressive `"DO THIS NOW!!!"` | Drafts firm response acknowledging urgency |
| Diplomat (MVP) | Send follow-up in same thread | Uses context memory, no re-ask |
| Architect | Task with 2-hour estimate, 1-hour window | Flags task as `at_risk` |
| System | DynamoDB at 80% capacity | Circuit-breaker activates |
