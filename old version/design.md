# Momentum — Technical Design Document

> **Version**: 1.0 · **Date**: 2026-03-05
> **Stack**: AWS Lambda · DynamoDB · API Gateway · EventBridge · Strands Agents SDK · Amazon Bedrock

---

## 1. System Architecture Overview

```mermaid
graph LR
    subgraph "External"
        S["Slack / Teams"]
    end

    subgraph "AWS Edge"
        APIGW["API Gateway<br/>(REST, API Key Auth)"]
    end

    subgraph "Event Bus"
        EB["Amazon EventBridge"]
    end

    subgraph "Compute — AWS Lambda"
        WH["webhook_handler"]
        ORCH["agent_orchestrator"]
        DEC["decoder_agent"]
        ARCH["architect_agent"]
        DIP["diplomat_agent"]
        CAL["calendar_sync"]
    end

    subgraph "Data"
        DDB["DynamoDB<br/>(Single-Table)"]
    end

    subgraph "AI"
        BR["Amazon Bedrock<br/>Claude 3 Haiku / Nova Micro"]
    end

    S -->|Webhook POST| APIGW
    APIGW -->|Route /webhook| WH
    WH -->|PutEvents| EB
    EB -->|message.received| ORCH
    ORCH --> DEC
    DEC -->|ambiguity_flag: true| DIP
    DEC -->|Task created| ARCH
    ARCH --> CAL
    DIP -->|Draft response| DDB
    DEC --> DDB
    ARCH --> DDB
    ORCH --> BR
    DEC --> BR
    DIP --> BR
```

---

## 2. Data Flow — Lambda Trigger Sequence

### 2.1 Happy Path (Unambiguous Message)

```
1. Slack/Teams → POST /webhook → API Gateway
2. API Gateway → webhook_handler Lambda
    ├─ Verify HMAC signature
    ├─ Normalize payload (Slack vs Teams schema)
    └─ Emit EventBridge event: { source: "momentum", detail-type: "message.received" }
3. EventBridge → Rule matches "message.received" → agent_orchestrator Lambda
4. agent_orchestrator →
    ├─ Load user's CognitiveProfile from DynamoDB
    ├─ Invoke Decoder agent (Claude 3 Haiku)
    │   └─ Returns: { action, context, hard_deadline, ambiguity_flag: false }
    ├─ Write Task to DynamoDB
    └─ Invoke Architect agent (Nova Micro)
        ├─ Decompose into 15-min blocks
        ├─ Write WorkBlocks to DynamoDB
        └─ Trigger calendar_sync Lambda (async invoke)
5. calendar_sync → Google/Outlook Calendar API → Events created
```

### 2.2 Ambiguous Path (Diplomat MVP)

```
1–3. Same as Happy Path
4. agent_orchestrator →
    ├─ Invoke Decoder → { ambiguity_flag: true, ambiguous_elements: [...] }
    ├─ Write raw message to DynamoDB (status: "pending_clarification")
    └─ Invoke Diplomat agent (Claude 3 Haiku)
        ├─ Analyze tone (aggressive / passive / neutral)
        ├─ Check Conversation Memory in DynamoDB
        ├─ Generate draft clarification with 2 interpretations
        └─ Write DraftResponse to DynamoDB
5. Dashboard polls / WebSocket push → User reviews & approves draft
6. Approved → Send clarification via Slack/Teams API
```

---

## 3. DynamoDB Single-Table Design

### 3.1 Design Principles

- **Single table** `momentum-main` to minimize Free Tier table count
- **Composite primary key**: `PK` (Partition Key) + `SK` (Sort Key)
- **GSI-1**: `GSI1PK` + `GSI1SK` for access pattern inversion
- **TTL** on ephemeral entities (messages, draft responses)

### 3.2 Entity Schema

