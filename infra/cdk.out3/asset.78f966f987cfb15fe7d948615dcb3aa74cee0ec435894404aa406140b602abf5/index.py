import json
import os
import boto3
from datetime import datetime

events_client = boto3.client("events")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def handler(event, context):
    """
    Webhook handler for Slack Events API.
    Supports URL verification and message events.
    """
    try:
        # Parse incoming webhook payload
        body = json.loads(event.get("body", "{}"))
        
        # Handle Slack URL verification challenge
        if body.get("type") == "url_verification":
            print("Handling Slack URL verification challenge")
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "text/plain"},
                "body": body.get("challenge", ""),
            }
        
        # Handle Slack event callback
        if body.get("type") == "event_callback":
            slack_event = body.get("event", {})
            
            # Ignore bot messages to prevent infinite loops
            if "bot_id" in slack_event:
                print("Ignoring bot message to prevent loop")
                return {
                    "statusCode": 200,
                    "body": json.dumps({"status": "ignored_bot_message"}),
                }
            
            # Extract message details from Slack event format
            message_text = slack_event.get("text", "")
            slack_user_id = slack_event.get("user", "unknown")
            channel_id = slack_event.get("channel", "unknown")
            thread_ts = slack_event.get("thread_ts", slack_event.get("ts", "default"))
            event_ts = slack_event.get("ts", datetime.utcnow().timestamp())
            
            # Map Slack user to our user_id (for now, use demo-user)
            user_id = "demo-user"
            message_id = f"slack-{event_ts}"
            
            # TODO Phase 3: Implement HMAC signature verification
            # For now, accept all requests
            
            # Store raw message in DynamoDB
            timestamp = datetime.utcnow().isoformat()
            table.put_item(
                Item={
                    "PK": f"USER#{user_id}",
                    "SK": f"MSG#{timestamp}#{message_id}",
                    "raw_text": message_text,
                    "source": "slack",
                    "sender_id": slack_user_id,
                    "thread_id": thread_ts,
                    "channel_id": channel_id,
                    "created_at": timestamp,
                }
            )
            
            # Emit EventBridge event for orchestrator
            events_client.put_events(
                Entries=[
                    {
                        "Source": "momentum",
                        "DetailType": "message.received",
                        "Detail": json.dumps({
                            "user_id": user_id,
                            "message": message_text,
                            "thread_id": thread_ts,
                            "message_id": message_id,
                            "slack_user_id": slack_user_id,
                            "channel_id": channel_id,
                            "timestamp": timestamp,
                        }),
                        "EventBusName": os.environ.get("EVENT_BUS_NAME", "default"),
                    }
                ]
            )
            
            return {
                "statusCode": 200,
                "body": json.dumps({"status": "received", "message_id": message_id}),
            }
        
        # Fallback for other event types or direct POST (for testing)
        message_text = body.get("text", "")
        user_id = body.get("user_id", "demo-user")
        thread_id = body.get("thread_id", "default")
        message_id = body.get("message_id", f"msg-{datetime.utcnow().timestamp()}")
        
        if not message_text:
            print("No message text found in payload")
            return {
                "statusCode": 200,
                "body": json.dumps({"status": "no_message"}),
            }
        
        # Store raw message in DynamoDB
        timestamp = datetime.utcnow().isoformat()
        table.put_item(
            Item={
                "PK": f"USER#{user_id}",
                "SK": f"MSG#{timestamp}#{message_id}",
                "raw_text": message_text,
                "source": body.get("source", "direct"),
                "sender_id": body.get("sender_id", "unknown"),
                "thread_id": thread_id,
                "created_at": timestamp,
            }
        )
        
        # Emit EventBridge event for orchestrator
        events_client.put_events(
            Entries=[
                {
                    "Source": "momentum",
                    "DetailType": "message.received",
                    "Detail": json.dumps({
                        "user_id": user_id,
                        "message": message_text,
                        "thread_id": thread_id,
                        "message_id": message_id,
                        "timestamp": timestamp,
                    }),
                    "EventBusName": os.environ.get("EVENT_BUS_NAME", "default"),
                }
            ]
        )
        
        return {
            "statusCode": 200,
            "body": json.dumps({"status": "received", "message_id": message_id}),
        }
        
    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
