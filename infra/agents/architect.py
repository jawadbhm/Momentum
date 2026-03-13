"""
Architect Agent - Decomposes tasks into 15-minute work blocks.
"""
import json
from datetime import datetime, timedelta
from strands import Agent, tool
from agents.base import get_nova_model, table


ARCHITECT_SYSTEM_PROMPT = """You are the Architect agent for Momentum.

Your job is to decompose tasks into granular work blocks of at most 15 minutes each.

**Rules:**
1. Each work block must be ≤ 15 minutes
2. Respect the user's Cognitive Profile:
   - **deep_work**: Cluster all blocks into one contiguous time slot, no breaks
   - **pomodoro**: Insert 5-minute breaks after every 2 work blocks
3. Check if total estimated time exceeds time until hard_deadline:
   - If yes, set `at_risk: true` and flag for user notification

**ADHD Mode Enhancements:**
When `adhd_mode: true` in user profile:
- Add 25% buffer time to total estimate (round up to nearest 15-min block)
- If task has `adhd_trigger: true`, add extra 15-minute "prep block" at start
- Schedule completion 2 hours BEFORE actual deadline (buffer zone)
- Add "transition blocks" (5-min) between different types of work
- Flag high-stress tasks with `stress_mitigation: true`

**Output Format:**
Respond with JSON:
{
  "blocks": [
    {
      "title": "descriptive block title",
      "duration_min": 15,
      "start_time": "ISO-8601 or null",
      "end_time": "ISO-8601 or null",
      "block_type": "work|break|prep|transition|buffer"
    }
  ],
  "at_risk": false,
  "total_minutes": 60,
  "focus_mode": "pomodoro",
  "adhd_adjustments": {
    "buffer_added": 15,
    "deadline_buffer_hours": 2,
    "stress_mitigation": false
  }
}
"""


@tool
def load_cognitive_profile(user_id: str) -> dict:
    """
    Load the user's cognitive profile from DynamoDB.
    
    Args:
        user_id (str): User ID
        
    Returns:
        dict: Cognitive profile with focus_mode, tone_preference, auto_send, timezone
    """
    try:
        response = table.get_item(
            Key={"PK": f"USER#{user_id}", "SK": "PROFILE#v0"}
        )
        
        if "Item" in response:
            return {
                "focus_mode": response["Item"].get("focus_mode", "pomodoro"),
                "adhd_mode": response["Item"].get("adhd_mode", False),
                "tone_preference": response["Item"].get("tone_preference", "neutral"),
                "auto_send": response["Item"].get("auto_send", False),
                "timezone": response["Item"].get("timezone", "America/New_York"),
                "calendar_provider": response["Item"].get("calendar_provider", "google"),
            }
    except Exception as e:
        print(f"Error loading cognitive profile: {str(e)}")
    
    # Return defaults
    return {
        "focus_mode": "pomodoro",
        "adhd_mode": False,
        "tone_preference": "neutral",
        "auto_send": False,
        "timezone": "America/New_York",
        "calendar_provider": "google",
    }


@tool
def save_work_blocks(task_id: str, blocks: list) -> dict:
    """
    Persist generated work blocks to DynamoDB.
    
    Args:
        task_id (str): Task ID
        blocks (list): List of work block dicts
        
    Returns:
        dict: Contains blocks_created count
    """
    timestamp = datetime.utcnow().isoformat()
    ttl = int(datetime.utcnow().timestamp()) + (30 * 24 * 60 * 60)  # 30 days
    
    created_count = 0
    
    with table.batch_writer() as batch:
        for i, block in enumerate(blocks):
            item = {
                "PK": f"TASK#{task_id}",
                "SK": f"BLOCK#{i:04d}",
                "title": block.get("title", f"Work block {i+1}"),
                "duration_min": block.get("duration_min", 15),
                "start_time": block.get("start_time"),
                "end_time": block.get("end_time"),
                "block_type": block.get("block_type", "work"),
                "status": "scheduled",
                "created_at": timestamp,
                "ttl": ttl,
            }
            batch.put_item(Item=item)
            created_count += 1
    
    return {"blocks_created": created_count}


@tool
def load_task_details(task_id: str) -> dict:
    """
    Load task details including ADHD trigger information.
    
    Args:
        task_id (str): Task ID
        
    Returns:
        dict: Task details with adhd_trigger flag
    """
    try:
        # Query for the task across all users (since we have the task_id)
        response = table.scan(
            FilterExpression="SK = :sk",
            ExpressionAttributeValues={":sk": f"TASK#{task_id}"}
        )
        
        if response["Items"]:
            item = response["Items"][0]
            return {
                "action": item.get("action", ""),
                "context": item.get("context", ""),
                "hard_deadline": item.get("hard_deadline"),
                "adhd_trigger": item.get("adhd_trigger", False),
                "trigger_phrases": item.get("trigger_phrases", []),
                "ambiguity_flag": item.get("ambiguity_flag", False),
            }
    except Exception as e:
        print(f"Error loading task details: {str(e)}")
    
    return {
        "action": "Unknown task",
        "context": "",
        "hard_deadline": None,
        "adhd_trigger": False,
        "trigger_phrases": [],
        "ambiguity_flag": False,
    }


def create_architect_agent() -> Agent:
    """
    Factory function to create the Architect agent.
    
    Returns:
        Agent: Configured Architect agent
    """
    return Agent(
        name="Architect",
        description="Decomposes tasks into 15-minute work blocks based on cognitive profile",
        model=get_nova_model(),
        system_prompt=ARCHITECT_SYSTEM_PROMPT,
        tools=[load_cognitive_profile, save_work_blocks, load_task_details],
    )


def decompose_task(user_id: str, task: dict) -> dict:
    """
    Main entry point for decomposing a task into work blocks.
    
    Args:
        user_id (str): User ID
        task (dict): Task data with action, context, hard_deadline, task_id
        
    Returns:
        dict: Decomposition result with blocks and at_risk flag
    """
    agent = create_architect_agent()
    
    current_time = datetime.utcnow()
    deadline = task.get("hard_deadline")
    
    # Calculate time until deadline
    time_until_deadline = None
    if deadline:
        try:
            deadline_dt = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
            time_until_deadline = (deadline_dt - current_time).total_seconds() / 60  # minutes
        except:
            pass
    
    time_until_str = f"{time_until_deadline:.0f} minutes" if time_until_deadline else "No deadline set"
    
    prompt = f"""User ID: {user_id}
Task ID: {task.get('task_id', 'unknown')}
Current time: {current_time.isoformat()}Z

Task details:
- Action: {task.get('action', 'No action specified')}
- Context: {task.get('context', 'No context provided')}
- Hard deadline: {deadline or 'No deadline'}
- Time until deadline: {time_until_str}

Please:
1. Load the user's cognitive profile (including ADHD mode)
2. Load the task details to check for ADHD triggers
3. Decompose this task into work blocks (≤15 min each)
4. Apply the appropriate focus mode (deep_work or pomodoro)
5. If ADHD mode is enabled, apply ADHD-specific adjustments
6. Check if at_risk (total time > time until deadline)
7. Save the work blocks

Follow the rules in your instructions, paying special attention to ADHD mode enhancements."""
    
    try:
        response = agent(prompt)
        
        # Parse the response
        if isinstance(response, str):
            result = json.loads(response)
        else:
            result = response
            
        return result
        
    except Exception as e:
        print(f"Error in architect: {str(e)}")
        return {
            "error": str(e),
            "blocks": [],
            "at_risk": False,
            "total_minutes": 0
        }
