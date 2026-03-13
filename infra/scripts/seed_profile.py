"""
Seed default Cognitive Profile for demo user.
"""
import boto3
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("momentum-main")


def seed_default_profile():
    """
    Create a default cognitive profile for the demo user.
    """
    user_id = "demo-user"
    timestamp = datetime.utcnow().isoformat()
    
    item = {
        "PK": f"USER#{user_id}",
        "SK": "PROFILE#v0",
        "focus_mode": "pomodoro",
        "tone_preference": "neutral",
        "auto_send": False,
        "timezone": "America/New_York",
        "calendar_provider": "google",
        "updated_at": timestamp,
        "created_at": timestamp,
    }
    
    table.put_item(Item=item)
    
    print(f"✅ Seeded cognitive profile for {user_id}")
    print(f"   Focus mode: {item['focus_mode']}")
    print(f"   Timezone: {item['timezone']}")
    print(f"   Auto-send: {item['auto_send']}")


if __name__ == "__main__":
    seed_default_profile()
