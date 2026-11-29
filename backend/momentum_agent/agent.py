"""The ADK entry point used by the public API, local ADK Web and evaluations."""

import json
import os
from collections.abc import AsyncGenerator
from typing import Any

from google.adk import Context, Workflow
from google.adk.agents import LlmAgent
from google.adk.events import RequestInput
from google.adk.models.base_llm import BaseLlm
from google.adk.workflow import START, node
from google.genai import types

from .prompts import ANALYZE, SYNTHESIZE
from .schemas import ActionableSpec, AmbiguityAnalysis, AnalyzeRequest, ClarificationAnswers

APP_NAME = "momentum_agent"
ANALYZER = "AmbiguityAnalyzer"
SYNTHESIZER = "SpecSynthesizer"
DEFAULT_MODEL = "gemini-3.1-flash-lite"
MODEL_ID = os.getenv("MOMENTUM_MODEL", DEFAULT_MODEL)
SYNTHESIS_MAX_TOKENS = 2_048


def generation_config(model_id: str, max_tokens: int) -> types.GenerateContentConfig:
    thinking = None
    if model_id.startswith("gemini-3.1-flash-lite"):
        thinking = types.ThinkingConfig(thinking_level=types.ThinkingLevel.MINIMAL)
    return types.GenerateContentConfig(
        candidate_count=1, max_output_tokens=max_tokens, temperature=0, thinking_config=thinking
    )


@node
async def capture_request(ctx: Context, node_input: types.Content) -> str:
    text = "\n".join(part.text for part in node_input.parts or [] if part.text)
    original = AnalyzeRequest(request=text).request
    ctx.state["original_request"] = original
    return original


@node(rerun_on_resume=True)
async def clarify(ctx: Context, node_input: dict[str, Any]) -> AsyncGenerator[RequestInput | str]:
    analysis = AmbiguityAnalysis.model_validate(node_input)
    exchange: list[dict[str, str]] = []
    if analysis.needs_answers:
        if not ctx.resume_inputs:
            yield RequestInput(
                message="Clarify the request before drafting the execution plan.",
                payload={"questions": analysis.clarifying_questions},
                response_schema=ClarificationAnswers,
            )
            return
        answer_set = ClarificationAnswers.model_validate(next(iter(ctx.resume_inputs.values())))
        exchange = [
            {"question": question, "answer": answer}
            for question, answer in zip(analysis.clarifying_questions, answer_set.answers, strict=True)
        ]
        ctx.state["clarification_exchange"] = exchange

    yield json.dumps(
        {"request": ctx.state["original_request"], "clarifications": exchange}, ensure_ascii=False
    )


def build_workflow(model: str | BaseLlm = MODEL_ID) -> Workflow:
    model_id = model if isinstance(model, str) else model.model
    analyzer = LlmAgent(
        name=ANALYZER,
        model=model,
        mode="single_turn",
        instruction=ANALYZE,
        output_schema=AmbiguityAnalysis,
        generate_content_config=generation_config(model_id, 512),
    )
    synthesizer = LlmAgent(
        name=SYNTHESIZER,
        model=model,
        mode="single_turn",
        instruction=SYNTHESIZE,
        output_schema=ActionableSpec,
        generate_content_config=generation_config(model_id, SYNTHESIS_MAX_TOKENS),
    )
    return Workflow(name="Momentum", edges=[(START, capture_request, analyzer, clarify, synthesizer)])


root_agent = build_workflow()