| Entity | PK | SK | Attributes | TTL |
|--------|----|----|-----------|-----|
| **CognitiveProfile** | `USER#<userId>` | `PROFILE#v0` | `focus_mode`, `tone_preference`, `auto_send`, `timezone`, `calendar_provider`, `updated_at` | — |
| **Task** | `USER#<userId>` | `TASK#<taskId>` | `action`, `context`, `hard_deadline`, `status`, `source_message_id`, `ambiguity_flag`, `created_at` | 30 days |
| **WorkBlock** | `TASK#<taskId>` | `BLOCK#<seq>` | `title`, `duration_min`, `start_time`, `end_time`, `status`, `calendar_event_id` | 30 days |
| **Message** | `USER#<userId>` | `MSG#<timestamp>#<msgId>` | `raw_text`, `source` (slack/teams), `sender_id`, `thread_id`, `decoded_payload`, `ambiguity_flag` | 30 days |
| **DraftResponse** | `USER#<userId>` | `DRAFT#<draftId>` | `target_sender`, `body`, `tone_mode` (FIRM/GENTLE), `status` (pending/approved/sent), `created_at` | 7 days |
| **ConversationMemory** | `USER#<userId>` | `CONVO#<threadId>` | `resolved_questions[]`, `sender_context{}`, `last_updated` | 7 days |

### 3.3 Access Patterns

| Access Pattern | Key Condition | Index |
|---------------|--------------|-------|
| Get user profile | `PK = USER#<userId>`, `SK = PROFILE#v0` | Table |
| List user's active tasks | `PK = USER#<userId>`, `SK begins_with TASK#` | Table |
| Get work blocks for a task | `PK = TASK#<taskId>`, `SK begins_with BLOCK#` | Table |
| Get recent messages for user | `PK = USER#<userId>`, `SK begins_with MSG#`, ScanIndexForward=false, Limit=20 | Table |
| Get pending drafts for user | `PK = USER#<userId>`, `SK begins_with DRAFT#`, filter `status = pending` | Table |
| Get conversation memory for thread | `PK = USER#<userId>`, `SK = CONVO#<threadId>` | Table |
| List tasks by deadline (cross-user) | `GSI1PK = STATUS#active`, `GSI1SK = <hard_deadline>` | GSI-1 |

### 3.4 GSI-1 Mapping

| Entity | GSI1PK | GSI1SK |
|--------|--------|--------|
| Task | `STATUS#<status>` | `<hard_deadline>` |
| DraftResponse | `STATUS#<status>` | `<created_at>` |

### 3.5 Capacity Planning (Free Tier)

| Resource | Free Tier Limit | Projected Usage |
|----------|----------------|-----------------|
| DynamoDB RCU | 25 RCU | ~15 RCU (100 users, avg 10 reads/min) |
| DynamoDB WCU | 25 WCU | ~8 WCU (100 users, avg 5 writes/min) |
| DynamoDB Storage | 25 GB | < 1 GB (30-day TTL) |
| Lambda Invocations | 1M/month | ~300K (100 users × 100 msgs/day × 30 days) |
| Lambda Duration | 400K GB-s | ~50K GB-s (128 MB × avg 400 ms) |
| API Gateway | 1M calls/month | ~300K calls/month |

---

## 4. Strands Agents SDK — Class Structure

### 4.1 Shared Base

```python
# agents/base.py
from strands import Agent
from strands.models.bedrock import BedrockModel
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("momentum-main")

def get_haiku_model() -> BedrockModel:
    """Claude 3 Haiku — used for reasoning-heavy tasks (Decoder, Diplomat)."""
    return BedrockModel(
        model_id="anthropic.claude-3-haiku-20240307-v1:0",
        max_tokens=1024,
        temperature=0.2,
    )

def get_nova_model() -> BedrockModel:
    """Amazon Nova Micro — used for speed-critical tasks (Architect)."""
    return BedrockModel(
        model_id="amazon.nova-micro-v1:0",
        max_tokens=512,
        temperature=0.1,
    )
```

### 4.2 The Decoder Agent

```python
# agents/decoder.py
from strands import Agent, tool
from agents.base import get_haiku_model, table

DECODER_SYSTEM_PROMPT = """You are the Decoder agent for Momentum.
Given a workplace message, extract:
1. Action — the specific task being requested
2. Context — any supporting details or constraints
3. Hard_Deadline — the absolute deadline (ISO-8601) or null

If the message is ambiguous and you cannot determine a clear Action,
set ambiguity_flag to true and list the ambiguous_elements.

Respond ONLY in valid JSON."""

@tool
def save_task(user_id: str, task_payload: dict) -> dict:
    """Persist a decoded task to DynamoDB."""
    import uuid, datetime
    task_id = str(uuid.uuid4())
    item = {
        "PK": f"USER#{user_id}",
        "SK": f"TASK#{task_id}",
        "action": task_payload["action"],
        "context": task_payload.get("context", ""),
        "hard_deadline": task_payload.get("hard_deadline"),
        "ambiguity_flag": task_payload.get("ambiguity_flag", False),
        "status": "active",
        "created_at": datetime.datetime.utcnow().isoformat(),
    }
    table.put_item(Item=item)
    return {"task_id": task_id, "status": "created"}

decoder_agent = Agent(
    model=get_haiku_model(),
    system_prompt=DECODER_SYSTEM_PROMPT,
    tools=[save_task],
)
```

