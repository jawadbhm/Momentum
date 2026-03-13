# Phase 2 & 3 Complete - Momentum Agents

## Implementation Summary

Phase 2 (Agent Core) and Phase 3 (State & Memory) have been successfully implemented and deployed.

### Phase 2: Agent Core - Diplomat MVP

#### Agents Implemented

1. **Decoder Agent** (`agents/decoder.py`)
   - Model: Claude 3 Haiku
   - Extracts Action, Context, and Hard_Deadline from messages
   - Detects ambiguity and splits multiple actions
   - Saves tasks to DynamoDB with TTL

2. **Diplomat Agent** (`agents/diplomat.py`)
   - Model: Claude 3 Haiku
   - Analyzes tone (Aggressive/Passive/Neutral)
   - Loads conversation memory to avoid re-asking
   - Drafts FIRM/GENTLE/BALANCED clarification requests
   - Saves draft responses for user approval

3. **Architect Agent** (`agents/architect.py`)
   - Model: Amazon Nova Micro (speed-optimized)
   - Loads user's Cognitive Profile
   - Decomposes tasks into ≤15-minute work blocks
   - Applies focus mode (deep_work or pomodoro)
   - Flags at-risk tasks when deadline is tight

4. **Orchestrator** (`agents/orchestrator.py`)
   - Routes messages to appropriate agents
   - Handles ambiguous vs clear message paths
   - Triggers calendar sync for work blocks

#### Lambda Layer

- Created `agents_layer` with all dependencies
- Includes strands-agents, boto3, and all required packages
- Properly structured for Lambda (`python/` directory)
- Excludes Windows-specific packages (pywin32)

### Phase 3: State & Memory

#### Cognitive Profile

- Seeded default profile for demo-user
- Focus mode: pomodoro
- Timezone: America/New_York
- Auto-send: false

#### DynamoDB Entities

All entities follow single-table design with proper PK/SK patterns:

- **CognitiveProfile**: `PK=USER#<id>`, `SK=PROFILE#v0`
- **Task**: `PK=USER#<id>`, `SK=TASK#<taskId>` (30-day TTL)
- **WorkBlock**: `PK=TASK#<taskId>`, `SK=BLOCK#<seq>` (30-day TTL)
- **DraftResponse**: `PK=USER#<id>`, `SK=DRAFT#<draftId>` (7-day TTL)
- **ConversationMemory**: `PK=USER#<id>`, `SK=CONVO#<threadId>` (7-day TTL)

#### GSI-1 Usage

- Tasks indexed by status and deadline
- Drafts indexed by status and creation time

### Architecture Flow

```
Webhook → EventBridge → Orchestrator
                           ├─ Decoder (Claude Haiku)
                           │   ├─ Ambiguous? → Diplomat (Claude Haiku)
                           │   │                  ├─ Tone Analysis
                           │   │                  ├─ Memory Check
                           │   │                  └─ Draft Response
                           │   └─ Clear? → Architect (Nova Micro)
                           │                  ├─ Load Profile
                           │                  ├─ Decompose Task
                           │                  └─ Calendar Sync
                           └─ DynamoDB (all agents)
```

### Testing

To test the full flow:

**Ambiguous Message:**
```powershell
$body = @{
  text="Can you handle the thing?"; 
  user_id="demo-user"; 
  thread_id="test-1"; 
  sender_id="alice"
} | ConvertTo-Json

Invoke-WebRequest -Uri "https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod/webhook" `
  -Method POST `
  -Body $body `
  -ContentType "application/json" `
  -Headers @{"x-api-key"="aJ8y2JHfRfaMJcLds4Uov73ZImmvSeu219kRN8VC"}
```

**Clear Message:**
```powershell
$body = @{
  text="Write the Q3 report by Friday 5pm"; 
  user_id="demo-user"; 
  thread_id="test-2"; 
  sender_id="bob"
} | ConvertTo-Json

Invoke-WebRequest -Uri "https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod/webhook" `
  -Method POST `
  -Body $body `
  -ContentType "application/json" `
  -Headers @{"x-api-key"="aJ8y2JHfRfaMJcLds4Uov73ZImmvSeu219kRN8VC"}
```

### Check Logs

```powershell
aws logs tail /aws/lambda/momentum-agent-orchestrator --since 5m --format short
```

### Query DynamoDB

```powershell
# Get user's tasks
aws dynamodb query --table-name momentum-main `
  --key-condition-expression "PK = :pk AND begins_with(SK, :sk)" `
  --expression-attribute-values '{":pk":{"S":"USER#demo-user"},":sk":{"S":"TASK#"}}'

# Get draft responses
aws dynamodb query --table-name momentum-main `
  --key-condition-expression "PK = :pk AND begins_with(SK, :sk)" `
  --expression-attribute-values '{":pk":{"S":"USER#demo-user"},":sk":{"S":"DRAFT#"}}'

# Get cognitive profile
aws dynamodb get-item --table-name momentum-main `
  --key '{"PK":{"S":"USER#demo-user"},"SK":{"S":"PROFILE#v0"}}'
```

### Cost Status

All resources remain within AWS Free Tier:
- Lambda invocations: < 1M/month
- DynamoDB: Pay-per-request (< 25 RCU/WCU)
- Bedrock: Pay-per-use (minimal for testing)

**Current monthly cost: ~$0.00** (Bedrock usage may incur minimal charges)

### Next Steps (Phase 4)

Phase 4 will implement:
- Dashboard APIs (GET /drafts, GET /tasks, PUT /profile)
- Frontend integration with real APIs
- Slack app registration and webhook configuration
- End-to-end integration testing
- CloudWatch dashboard for monitoring

### Files Created

```
infra/
├── agents/
│   ├── __init__.py
│   ├── base.py
│   ├── decoder.py
│   ├── diplomat.py
│   ├── architect.py
│   └── orchestrator.py
├── agents_layer/
│   ├── python/
│   │   ├── agents/
│   │   └── [all dependencies]
│   └── requirements.txt
├── scripts/
│   └── seed_profile.py
└── lambda/
    └── agent_orchestrator/
        └── index.py (updated)
```

### Deployment Commands

```powershell
# Deploy infrastructure
cd infra
.venv\Scripts\Activate.ps1
cdk deploy --require-approval never

# Seed cognitive profile
python scripts/seed_profile.py
```
