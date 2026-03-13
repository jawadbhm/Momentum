"""
Agent Orchestrator - Routes messages to appropriate agents.
"""
import json
import boto3
from agents.decoder import decode_message, save_task
from agents.diplomat import draft_clarification
from agents.architect import decompose_task

lambda_client = boto3.client("lambda")


def handle_message(event: dict) -> dict:
    """
    Main orchestration entry point, invoked by the agent_orchestrator Lambda.
    
    Args:
        event (dict): EventBridge event with user_id, message, thread_id, etc.
        
    Returns:
        dict: Orchestration result with path taken and results
    """
    user_id = event.get("user_id", "demo-user")
    message = event.get("message", "")
    thread_id = event.get("thread_id", "default")
    sender_id = event.get("sender_id", "unknown")
    
    print(f"Orchestrating message for user {user_id}: {message[:50]}...")
    
    # Step 1: Decode the message
    print("Step 1: Decoding message...")
    decode_result = decode_message(user_id, message)
    
    print(f"Decode result: {json.dumps(decode_result, indent=2)}")
    
    # Step 2: Route based on ambiguity
    if decode_result.get("ambiguity_flag"):
        print("Step 2: Message is ambiguous, routing to Diplomat...")
        
        # Diplomat path (MVP)
        ambiguous_elements = decode_result.get("ambiguous_elements", [])
        diplomat_result = draft_clarification(
            user_id=user_id,
            message=message,
            thread_id=thread_id,
            ambiguous_elements=ambiguous_elements,
            sender_id=sender_id
        )
        
        print(f"Diplomat result: {json.dumps(diplomat_result, indent=2)}")
        
        return {
            "path": "diplomat",
            "result": diplomat_result,
            "ambiguous_elements": ambiguous_elements
        }
    
    else:
        print("Step 2: Message is clear, routing to Architect...")
        
        # Architect path - process each task
        tasks = decode_result.get("tasks", [])
        architect_results = []
        
        for task_data in tasks:
            # Save the task first
            print(f"Saving task: {task_data.get('action', 'unknown')}")
            save_result = save_task(user_id, task_data)
            task_id = save_result.get("task_id")
            
            # Add task_id to task_data for architect
            task_data["task_id"] = task_id
            
            # Decompose into work blocks
            print(f"Decomposing task {task_id} into work blocks...")
            architect_result = decompose_task(user_id, task_data)
            
            architect_results.append({
                "task_id": task_id,
                "action": task_data.get("action"),
                "architect_result": architect_result
            })
            
            # If work blocks were created, trigger calendar sync
            if architect_result.get("blocks"):
                print(f"Triggering calendar sync for {len(architect_result['blocks'])} blocks...")
                try:
                    lambda_client.invoke(
                        FunctionName="momentum-calendar-sync",
                        InvocationType="Event",  # Async
                        Payload=json.dumps({
                            "task_id": task_id,
                            "blocks": architect_result["blocks"]
                        })
                    )
                except Exception as e:
                    print(f"Error invoking calendar sync: {str(e)}")
        
        return {
            "path": "architect",
            "tasks_processed": len(tasks),
            "results": architect_results
        }
