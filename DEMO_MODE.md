# Live Data Mode — Connected to AWS API

This dashboard is now configured to fetch **live data** from the AWS API Gateway endpoints.

## API Endpoints

The dashboard connects to:
```
https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod
```

### Active Endpoints
- `GET /drafts?user_id=demo-user` - Lists pending draft responses
- `GET /tasks?user_id=demo-user` - Lists active tasks
- `GET /profile?user_id=demo-user` - Gets cognitive profile
- `PUT /profile` - Updates cognitive profile

## Data Flow

1. **Slack Message** → Webhook → EventBridge → Orchestrator
2. **Decoder Agent** → Extracts action/context/deadline
3. **Diplomat Agent** (if ambiguous) → Creates draft response in DynamoDB
4. **Architect Agent** (if clear) → Creates task and work blocks in DynamoDB
5. **Dashboard** → Polls API every 10 seconds → Displays drafts and tasks

## Testing with Slack

### Send an Ambiguous Message
In your Slack channel where the Momentum bot is invited:
```
Can you handle the thing?
```

**Expected**: Draft response appears in dashboard within ~10 seconds

### Send an Aggressive Message
```
GET THIS DONE NOW!!!
```

**Expected**: FIRM tone draft (purple badge) appears in dashboard

### Send a Clear Task
```
Complete the Q3 report by Friday 5pm
```

**Expected**: Task appears in dashboard with deadline

## Switching Back to Mock Data (for screenshots)

If you need to use mock data again for demo screenshots, replace the `fetchData` function in `src/app/page.tsx` with the mock data version documented in git history or the previous version of this file.
