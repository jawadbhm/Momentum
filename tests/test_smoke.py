"""Offline checks with real ADK scheduling and a fake Gemini transport."""

import json
from collections.abc import AsyncGenerator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types
from momentum_agent.agent import build_workflow
from momentum_agent.api import create_app
from momentum_agent.runtime import WorkflowRuntime, spec_preview
from momentum_agent.schemas import ActionableSpec, AmbiguityAnalysis
from pydantic import PrivateAttr, ValidationError

CLEAR = AmbiguityAnalysis(is_ambiguous=False, ambiguity_score=0.20, detected_gaps=[], clarifying_questions=[])
VAGUE = AmbiguityAnalysis(
    is_ambiguous=True,
    ambiguity_score=0.88,
    detected_gaps=["Deadline", "Audience"],
    clarifying_questions=["When is it due?", "Who is the audience?"],
)
SPEC = ActionableSpec(
    objective="Send a reconciled staffing forecast.",
    confirmed_constraints=["Deadline: Friday at 2 pm", "Audience: Finance"],
    execution_steps=["Reconcile the forecast against the current roster."],
    open_risks=[],
    stakeholder_message="I’ll send Finance the staffing forecast by Friday at 2 pm.",
)


class FakeGemini(BaseLlm):
    _analysis: AmbiguityAnalysis = PrivateAttr(default=VAGUE)
    _received: list[str] = PrivateAttr(default_factory=list)
    _invalid_spec: bool = PrivateAttr(default=False)

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse]:
        assert llm_request.config is not None
        assert llm_request.config.response_mime_type == "application/json"
        self._received.append(
            "\n".join(p.text for c in llm_request.contents for p in c.parts or [] if p.text)
        )
        if llm_request.config.response_schema is AmbiguityAnalysis:
            body = self._analysis.model_dump_json()
        else:
            assert llm_request.config.response_schema is ActionableSpec
            body = '{"objective": 4}' if self._invalid_spec else SPEC.model_dump_json()
        if stream:
            for part in (body[:31], body[31:]):
                yield LlmResponse(content=types.ModelContent(parts=[types.Part(text=part)]), partial=True)
        yield LlmResponse(
            content=types.ModelContent(parts=[types.Part(text=body)]),
            partial=False,
            usage_metadata=types.GenerateContentResponseUsageMetadata(
                prompt_token_count=15, candidates_token_count=30, thoughts_token_count=2
            ),
        )


def packets(body: str) -> list[tuple[str, dict[str, Any]]]:
    result = []
    for frame in body.strip().split("\n\n"):
        kind, data = frame.split("\n", maxsplit=1)
        result.append((kind.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return result


def app_for(fake: FakeGemini, **kwargs: int) -> TestClient:
    return TestClient(create_app(WorkflowRuntime(build_workflow(fake), fake.model, **kwargs)))


def test_contracts_reject_invalid_output() -> None:
    with pytest.raises(ValidationError):
        AmbiguityAnalysis.model_validate(CLEAR.model_dump() | {"ambiguity_score": 1.01})
    with pytest.raises(ValidationError):
        AmbiguityAnalysis.model_validate(VAGUE.model_dump() | {"clarifying_questions": []})
    with pytest.raises(ValidationError):
        AmbiguityAnalysis.model_validate(VAGUE.model_dump() | {"clarifying_questions": ["A", "B", "C", "D"]})
    with pytest.raises(ValidationError):
        ActionableSpec.model_validate(SPEC.model_dump() | {"execution_steps": []})
    with pytest.raises(ValidationError):
        ActionableSpec.model_validate(SPEC.model_dump() | {"extra": True})
    assert spec_preview('{"objective":"Send the staffing fore') == {"objective": "Send the staffing fore"}


def test_clear_request_streams_synthesis_without_interrupt() -> None:
    fake = FakeGemini(model="test-flash")
    fake._analysis = CLEAR
    with app_for(fake) as client:
        response = client.post(
            "/analyze", json={"request": "Send the staffing forecast to Finance by Friday."}
        )
    assert response.headers["content-type"].startswith("text/event-stream")
    events = packets(response.text)
    assert [kind for kind, _ in events] == ["trace", "analysis", "trace", "spec_delta", "spec_delta", "spec"]
    final = events[-1][1]
    assert final["spec"] == SPEC.model_dump()
    assert [s["state"] for s in final["trace"]["state_transitions"]] == [
        "analyzing",
        "synthesizing",
        "completed",
    ]
    assert final["trace"]["input_tokens"] == 30
    assert final["trace"]["output_tokens"] == 64
    assert final["trace"]["synthesis_ttft_ms"] is not None
    assert len(fake._received) == 2


def test_pause_and_resume_reuses_the_adk_invocation() -> None:
    fake = FakeGemini(model="test-flash")
    with app_for(fake) as client:
        original = "Can you handle the staffing forecast soon?"
        paused = packets(client.post("/analyze", json={"request": original}).text)
        assert [kind for kind, _ in paused] == ["trace", "analysis", "clarification"]
        run_id = paused[-1][1]["run_id"]
        assert paused[-1][1]["questions"] == VAGUE.clarifying_questions
        assert len(fake._received) == 1

        path = f"/runs/{run_id}/answers"
        assert client.post(path, json={"answers": ["Friday at 2 pm"]}).status_code == 422
        answers = {"answers": ["Friday at 2 pm", "Finance"]}
        result = packets(client.post(path, json=answers).text)
        assert packets(client.post(path, json=answers).text) == [result[-1]]
        assert client.post(path, json={"answers": ["Monday", "Marketing"]}).status_code == 409

    assert result[-1][0] == "spec"
    assert result[-1][1]["run_id"] == run_id
    assert [s["state"] for s in result[-1][1]["trace"]["state_transitions"]] == [
        "analyzing",
        "awaiting_answers",
        "synthesizing",
        "completed",
    ]
    assert len(fake._received) == 2
    assert original in fake._received[1] and "Friday at 2 pm" in fake._received[1]
    assert "Finance" in fake._received[1]


def test_invalid_model_result_emits_traced_terminal_error() -> None:
    fake = FakeGemini(model="test-flash")
    fake._analysis = CLEAR
    fake._invalid_spec = True
    with app_for(fake) as client:
        events = packets(client.post("/analyze", json={"request": "Reconcile the forecast."}).text)
        invalid = client.post("/analyze", json={"request": " "})
    assert events[-1][0] == "error"
    assert events[-1][1]["trace"]["state_transitions"][-1]["state"] == "failed"
    assert all(kind != "spec" for kind, _ in events)
    assert invalid.status_code == 422
    assert "trace" in invalid.json()


def test_expiration_and_rate_limit() -> None:
    fake = FakeGemini(model="test-flash")
    with app_for(fake, ttl_seconds=0, starts_per_minute=1) as client:
        run_id = packets(client.post("/analyze", json={"request": "Handle the forecast."}).text)[-1][1][
            "run_id"
        ]
        expired = client.post(f"/runs/{run_id}/answers", json={"answers": ["", ""]})
        limited = client.post("/analyze", json={"request": "Handle next week's forecast."})
    assert (expired.status_code, expired.json()["code"]) == (404, "run_expired")
    assert (limited.status_code, limited.json()["code"], limited.headers["retry-after"]) == (
        429,
        "demo_busy",
        "60",
    )
