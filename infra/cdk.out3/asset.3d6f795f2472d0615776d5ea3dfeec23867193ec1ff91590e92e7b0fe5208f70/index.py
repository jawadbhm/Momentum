import json
import os

from agents.orchestrator import handle_message


def handler(event, context):
    """
    Agent orchestrator Lambda.
    Integrates Decoder, Diplomat, and Architect agents.
    """
    try:
        print(f"Received event: {json.dumps(event)}")
        
        # Extract message details from EventBridge event
        detail = event.get("detail", {})
        
        # Call the orchestrator
        result = handle_message(detail)
        
        print(f"Orchestration complete: {json.dumps(result, indent=2)}")
        
        return {
            "statusCode": 200,
            "body": json.dumps({
                "status": "success",
                "path": result.get("path"),
                "result": result
            }),
        }
        
    except Exception as e:
        print(f"Error in orchestrator: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