### 4.3 The Diplomat Agent (MVP)

```python
# agents/diplomat.py
from strands import Agent, tool
from agents.base import get_haiku_model, table

DIPLOMAT_SYSTEM_PROMPT = """You are the Diplomat agent for Momentum.
Your job is to draft polite, professional clarification requests.

Rules:
- If tone is AGGRESSIVE (score >= 0.7): draft a FIRM response.
  Acknowledge urgency, but request specific deliverable details.
- If tone is PASSIVE (score <= 0.3): draft a GENTLE response.
  Proactively propose a timeline and ask for confirmation.
- If tone is NEUTRAL: draft a BALANCED clarification.
  Include the ambiguous elements and suggest 2 interpretations.
- ALWAYS check conversation memory before asking a previously-resolved question.

Respond with JSON: { "tone_mode", "draft_body", "interpretations": [] }"""

@tool
def analyze_tone(message: str) -> dict:
    """Compute a tone score for the inbound message.
    Returns: { 'label': str, 'score': float }"""
    aggressive_signals = ["!!!", "ASAP", "NOW", "URGENT", "IMMEDIATELY"]
    passive_signals = ["maybe", "could you", "when you get a chance", "probably"]
    
    upper = message.upper()
    agg_hits = sum(1 for s in aggressive_signals if s in upper)
    pas_hits = sum(1 for s in passive_signals if s.upper() in upper)
    
    if agg_hits > pas_hits:
        score = min(1.0, 0.5 + agg_hits * 0.15)
        return {"label": "Aggressive", "score": score}
    elif pas_hits > agg_hits:
        score = max(0.0, 0.5 - pas_hits * 0.15)
        return {"label": "Passive", "score": score}
    return {"label": "Neutral", "score": 0.5}

@tool
def load_conversation_memory(user_id: str, thread_id: str) -> dict:
    """Load prior conversation context to avoid re-asking resolved questions."""
    response = table.get_item(
        Key={"PK": f"USER#{user_id}", "SK": f"CONVO#{thread_id}"}
    )
    return response.get("Item", {"resolved_questions": [], "sender_context": {}})

@tool
def save_draft_response(user_id: str, draft: dict) -> dict:
    """Persist a draft clarification response for user review."""
    import uuid, datetime
    draft_id = str(uuid.uuid4())
    item = {
        "PK": f"USER#{user_id}",
        "SK": f"DRAFT#{draft_id}",
        "target_sender": draft["target_sender"],
        "body": draft["draft_body"],
        "tone_mode": draft["tone_mode"],
        "status": "pending",
        "created_at": datetime.datetime.utcnow().isoformat(),
    }
    table.put_item(Item=item)
    return {"draft_id": draft_id, "status": "pending_review"}

@tool
def save_conversation_memory(user_id: str, thread_id: str, memory: dict) -> dict:
    """Update conversation memory with newly resolved questions."""
    import datetime
    table.put_item(Item={
        "PK": f"USER#{user_id}",
        "SK": f"CONVO#{thread_id}",
        "resolved_questions": memory.get("resolved_questions", []),
        "sender_context": memory.get("sender_context", {}),
        "last_updated": datetime.datetime.utcnow().isoformat(),
    })
    return {"status": "memory_updated"}

diplomat_agent = Agent(
    model=get_haiku_model(),
    system_prompt=DIPLOMAT_SYSTEM_PROMPT,
    tools=[analyze_tone, load_conversation_memory, save_draft_response, save_conversation_memory],
)
```

### 4.4 The Architect Agent

