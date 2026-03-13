# Momentum — Product Context

## Vision
Momentum is a neuro-adaptive cognitive middleware that intercepts Slack and Microsoft Teams messages and reformats them to match each user's cognitive profile. It acts as an "invisible layer" between noisy workplace communication and the human brain.

## MVP Feature (Priority 1): The Diplomat Agent
When a message is ambiguous or mathematically unclear, the Diplomat agent autonomously drafts a polite clarification request to the sender. It detects tone (AGGRESSIVE → FIRM response, PASSIVE → GENTLE response) and respects conversation memory to avoid re-asking resolved questions.

## Other Core Agents
- **The Decoder** — Parses corporate speak into structured {Action, Context, Hard_Deadline}
- **The Architect** — Decomposes tasks into ≤15-min blocks based on the user's Cognitive Manual, syncs to calendar

## Users
Knowledge workers with ADHD, high task volume, or ambiguity-heavy managers. The dashboard must surface only what matters.

## Development Approach
This project follows Spec-Driven Development. Implementation is guided by the specifications in `.kiro/specs/momentum/`. All feature work should trace back to a requirement in `requirements.md`.
