import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def handler(event, context):
    """
    GET /drafts - List pending draft responses for a user.
    """
    try:
        # Get user_id from query parameters
        user_id = event.get("queryStringParameters", {}).get("user_id", "demo-user")
        
        # Query DynamoDB for pending drafts
        response = table.query(
            KeyConditionExpression="PK = :pk AND begins_with(SK, :sk)",
            ExpressionAttributeValues={
                ":pk": f"USER#{user_id}",
                ":sk": "DRAFT#",
            },
        )
        
        # Filter for pending status
        drafts = [
            {
                "draft_id": item["SK"].replace("DRAFT#", ""),
                "target_sender": item.get("target_sender", "unknown"),
                "body": item.get("body", ""),
                "tone_mode": item.get("tone_mode", "BALANCED"),
                "status": item.get("status", "pending"),
                "created_at": item.get("created_at", ""),
            }
            for item in response.get("Items", [])
            if item.get("status") == "pending"
        ]
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"drafts": drafts}),
        }
        
    except Exception as e:
        print(f"Error fetching drafts: {str(e)}")
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"error": str(e)}),
        }