```python
# agents/architect.py
from strands import Agent, tool
from agents.base import get_nova_model, table

ARCHITECT_SYSTEM_PROMPT = """You are the Architect agent for Momentum.
Given a Task and a user's Cognitive Profile, decompose the task into
work blocks of at most 15 minutes each.

Rules:
- If focus_mode is "deep_work": cluster blocks into one contiguous slot.
- If focus_mode is "pomodoro": insert 5-min breaks every 2 blocks.
- If total estimated time > time until hard_deadline: flag as "at_risk".

Respond with JSON: { "blocks": [...], "at_risk": bool, "total_minutes": int }"""

@tool
def load_cognitive_profile(user_id: str) -> dict:
    """Load the user's cognitive profile from DynamoDB."""
    response = table.get_item(
        Key={"PK": f"USER#{user_id}", "SK": "PROFILE#v0"}
    )
    return response.get("Item", {
        "focus_mode": "pomodoro",
        "tone_preference": "neutral",
        "auto_send": False,
    })

@tool
def save_work_blocks(task_id: str, blocks: list) -> dict:
    """Persist generated work blocks to DynamoDB."""
    import datetime
    with table.batch_writer() as batch:
        for i, block in enumerate(blocks):
            batch.put_item(Item={
                "PK": f"TASK#{task_id}",
                "SK": f"BLOCK#{i:04d}",
                "title": block["title"],
                "duration_min": block["duration_min"],
                "start_time": block.get("start_time"),
                "end_time": block.get("end_time"),
                "status": "scheduled",
                "created_at": datetime.datetime.utcnow().isoformat(),
            })
    return {"blocks_created": len(blocks)}

architect_agent = Agent(
    model=get_nova_model(),
    system_prompt=ARCHITECT_SYSTEM_PROMPT,
    tools=[load_cognitive_profile, save_work_blocks],
)
```

### 4.5 Agent Orchestrator

```python
# agents/orchestrator.py
from agents.decoder import decoder_agent
from agents.diplomat import diplomat_agent
from agents.architect import architect_agent
from agents.base import table

def handle_message(event: dict) -> dict:
    """Main orchestration entry point, invoked by the agent_orchestrator Lambda."""
    user_id = event["user_id"]
    message = event["message"]
    thread_id = event.get("thread_id", "default")

    # Step 1: Decode the message
    decode_result = decoder_agent(
        f"Decode this message for user {user_id}: {message}"
    )

    # Step 2: Route based on ambiguity
    if decode_result.get("ambiguity_flag"):
        # Diplomat path (MVP)
        diplomat_result = diplomat_agent(
            f"User: {user_id}, Thread: {thread_id}, "
            f"Message: {message}, "
            f"Ambiguous elements: {decode_result.get('ambiguous_elements')}"
        )
        return {"path": "diplomat", "result": diplomat_result}
    else:
        # Architect path
        architect_result = architect_agent(
            f"User: {user_id}, "
            f"Task: {decode_result}, "
            f"Decompose into 15-min blocks."
        )
        return {"path": "architect", "result": architect_result}
```

---

## 5. AWS Infrastructure — CDK Stack

```python
# infra/momentum_stack.py  (CDK construct outline)
#
# API Gateway (REST) ─── webhook_handler (Lambda, 128MB, 30s timeout)
#       │
#       └──► EventBridge Default Bus
#                 │
#                 └── Rule: source="momentum" ──► agent_orchestrator (Lambda, 256MB, 30s)
#                                                       │
#                                                       ├── decoder_agent   (inline)
#                                                       ├── diplomat_agent  (inline)
#                                                       ├── architect_agent (inline)
#                                                       └── calendar_sync   (Lambda, 128MB, 15s, async)
#
# DynamoDB Table: momentum-main
#   - BillingMode: PAY_PER_REQUEST
#   - GSI-1: GSI1PK (S), GSI1SK (S)
#   - TTL Attribute: ttl
#
# IAM Roles: least-privilege per Lambda
# CloudWatch: structured JSON, X-Ray tracing enabled
```

### 5.1 Lambda Configuration

| Function | Runtime | Memory | Timeout | Trigger |
|----------|---------|--------|---------|---------|
| `webhook_handler` | Python 3.12 | 128 MB | 30 s | API Gateway POST /webhook |
| `agent_orchestrator` | Python 3.12 | 256 MB | 30 s | EventBridge rule |
| `calendar_sync` | Python 3.12 | 128 MB | 15 s | Async Lambda invoke |

### 5.2 Environment Variables

| Variable | Value | Scope |
|----------|-------|-------|
| `TABLE_NAME` | `momentum-main` | All Lambdas |
| `EVENT_BUS_NAME` | `default` | webhook_handler |
| `BEDROCK_REGION` | `us-east-1` | agent_orchestrator |
| `SLACK_SIGNING_SECRET` | SSM SecureString ref | webhook_handler |

