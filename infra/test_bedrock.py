import boto3, json

client = boto3.client("bedrock-runtime", region_name="us-east-1")

# Test Mistral 7B (free tier)
try:
    response = client.converse(
        modelId="mistral.mistral-7b-instruct-v0:2",
        messages=[{"role": "user", "content": [{"text": "Say hello in one word"}]}],
        inferenceConfig={"maxTokens": 50}
    )
    print("Mistral 7B SUCCESS:", response["output"]["message"]["content"][0]["text"])
except Exception as e:
    print("Mistral 7B FAILED:", str(e))

# Test AI21 Jamba 1.5 Mini
try:
    response = client.converse(
        modelId="ai21.jamba-1-5-mini-v1:0",
        messages=[{"role": "user", "content": [{"text": "Say hello in one word"}]}],
        inferenceConfig={"maxTokens": 50}
    )
    print("Jamba 1.5 Mini SUCCESS:", response["output"]["message"]["content"][0]["text"])
except Exception as e:
    print("Jamba 1.5 Mini FAILED:", str(e))

# Test Cohere Command R
try:
    response = client.converse(
        modelId="cohere.command-r-v1:0",
        messages=[{"role": "user", "content": [{"text": "Say hello in one word"}]}],
        inferenceConfig={"maxTokens": 50}
    )
    print("Cohere Command R SUCCESS:", response["output"]["message"]["content"][0]["text"])
except Exception as e:
    print("Cohere Command R FAILED:", str(e))


