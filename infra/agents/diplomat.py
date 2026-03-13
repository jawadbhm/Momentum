"""
Diplomat Agent - Drafts polite clarification requests for ambiguous messages.
"""
import uuid
import json
from datetime import datetime
from strands import Agent, tool
from agents.base import get_haiku_model, table


DIPLOMAT_SYSTEM_PROMPT = """You are the Diplomat agent for Momentum.

Your job is to draft polite, professional clarification requests when messages are ambiguous.

**Tone Analysis Rules:**
- AGGRESSIVE (score >= 0.7): Draft a FIRM response
  - Acknowledge urgency
  - Request specific deliverable details
  - Maintain professionalism while being direct
  
- PASSIVE (score <= 0.3): Draft a GENTLE response
  - Proactively propose a timeline
  - Ask for confirmation
  - Be supportive and helpful
  
- NEUTRAL (0.3 < score < 0.7): Draft a BALANCED clarification
  - Include the specific ambiguous elements
  - Suggest 2 concrete interpretations for the sender to choose from
  - Be clear and professional

**ADHD Mode Enhancements:**
When user has `adhd_mode: true`:
- Use calming, reassuring language
- Break down complex requests into numbered steps
- Acknowledge stress/urgency without amplifying it
- Offer specific timelines and check-in points
- Include phrases like "I want to make sure I deliver exactly what you need"
- For ADHD triggers, add buffer time suggestions: "I can have this ready by [deadline - 2 hours] to ensure quality"

**Memory Check:**
- ALWAYS check conversation memory before drafting
- DO NOT re-ask questions that have been resolved in the current thread
- Reference prior context when available

**Output Format:**
Respond with JSON:
{
  "tone_mode": "FIRM|GENTLE|BALANCED",
  "draft_body": "the clarification message text",
  "interpretations": ["interpretation 1", "interpretation 2"],
  "target_sender": "sender_id",
  "adhd_adjustments": {
    "calming_language": true,
    "buffer_time_suggested": false,
    "stress_acknowledgment": false
  }
}
"""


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
                "tone_preference": response["Item"].get("tone_preference", "neutral"),
                "auto_send": response["Item"].get("auto_send", False),
            }
    except Exception as e:
        print(f"Error loading user profile: {str(e)}")
    
    # Return defaults
    return {
        "adhd_mode": False,
        "focus_mode": "pomodoro",
        "tone_preference": "neutral", 
        "auto_send": False,
    }


@tool
def check_adhd_triggers(message: str, trigger_phrases: list) -> dict:
    """
    Check if the message contains ADHD triggers and assess stress level.
    
    Args:
        message (str): The original message
        trigger_phrases (list): List of trigger phrases detected by Decoder
        
    Returns:
        dict: Contains has_triggers, stress_level, and trigger_analysis
    """
    stress_indicators = {
        "high": ["ASAP", "URGENT", "IMMEDIATELY", "CRITICAL", "EMERGENCY", "STAT"],
        "medium": ["soon", "quickly", "priority", "important", "needed"],
        "low": ["when possible", "at your convenience", "no rush"]
    }
    
    message_upper = message.upper()
    high_stress = sum(1 for phrase in stress_indicators["high"] if phrase in message_upper)
    medium_stress = sum(1 for phrase in stress_indicators["medium"] if phrase in message_upper)
    
    if high_stress > 0:
        stress_level = "high"
    elif medium_stress > 0:
        stress_level = "medium"
    else:
        stress_level = "low"
    
    return {
        "has_triggers": len(trigger_phrases) > 0,
        "stress_level": stress_level,
        "trigger_count": len(trigger_phrases),
        "trigger_analysis": {
            "high_stress_words": high_stress,
            "medium_stress_words": medium_stress,
            "detected_phrases": trigger_phrases
        }
    }


@tool
def analyze_tone(message: str) -> dict:
    """
    Compute a tone score for the inbound message.
    
    Args:
        message (str): The raw message text
        
    Returns:
        dict: Contains 'label' (Aggressive/Passive/Neutral) and 'score' (0.0-1.0)
    """
    aggressive_signals = ["!!!", "ASAP", "NOW", "URGENT", "IMMEDIATELY", "CRITICAL"]
    passive_signals = ["maybe", "could you", "when you get a chance", "probably", "if possible"]
    
    upper = message.upper()
    agg_hits = sum(1 for s in aggressive_signals if s in upper)
    pas_hits = sum(1 for s in passive_signals if s.upper() in upper)
    
    if agg_hits > pas_hits:
        score = min(1.0, 0.5 + agg_hits * 0.15)
        return {"label": "Aggressive", "score": score}
    elif pas_hits > agg_hits:
        score = max(0.0, 0.5 - pas_hits * 0.15)
        return {"label": "Passive", "score": score}
    
    return {"label": "Neutral", "score": 0.5}


