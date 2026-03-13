"""
Base module for Momentum agents.
Provides shared utilities, model factories, and DynamoDB access.
"""
import os
import boto3
from strands.models.bedrock import BedrockModel

# DynamoDB setup
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ.get("TABLE_NAME", "momentum-main"))


def get_haiku_model() -> BedrockModel:
    """
    Claude 3 Haiku — used for reasoning-heavy tasks (Decoder, Diplomat).
    
    Returns:
        BedrockModel: Configured Bedrock model for Claude 3 Haiku
    """
    return BedrockModel(
        model_id="anthropic.claude-3-haiku-20240307-v1:0",
        max_tokens=1024,
        temperature=0.2,
    )


def get_nova_model() -> BedrockModel:
    """
    Amazon Nova Micro — used for speed-critical tasks (Architect).
    
    Returns:
        BedrockModel: Configured Bedrock model for Nova Micro
    """
    return BedrockModel(
        model_id="us.amazon.nova-micro-v1:0",
        max_tokens=512,
        temperature=0.1,
    )
