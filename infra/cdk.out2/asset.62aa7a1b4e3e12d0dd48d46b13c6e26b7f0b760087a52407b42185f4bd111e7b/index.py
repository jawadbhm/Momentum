import json


def handler(event, context):
    """
    Calendar sync Lambda.
    Phase 1: Stub that logs work blocks.
    Phase 3: Will integrate with Google/Outlook Calendar APIs.
    """
    try:
        print(f"Calendar sync invoked: {json.dumps(event)}")
        
        # Extract work blocks from event
        blocks = event.get("blocks", [])
        
        for block in blocks:
            print(f"Would create calendar event for block: {block.get('title')}")
            print(f"  Duration: {block.get('duration_min')} minutes")
            print(f"  Start: {block.get('start_time')}")
            print(f"  End: {block.get('end_time')}")
        
        return {
            "statusCode": 200,
            "body": json.dumps({
                "status": "logged",
                "blocks_processed": len(blocks),
            }),
        }
        
    except Exception as e:
        print(f"Error in calendar sync: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
