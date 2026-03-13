# Momentum System Architecture Diagram

```mermaid
graph TB
    subgraph "External Systems"
        SLACK["🔗 Slack/Teams<br/>Webhook Events"]
        CAL["📅 Google Calendar<br/>Outlook Calendar"]
    end

    subgraph "AWS Edge Layer"
        APIGW["🌐 API Gateway<br/>REST API + HMAC Auth<br/>Rate Limiting: 60/min"]
    end

    subgraph "Event Processing"
        EB["⚡ EventBridge<br/>Default Bus<br/>Event Routing"]
    end

    subgraph "Serverless Compute - AWS Lambda"
        WH["📨 webhook_handler<br/>128MB, 30s<br/>HMAC Verification"]
        ORCH["🎯 agent_orchestrator<br/>256MB, 30s<br/>Agent Coordination"]
        CALSYNC["📆 calendar_sync<br/>128MB, 15s<br/>Async Invocation"]
    end

    subgraph "AI Agent Layer - Strands SDK"
        DEC["🔍 Decoder Agent<br/>Claude 3 Haiku<br/>Extract: Action, Context, Deadline"]
        DIP["🤝 Diplomat Agent<br/>Claude 3 Haiku<br/>Tone Analysis + Draft Response"]
        ARCH["🏗️ Architect Agent<br/>Nova Micro<br/>15-min Work Blocks"]
    end

    subgraph "Data Layer"
        DDB["🗄️ DynamoDB<br/>Single Table: momentum-main<br/>On-Demand Billing<br/>TTL: 30 days"]
        SSM["🔐 SSM Parameter Store<br/>SecureString<br/>Slack Signing Secret"]
    end

    subgraph "AI Inference"
        BR["🧠 Amazon Bedrock<br/>Claude 3 Haiku (reasoning)<br/>Nova Micro (speed)"]
    end

    subgraph "Frontend"
        UI["💻 Next.js Dashboard<br/>Dark Glassmorphism<br/>ADHD Focus Shielding"]
    end

    %% Data Flow
    SLACK -->|POST /webhook| APIGW
    APIGW -->|Route + Auth| WH
    WH -->|PutEvents| EB
    EB -->|message.received| ORCH
    
    ORCH --> DEC
    DEC -->|ambiguity_flag: true| DIP
    DEC -->|Task created| ARCH
    ARCH -->|Async invoke| CALSYNC
    
    DEC --> BR
    DIP --> BR
    ARCH --> BR
    
    WH --> SSM
    ORCH --> DDB
    DEC --> DDB
    DIP --> DDB
    ARCH --> DDB
    
    CALSYNC --> CAL
    UI -->|API calls| APIGW
    
    %% Styling
    classDef aws fill:#ff9900,stroke:#232f3e,stroke-width:2px,color:#fff
    classDef agent fill:#8b5cf6,stroke:#4c1d95,stroke-width:2px,color:#fff
    classDef external fill:#10b981,stroke:#047857,stroke-width:2px,color:#fff
    classDef frontend fill:#3b82f6,stroke:#1e40af,stroke-width:2px,color:#fff
    
    class APIGW,EB,WH,ORCH,CALSYNC,DDB,SSM,BR aws
    class DEC,DIP,ARCH agent
    class SLACK,CAL external
    class UI frontend
```

## Architecture Highlights

### Event-Driven Flow
1. **Slack/Teams** → Webhook POST → **API Gateway**
2. **webhook_handler** → Verify HMAC → Emit event to **EventBridge**
3. **agent_orchestrator** → Route to appropriate **AI Agent**
4. **Agents** → Process via **Bedrock** → Store results in **DynamoDB**
5. **calendar_sync** → Create work blocks in **Google/Outlook Calendar**

### Three-Agent System
- **Decoder**: Parses corporate speak into structured data
- **Diplomat**: Analyzes tone and drafts professional responses
- **Architect**: Creates cognitive-load-aware work blocks

### AWS Free Tier Optimization
- **Lambda**: 1M invocations/month (300K projected)
- **DynamoDB**: On-demand billing, 25GB storage
- **Bedrock**: Nova Micro free tier tokens
- **Total Cost**: $0/month for demo usage

### Security & Compliance
- HMAC-SHA256 webhook verification
- API Gateway rate limiting (60 requests/min)
- IAM least-privilege roles
- Data encryption at rest (KMS)
- TTL-based data retention (30 days)