---

## 6. Security Architecture

```mermaid
graph TD
    A["Slack Webhook"] -->|HMAC-SHA256| B["API Gateway"]
    B -->|API Key + IAM| C["webhook_handler"]
    C -->|IAM Role| D["EventBridge"]
    D -->|IAM Role| E["agent_orchestrator"]
    E -->|IAM Role| F["DynamoDB"]
    E -->|IAM Role| G["Bedrock"]
    F -->|KMS Encryption| H["Data at Rest"]
```

| Layer | Mechanism |
|-------|-----------|
| Webhook Ingress | HMAC-SHA256 verification of Slack/Teams payload signature |
| API Gateway | API Key authentication + CORS restricted to known origins |
| Lambda → DynamoDB | IAM role with least-privilege (`dynamodb:GetItem`, `PutItem`, `Query`, `BatchWriteItem`) |
| Lambda → Bedrock | IAM role scoped to `bedrock:InvokeModel` on specific model ARNs |
| Data at Rest | DynamoDB server-side encryption (AWS-managed KMS) |
| Secrets | Slack signing secret stored in SSM Parameter Store (SecureString) |

---

## 7. Frontend — Next.js + shadcn/ui Dashboard

> **Version**: 2.0 · **Updated**: 2026-03-06
> **Stack replaced**: Single `index.html` (CDN React) → Next.js 16 + shadcn/ui + TypeScript + Tailwind CSS v4

### 7.1 Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Next.js 16 (App Router, Static Export) |
| UI Components | shadcn/ui (Radix UI primitives) |
| Styling | Tailwind CSS v4 + custom CSS variables |
| Language | TypeScript 5 |
| Icons | lucide-react |
| Notifications | Sonner (replaces deprecated shadcn toast) |
| Font | Inter (Google Fonts via next/font) |

### 7.2 Project Structure

```
momentum-ui/
├── src/
│   ├── app/
│   │   ├── globals.css          ← Dark glassmorphism theme + brand tokens
│   │   ├── layout.tsx           ← Root layout (dark mode, Inter font, Toaster)
│   │   └── page.tsx             ← Main dashboard page
│   ├── components/
│   │   ├── draft-card.tsx       ← Diplomat draft with tone badges + approve/discard
│   │   ├── task-table.tsx       ← Active tasks with status, progress, deadlines
│   │   ├── cognitive-profile-form.tsx ← Focus mode, ADHD mode, auto-send toggles
│   │   └── ui/                  ← shadcn/ui generated components
│   └── lib/
│       ├── types.ts             ← Shared TypeScript types
│       ├── mock-data.ts         ← Realistic mock data for local dev
│       └── utils.ts             ← shadcn cn() utility
```

### 7.3 Component → API Mapping

| Component | API Endpoint | DDB Access Pattern |
|-----------|-------------|-------------------|
| `DraftCard` list | `GET /drafts` | `PK=USER#<id>`, `SK begins_with DRAFT#` |
| `DraftCard` approve | `POST /drafts/{id}/approve` | UpdateItem `status = approved` |
| `TaskTable` | `GET /tasks` | `PK=USER#<id>`, `SK begins_with TASK#` |
| `CognitiveProfileForm` | `PUT /profile` | PutItem `SK=PROFILE#v0` |

### 7.4 Design Tokens

| Token | Value | Usage |
|-------|-------|-------|
| `--momentum-purple` | `hsl(253 91% 70%)` | Primary accent, glow, CTAs |
| `--momentum-teal` | `hsl(180 80% 50%)` | GENTLE tone, background blob |
| `--momentum-amber` | `hsl(38 95% 60%)` | At-risk tasks, urgent deadlines |
| `.glass` | `backdrop-filter: blur(14px)` | All card surfaces |

### 7.5 Running Locally

```powershell
cd C:\Users\dell\.gemini\antigravity\scratch\momentum\momentum-ui
npm run dev   # → http://localhost:3000
```

### 7.6 Connecting to Real API

```typescript
// .env.local
NEXT_PUBLIC_API_URL=https://<api-gateway-id>.execute-api.us-east-1.amazonaws.com/prod
NEXT_PUBLIC_API_KEY=<your-api-gateway-key>
```
