---
name: Strands Agent Implementation
description: Protocol for scaffolding a new Strands AI Agent connected to Amazon Bedrock and DynamoDB.
author: Momentum Team
version: 1.0.0
---

# Creating a Strands Agent for Momentum

When instructed to create or update a Strands agent, follow this exact protocol to maintain consistency with the project's serverless and single-table design requirements.

## 1. Directory & Class Structure
- All agents must be placed in the `agents/` directory at the project root.
- All agents must inherit from the `strands.Agent` or a base class provided in `agents/base.py`.
- Class names should be PascalCase (e.g., `DiplomatAgent`).
- File names should be snake_case (e.g., `diplomat.py`).

## 2. Model Selection
- For general agents (Decoder, Diplomat), use **Claude 3 Haiku** via `anthropic.claude-3-haiku-20240307-v1:0` for reasoning.
- For speed-critical agents (Architect), use **Amazon Nova Micro** via `us.amazon.nova-micro-v1:0`.
- Always configure the `BedrockModel` with `max_tokens` (typically 1024) and `temperature` (0.2 for consistency, 0.7 for creativity).

## 3. Tool Definition
- All agent capabilities must be defined as Python functions decorated with `@tool`.
- Every tool must have comprehensive docstrings explaining the parameters and return types, as Strands uses these to generate the JSON schema for Bedrock.
- Tools interacting with DynamoDB must use `boto3`.

## 4. DynamoDB Single-Table Patterns
- Always use the `momentum-main` table.
- **NEVER** perform `Scan` operations. Always use `Query` or `GetItem`.
- Adhere to the PK/SK design:
  - Users: `PK="USER#<id>"`, `SK="PROFILE"`
  - Drafts: `PK="USER#<id>"`, `SK="DRAFT#<draftId>"`
  - Memory: `PK="USER#<id>"`, `SK="CONVO#<threadId>"`

## Example Scaffold

```python
import boto3
from strands import Agent, tool
from strands.models.bedrock import BedrockModel

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('momentum-main')

class DiplomatAgent(Agent):
    def __init__(self):
        super().__init__(
            name="Diplomat",
            description="Agent responsible for clarifying ambiguous requests professionally.",
            model=BedrockModel(model_id="anthropic.claude-3-haiku-20240307-v1:0", temperature=0.2),
            instructions="You are the Diplomat. You draft clarification questions for ambiguous tasks."
        )

    @tool
    def analyze_tone(self, message: str) -> dict:
        \"\"\"
        Analyzes the tone of the inbound message.
        
        Args:
            message (str): The raw Slack/Teams message text.
            
        Returns:
            dict: Containing 'label' (AGGRESSIVE, PASSIVE, NEUTRAL) and 'score'.
        \"\"\"
        # Implementation here
        pass
```
