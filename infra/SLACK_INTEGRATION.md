# Slack Integration Guide

## Webhook Handler Updates

The `webhook_handler` Lambda has been updated to support the Slack Events API format:

### Features

1. **URL Verification**: Responds to Slack's `url_verification` challenge with the challenge string
2. **Event Callback Handling**: Parses Slack message events from `event.text` format
3. **Bot Message Filtering**: Ignores messages with `bot_id` to prevent infinite loops
4. **Slack User Mapping**: Extracts Slack user ID and channel information

### Slack Event Format

The handler now expects Slack Events API payloads:

```json
{
  "type": "event_callback",
  "event": {
    "type": "message",
    "text": "Can you handle the thing?",
    "user": "U12345678",
    "channel": "C12345678",
    "ts": "1234567890.123456",
    "thread_ts": "1234567890.123456"
  }
}
```

### URL Verification

When Slack sends a verification challenge:

```json
{
  "type": "url_verification",
  "challenge": "3eZbrw1aBm2rZgRNFdxV2595E9CY3gmdALWMmHkvFXO7tYXAYM8P"
}
```

The handler responds with HTTP 200 and the challenge string in the body.

## Slack App Configuration

### 1. Create Slack App

1. Go to https://api.slack.com/apps
2. Click "Create New App" → "From scratch"
3. Name: "Momentum"
4. Select your workspace

### 2. Enable Event Subscriptions

1. Navigate to "Event Subscriptions" in the sidebar
2. Toggle "Enable Events" to ON
3. Set Request URL to:
   ```
   https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod/webhook
   ```
4. Wait for Slack to verify the URL (should show ✓ Verified)

### 3. Subscribe to Bot Events

Add these bot event subscriptions:
- `message.channels` - Listen to messages in public channels
- `message.groups` - Listen to messages in private channels
- `message.im` - Listen to direct messages

### 4. Install App to Workspace

1. Navigate to "Install App" in the sidebar
2. Click "Install to Workspace"
3. Authorize the app

### 5. Invite Bot to Channel

In your Slack workspace:
```
/invite @Momentum
```

## Testing

### Test 1: URL Verification (Automatic)

When you save the Request URL in Slack's Event Subscriptions, Slack automatically sends a verification challenge. The webhook should respond with the challenge string.

**Expected Result**: Green checkmark next to Request URL

### Test 2: Send a Message

In a channel where the bot is invited:
```
Can you handle the thing?
```

**Expected Behavior**:
1. Webhook receives the message
2. Stores it in DynamoDB (`USER#demo-user`, `SK=MSG#...`)
3. Emits EventBridge event
4. Orchestrator processes the message
5. Decoder detects ambiguity
6. Diplomat drafts a clarification response
7. Draft appears in DynamoDB (`USER#demo-user`, `SK=DRAFT#...`)
8. Draft appears in the dashboard

### Test 3: Aggressive Tone

```
GET THIS DONE NOW!!!
```

**Expected**: FIRM tone draft response

### Test 4: Passive Tone

```
Maybe you could look at this when you get a chance?
```

**Expected**: GENTLE tone draft response

## Debugging

### Check CloudWatch Logs

```bash
aws logs tail /aws/lambda/MomentumStack-WebhookHandler --follow
```

### Check DynamoDB

```bash
aws dynamodb query \
  --table-name momentum-main \
  --key-condition-expression "PK = :pk" \
  --expression-attribute-values '{":pk":{"S":"USER#demo-user"}}'
```

### Check EventBridge Events

```bash
aws logs tail /aws/lambda/MomentumStack-AgentOrchestrator --follow
```

## Bot Message Prevention

The webhook handler ignores any message with a `bot_id` field to prevent infinite loops:

```python
if "bot_id" in slack_event:
    print("Ignoring bot message to prevent loop")
    return {"statusCode": 200, "body": json.dumps({"status": "ignored_bot_message"})}
```

This ensures that when Momentum sends a response back to Slack, it won't trigger another webhook event.

## API Key

**IMPORTANT**: The webhook endpoint NO LONGER requires an API key. This was removed to allow Slack to verify the URL.

For direct POST requests (testing):

```bash
curl -X POST https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod/webhook \
  -H "Content-Type: application/json" \
  -d '{"text": "Test message", "user_id": "demo-user"}'
```

**Note**: The API key is still available for other endpoints if needed in the future, but the webhook endpoint is now publicly accessible (protected by Slack's signature verification in Phase 3.11).

## Next Steps

1. ✅ URL verification working
2. ✅ Message event parsing
3. ✅ Bot message filtering
4. ⏸️ HMAC signature verification (Phase 3.11)
5. ⏸️ Send responses back to Slack (Phase 4.2)

## Troubleshooting

### "Your URL didn't respond with the challenge"

- Check CloudWatch logs for the webhook_handler
- Ensure the Lambda has proper permissions
- Verify the API Gateway endpoint is correct

### "Messages not appearing in dashboard"

- Check if the message has a `bot_id` (will be ignored)
- Verify EventBridge rule is triggering the orchestrator
- Check orchestrator CloudWatch logs
- Verify DynamoDB items are being created

### "Infinite loop of messages"

- Ensure bot messages are being filtered (check for `bot_id`)
- Verify the bot is not responding to its own messages
