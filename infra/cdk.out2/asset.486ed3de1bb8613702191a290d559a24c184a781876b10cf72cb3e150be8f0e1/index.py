import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def handler(event, context):
    """
    GET /tasks - List active tasks for a user.
    """
    try:
        # Get user_id from query parameters
        user_id = event.get("queryStringParameters", {}).get("user_id", "demo-user")
        
        # Query DynamoDB for tasks
        response = table.query(
            KeyConditionExpression="PK = :pk AND begins_with(SK, :sk)",
            ExpressionAttributeValues={
                ":pk": f"USER#{user_id}",
                ":sk": "TASK#",
            },
        )
        
        tasks = [
            {
                "task_id": item["SK"].replace("TASK#", ""),
                "action": item.get("action", ""),
                "context": item.get("context", ""),
                "hard_deadline": item.get("hard_deadline"),
                "status": item.get("status", "active"),
                "ambiguity_flag": item.get("ambiguity_flag", False),
                "created_at": item.get("created_at", ""),
            }
            for item in response.get("Items", [])
        ]
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"tasks": tasks}),
        }
        
    except Exception as e:
        print(f"Error fetching tasks: {str(e)}")
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"error": str(e)}),
        }
