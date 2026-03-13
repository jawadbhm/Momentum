# Momentum Dashboard — Quick Start

## Running the Dashboard

```bash
cd momentum-ui
npm run dev
```

Open http://localhost:3000 in your browser.

## What You'll See

The dashboard displays three main sections:

1. **Settings** — Toggle your cognitive profile:
   - Focus Mode: Pomodoro (25-min blocks) ↔ Deep Work (extended sessions)
   - Auto-Send: Enable/disable automatic draft approval

2. **Pending Drafts** — Review AI-generated clarification requests:
   - FIRM tone (purple badge) — for aggressive messages
   - GENTLE tone (teal badge) — for passive messages
   - BALANCED tone (gray badge) — for neutral messages
   - Approve & Send or Reject buttons

3. **Active Tasks** — View your task queue:
   - Action and context
   - Deadline tracking (overdue tasks highlighted in red)
   - Ambiguity flags (amber badge)

## API Endpoints

The dashboard connects to:
```
https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod
```

- `GET /drafts?user_id=demo-user` — List pending drafts
- `GET /tasks?user_id=demo-user` — List active tasks
- `GET /profile?user_id=demo-user` — Get cognitive profile
- `PUT /profile` — Update cognitive profile

## Testing Without Slack

To test the dashboard with mock data, you can manually insert items into DynamoDB:

### Add a Test Draft
```python
import boto3
from datetime import datetime
import uuid

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('momentum-main')

table.put_item(Item={
    'PK': 'USER#demo-user',
    'SK': f'DRAFT#{uuid.uuid4()}',
    'target_sender': 'Alice',
    'body': 'Hi Alice, I need clarification on your request. Did you mean:\n1. Complete the Q3 report by Friday\n2. Review the Q3 report draft by Friday\n\nPlease confirm which one.',
    'tone_mode': 'BALANCED',
    'status': 'pending',
    'created_at': datetime.utcnow().isoformat(),
})
```

### Add a Test Task
```python
table.put_item(Item={
    'PK': 'USER#demo-user',
    'SK': f'TASK#{uuid.uuid4()}',
    'action': 'Complete Q3 financial report',
    'context': 'Include revenue projections and expense breakdown',
    'hard_deadline': '2026-03-10T17:00:00Z',
    'status': 'active',
    'ambiguity_flag': False,
    'created_at': datetime.utcnow().isoformat(),
})
```

## Styling

The dashboard uses a dark glassmorphism aesthetic:
- Backdrop blur effects on cards
- Purple accents for primary actions
- Amber for warnings/urgent states
- Teal for gentle/subtle states

All styling follows the protocol in `.kiro/skills/momentum-ui.md`.

## Next Steps

1. Register a Slack app and configure the webhook URL
2. Send test messages to Slack to generate real drafts and tasks
3. Approve drafts from the dashboard
4. Watch tasks appear as you send messages

## Troubleshooting

**Dashboard shows "Failed to connect to API"**
- Check that the API Gateway endpoint is correct
- Verify CORS is enabled on the API
- Check browser console for detailed error messages

**Profile updates don't persist**
- Verify the profile exists in DynamoDB (`PK=USER#demo-user`, `SK=PROFILE#v0`)
- Check Lambda logs in CloudWatch

**No drafts or tasks appear**
- Run the seed script: `python infra/scripts/seed_profile.py`
- Manually insert test data (see above)
- Send a test message to the webhook endpoint