@tool
def load_conversation_memory(user_id: str, thread_id: str) -> dict:
    """
    Load prior conversation context to avoid re-asking resolved questions.
    
    Args:
        user_id (str): User ID
        thread_id (str): Conversation thread ID
        
    Returns:
        dict: Contains resolved_questions list and sender_context dict
    """
    try:
        response = table.get_item(
            Key={"PK": f"USER#{user_id}", "SK": f"CONVO#{thread_id}"}
        )
        
        if "Item" in response:
            return {
                "resolved_questions": response["Item"].get("resolved_questions", []),
                "sender_context": response["Item"].get("sender_context", {})
            }
    except Exception as e:
        print(f"Error loading conversation memory: {str(e)}")
    
    return {"resolved_questions": [], "sender_context": {}}


@tool
def save_draft_response(user_id: str, draft: dict) -> dict:
    """
    Persist a draft clarification response for user review.
    
    Args:
        user_id (str): User ID
        draft (dict): Draft data with target_sender, draft_body, tone_mode
        
    Returns:
        dict: Contains draft_id and status
    """
    draft_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat()
    
    item = {
        "PK": f"USER#{user_id}",
        "SK": f"DRAFT#{draft_id}",
        "target_sender": draft.get("target_sender", "unknown"),
        "body": draft.get("draft_body", ""),
        "tone_mode": draft.get("tone_mode", "BALANCED"),
        "status": "pending",
        "created_at": timestamp,
        "GSI1PK": "STATUS#pending",
        "GSI1SK": timestamp,
    }
    
    # Add TTL (7 days from now)
    ttl = int(datetime.utcnow().timestamp()) + (7 * 24 * 60 * 60)
    item["ttl"] = ttl
    
    table.put_item(Item=item)
    
    return {
        "draft_id": draft_id,
        "status": "pending_review",
        "tone_mode": item["tone_mode"]
    }


@tool
def save_conversation_memory(user_id: str, thread_id: str, memory: dict) -> dict:
    """
    Update conversation memory with newly resolved questions.
    
    Args:
        user_id (str): User ID
        thread_id (str): Conversation thread ID
        memory (dict): Memory data with resolved_questions and sender_context
        
    Returns:
        dict: Status confirmation
    """
    timestamp = datetime.utcnow().isoformat()
    
    item = {
        "PK": f"USER#{user_id}",
        "SK": f"CONVO#{thread_id}",
        "resolved_questions": memory.get("resolved_questions", []),
        "sender_context": memory.get("sender_context", {}),
        "last_updated": timestamp,
    }
    
    # Add TTL (7 days from now)
    ttl = int(datetime.utcnow().timestamp()) + (7 * 24 * 60 * 60)
    item["ttl"] = ttl
    
    table.put_item(Item=item)
    
    return {"status": "memory_updated"}


def create_diplomat_agent() -> Agent:
    """
    Factory function to create the Diplomat agent.
    
    Returns:
        Agent: Configured Diplomat agent
    """
    return Agent(
        name="Diplomat",
        description="Drafts polite clarification requests for ambiguous messages",
        model=get_haiku_model(),
        system_prompt=DIPLOMAT_SYSTEM_PROMPT,
        tools=[load_user_profile, check_adhd_triggers, analyze_tone, load_conversation_memory, save_draft_response, save_conversation_memory],
    )


def draft_clarification(user_id: str, message: str, thread_id: str, ambiguous_elements: list, sender_id: str = "unknown", trigger_phrases: list = None) -> dict:
    """
    Main entry point for drafting a clarification.
    
    Args:
        user_id (str): User ID
        message (str): Original ambiguous message
        thread_id (str): Conversation thread ID
        ambiguous_elements (list): List of ambiguous elements from Decoder
        sender_id (str): ID of the message sender
        trigger_phrases (list): ADHD trigger phrases detected by Decoder
        
    Returns:
        dict: Draft result with draft_id and status
    """
    agent = create_diplomat_agent()
    
    trigger_phrases = trigger_phrases or []
    
    prompt = f"""User ID: {user_id}
Thread ID: {thread_id}
Sender ID: {sender_id}

Original message:
{message}

Ambiguous elements identified:
{json.dumps(ambiguous_elements, indent=2)}

ADHD trigger phrases detected:
{json.dumps(trigger_phrases, indent=2)}

Please:
1. Load the user's cognitive profile (including ADHD mode)
2. Check for ADHD triggers in the message
3. Analyze the tone of the message
4. Check conversation memory for this thread
5. Draft an appropriate clarification request (with ADHD adjustments if needed)
6. Save the draft for user review

Follow the tone rules and ADHD enhancements in your instructions."""
    
    try:
        response = agent(prompt)
        
        # Parse the response
        if isinstance(response, str):
            result = json.loads(response)
        else:
            result = response
            
        return result
        
    except Exception as e:
        print(f"Error in diplomat: {str(e)}")
        return {
            "error": str(e),
            "status": "failed"
        }
