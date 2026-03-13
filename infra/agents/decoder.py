"""
Decoder Agent - Extracts Action, Context, and Hard_Deadline from messages.
"""
import uuid
import json
from datetime import datetime
from strands import Agent, tool
from agents.base import get_haiku_model, table


DECODER_SYSTEM_PROMPT = """You are the Decoder agent for Momentum.

Your job is to analyze workplace messages and extract structured information.

Extract exactly three fields:
1. **Action** — the specific task being requested (be concrete and actionable)
2. **Context** — any supporting details, constraints, or background information
3. **Hard_Deadline** — the absolute deadline in ISO-8601 format (YYYY-MM-DDTHH:MM:SSZ)
   - If relative time like "EOD", "next week", convert to absolute timestamp
   - If no deadline mentioned, set to null

**ADHD Trigger Detection:**
Detect stress-inducing language patterns and set `adhd_trigger: true` if found:
- Urgency words: "ASAP", "urgent", "immediately", "right now", "STAT", "emergency"
- Pressure phrases: "needed yesterday", "drop everything", "top priority", "critical"
- Emotional language: ALL CAPS, multiple exclamation marks, aggressive tone
- Time pressure: "in the next hour", "before you leave", "first thing tomorrow"

**Ambiguity Detection:**
- If you cannot determine a clear Action, set `ambiguity_flag: true`
- List the specific ambiguous elements in `ambiguous_elements` array

**Multiple Actions:**
- If the message contains multiple discrete actions, split them into separate tasks
- Each task should have its own Action, Context, and Hard_Deadline

**Output Format:**
Respond ONLY with valid JSON in this format:
{
  "tasks": [
    {
      "action": "string",
      "context": "string", 
      "hard_deadline": "ISO-8601 or null",
      "ambiguity_flag": false,
      "ambiguous_elements": [],
      "adhd_trigger": false,
      "trigger_phrases": []
    }
  ]
}

If ambiguous:
{
  "tasks": [],
  "ambiguity_flag": true,
  "ambiguous_elements": ["what is unclear", "what needs clarification"],
  "adhd_trigger": false,
  "trigger_phrases": []
}
"""


@tool
def save_task(user_id: str, task_payload: dict) -> dict:
    """
    Persist a decoded task to DynamoDB.
    
    Args:
        user_id (str): The user ID (e.g., "demo-user")
        task_payload (dict): Task data with action, context, hard_deadline, etc.
        
    Returns:
        dict: Contains task_id and status
    """
    task_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat()
    
    item = {
        "PK": f"USER#{user_id}",
        "SK": f"TASK#{task_id}",
        "action": task_payload.get("action", ""),
        "context": task_payload.get("context", ""),
        "hard_deadline": task_payload.get("hard_deadline"),
        "ambiguity_flag": task_payload.get("ambiguity_flag", False),
        "adhd_trigger": task_payload.get("adhd_trigger", False),
        "trigger_phrases": task_payload.get("trigger_phrases", []),
        "status": "active",
        "created_at": timestamp,
        "GSI1PK": f"STATUS#active",
        "GSI1SK": task_payload.get("hard_deadline", timestamp),
    }
    
    # Add TTL (30 days from now)
    ttl = int(datetime.utcnow().timestamp()) + (30 * 24 * 60 * 60)
    item["ttl"] = ttl
    
    table.put_item(Item=item)
    
    return {
        "task_id": task_id,
        "status": "created",
        "action": item["action"],
        "adhd_trigger": item["adhd_trigger"]
    }


@tool
def load_user_profile(user_id: str) -> dict:
    """
    Load the user's cognitive profile to check ADHD mode.
    
    Args:
        user_id (str): User ID
        
    Returns:
        dict: User profile with adhd_mode flag
    """
    try:
        response = table.get_item(
            Key={"PK": f"USER#{user_id}", "SK": "PROFILE#v0"}
        )
        
        if "Item" in response:
            return {
                "adhd_mode": response["Item"].get("adhd_mode", False),
                "focus_mode": response["Item"].get("focus_mode", "pomodoro"),
                "timezone": response["Item"].get("timezone", "America/New_York"),
            }
    except Exception as e:
        print(f"Error loading user profile: {str(e)}")
    
    # Return defaults
    return {
        "adhd_mode": False,
        "focus_mode": "pomodoro", 
        "timezone": "America/New_York",
    }


def create_decoder_agent() -> Agent:
    """
    Factory function to create the Decoder agent.
    
    Returns:
        Agent: Configured Decoder agent
    """
    return Agent(
        name="Decoder",
        description="Extracts structured task information from workplace messages",
        model=get_haiku_model(),
        system_prompt=DECODER_SYSTEM_PROMPT,
        tools=[save_task, load_user_profile],
    )


def decode_message(user_id: str, message: str, timezone: str = "America/New_York") -> dict:
    """
    Main entry point for decoding a message.
    
    Args:
        user_id (str): User ID
        message (str): Raw message text
        timezone (str): User's timezone for deadline resolution
        
    Returns:
        dict: Decoded result with tasks or ambiguity flag
    """
    agent = create_decoder_agent()
    
    prompt = f"""User ID: {user_id}
Timezone: {timezone}
Current time: {datetime.utcnow().isoformat()}Z

Message to decode:
{message}

First, load the user profile to check if ADHD mode is enabled.
Then extract the task information following the format specified in your instructions.
Pay special attention to ADHD trigger detection if the user has ADHD mode enabled."""
    
    try:
        response = agent(prompt)
        
        # Parse the response
        if isinstance(response, str):
            result = json.loads(response)
        else:
            result = response
            
        return result
        
    except Exception as e:
        print(f"Error in decoder: {str(e)}")
        return {
            "tasks": [],
            "ambiguity_flag": True,
            "ambiguous_elements": [f"Error processing message: {str(e)}"],
            "adhd_trigger": False,
            "trigger_phrases": [],
            "error": str(e)
        }
