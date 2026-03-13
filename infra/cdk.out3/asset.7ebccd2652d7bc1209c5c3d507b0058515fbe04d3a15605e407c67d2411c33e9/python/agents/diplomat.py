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
  "target_sender": "sender_id"
}
"""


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
        instructions=DIPLOMAT_SYSTEM_PROMPT,
        tools=[analyze_tone, load_conversation_memory, save_draft_response, save_conversation_memory],
    )


def draft_clarification(user_id: str, message: str, thread_id: str, ambiguous_elements: list, sender_id: str = "unknown") -> dict:
    """
    Main entry point for drafting a clarification.
    
    Args:
        user_id (str): User ID
        message (str): Original ambiguous message
        thread_id (str): Conversation thread ID
        ambiguous_elements (list): List of ambiguous elements from Decoder
        sender_id (str): ID of the message sender
        
    Returns:
        dict: Draft result with draft_id and status
    """
    agent = create_diplomat_agent()
    
    prompt = f"""User ID: {user_id}
Thread ID: {thread_id}
Sender ID: {sender_id}

Original message:
{message}

Ambiguous elements identified:
{json.dumps(ambiguous_elements, indent=2)}

Please:
1. Analyze the tone of the message
2. Check conversation memory for this thread
3. Draft an appropriate clarification request
4. Save the draft for user review

Follow the tone rules in your instructions."""
    
    try:
        response = agent.run(prompt)
        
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
