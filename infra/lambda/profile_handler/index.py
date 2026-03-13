import json
import os
import boto3
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def handler(event, context):
    """
    GET /profile - Get user's cognitive profile
    PUT /profile - Update user's cognitive profile
    """
    try:
        http_method = event.get("httpMethod", "GET")
        user_id = event.get("queryStringParameters", {}).get("user_id", "demo-user") if http_method == "GET" else "demo-user"
        
        if http_method == "GET":
            # Get profile
            response = table.get_item(
                Key={"PK": f"USER#{user_id}", "SK": "PROFILE#v0"}
            )
            
            if "Item" in response:
                profile = {
                    "focus_mode": response["Item"].get("focus_mode", "pomodoro"),
                    "tone_preference": response["Item"].get("tone_preference", "neutral"),
                    "auto_send": response["Item"].get("auto_send", False),
                    "adhd_mode": response["Item"].get("adhd_mode", False),
                    "timezone": response["Item"].get("timezone", "America/New_York"),
                    "calendar_provider": response["Item"].get("calendar_provider", "google"),
                }
            else:
                # Return defaults
                profile = {
                    "focus_mode": "pomodoro",
                    "tone_preference": "neutral",
                    "auto_send": False,
                    "adhd_mode": False,
                    "timezone": "America/New_York",
                    "calendar_provider": "google",
                }
            
            return {
                "statusCode": 200,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*",
                },
                "body": json.dumps({"profile": profile}),
            }
            
        elif http_method == "PUT":
            # Update profile
            body = json.loads(event.get("body", "{}"))
            user_id = body.get("user_id", "demo-user")
            
            timestamp = datetime.utcnow().isoformat()
            
            item = {
                "PK": f"USER#{user_id}",
                "SK": "PROFILE#v0",
                "focus_mode": body.get("focus_mode", "pomodoro"),
                "tone_preference": body.get("tone_preference", "neutral"),
                "auto_send": body.get("auto_send", False),
                "adhd_mode": body.get("adhd_mode", False),
                "timezone": body.get("timezone", "America/New_York"),
                "calendar_provider": body.get("calendar_provider", "google"),
                "updated_at": timestamp,
            }
            
            table.put_item(Item=item)
            
            return {
                "statusCode": 200,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*",
                },
                "body": json.dumps({"status": "updated", "profile": item}),
            }
        
        else:
            return {
                "statusCode": 405,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*",
                },
                "body": json.dumps({"error": "Method not allowed"}),
            }
        
    except Exception as e:
        print(f"Error with profile: {str(e)}")
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"error": str(e)}),
        }
