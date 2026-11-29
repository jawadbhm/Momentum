"""Translate ADK Workflow events into the public app's stable run protocol."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from collections import deque
from collections.abc import AsyncGenerator
from contextlib import aclosing
from dataclasses import dataclass, field
from time import monotonic
from typing import Any, Literal
from uuid import uuid4

from google.adk import Runner, Workflow
from google.adk.agents._streaming_mode import StreamingMode
from google.adk.agents.run_config import RunConfig
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types
from pydantic import ValidationError
from pydantic_core import from_json

from .agent import ANALYZER, APP_NAME, SYNTHESIZER
from .schemas import ActionableSpec, AmbiguityAnalysis
from .telemetry import RunTrace

logger = logging.getLogger(__name__)

EventKind = Literal["trace", "analysis", "clarification", "spec_delta", "spec", "error"]
Packet = tuple[EventKind, dict[str, Any]]


class RunError(Exception):
    def __init__(self, status: int, code: str, message: str, run: Run | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.run = run


@dataclass
class Run:
    trace: RunTrace
    id: str = field(default_factory=lambda: uuid4().hex)
    expires_at: float = 0
    busy: bool = True
    invocation_id: str | None = None
    interrupt: types.FunctionCall | None = None
    analysis: AmbiguityAnalysis | None = None
    spec: ActionableSpec | None = None
    answer_digest: bytes | None = None

    def packet(self, kind: EventKind, **data: Any) -> Packet:
        return kind, {"run_id": self.id, "trace": self.trace.snapshot().model_dump(mode="json"), **data}


class WorkflowRuntime:
    def __init__(
        self,
        workflow: Workflow,
        model_id: str,
        *,
        starts_per_minute: int = 45,
        max_runs: int = 256,
        ttl_seconds: int = 900,
    ) -> None:
        self.model_id = model_id
        self.sessions = InMemorySessionService()
        self.runner = Runner(app_name=APP_NAME, node=workflow, session_service=self.sessions)
        self.runs: dict[str, Run] = {}
        self.recent: deque[float] = deque()
        self.starts_per_minute = starts_per_minute
        self.max_runs = max_runs
        self.ttl_seconds = ttl_seconds

    async def forget_session(self, run: Run) -> None:
        await self.sessions.delete_session(app_name=APP_NAME, user_id=run.id, session_id=run.id)

    async def expire(self) -> None:
        now = monotonic()
        expired = [run for run in self.runs.values() if not run.busy and run.expires_at <= now]
        for run in expired:
            del self.runs[run.id]
        for run in expired:
            await self.forget_session(run)

    async def start(self) -> Run:
        await self.expire()
        now = monotonic()
        while self.recent and self.recent[0] <= now - 60:
            self.recent.popleft()
        if len(self.recent) >= self.starts_per_minute:
            raise RunError(429, "demo_busy", "The demo is busy. Try again in a minute.")
        if len(self.runs) >= self.max_runs:
            evict = next(
                (item.id for item in self.runs.values() if not item.busy and not item.interrupt), None
            )
            if evict is None:
                raise RunError(429, "demo_busy", "The demo is busy. Try again in a minute.")
            del self.runs[evict]
        run = Run(RunTrace(self.model_id))
        self.runs[run.id] = run
        self.recent.append(now)
        run.trace.enter("analyzing")
        return run

    async def resume(self, run_id: str, answers: list[str]) -> Run:
        await self.expire()
        run = self.runs.get(run_id)
        if run is None:
            raise RunError(404, "run_expired", "This run has expired. Analyze the request again.")
        if run.busy:
            raise RunError(409, "run_busy", "An operation is already running.", run)
        digest = hashlib.sha256(json.dumps(answers).encode()).digest()
        if run.spec is not None and run.answer_digest == digest:
            return run
        if not run.interrupt or not run.analysis:
            raise RunError(409, "run_not_waiting", "This run is no longer waiting for answers.", run)
        if len(answers) != len(run.analysis.clarifying_questions):
            raise RunError(422, "answer_count", "Submit one answer slot per clarification question.", run)

        run.busy = True
        run.answer_digest = digest
        run.trace.enter("synthesizing")
        return run

    async def stream(
        self, run: Run, *, request_text: str | None = None, answers: list[str] | None = None
    ) -> AsyncGenerator[Packet]:
        if run.spec is not None:
            yield run.packet("spec", spec=run.spec.model_dump(mode="json"))
            return

        pending: types.FunctionCall | None = None
        synthesis: ActionableSpec | None = None
        partial = ""
        terminal: Packet
        try:
            async with asyncio.timeout(55):
                if request_text is not None:
                    await self.sessions.create_session(app_name=APP_NAME, user_id=run.id, session_id=run.id)
                    message = types.UserContent(parts=[types.Part(text=request_text)])
                else:
                    assert run.interrupt and run.interrupt.id and run.interrupt.name and answers is not None
                    message = types.UserContent(
                        parts=[
                            types.Part(
                                function_response=types.FunctionResponse(
                                    id=run.interrupt.id,
                                    name=run.interrupt.name,
                                    response={"answers": answers},
                                )
                            )
                        ]
                    )
                    run.interrupt = None
                yield run.packet("trace")

                events = self.runner.run_async(
                    user_id=run.id,
                    session_id=run.id,
                    new_message=message,
                    invocation_id=run.invocation_id,
                    run_config=RunConfig(streaming_mode=StreamingMode.SSE, max_llm_calls=2),
                )
                async with aclosing(events):
                    async for event in events:
                        run.trace.observe(event)
                        if event.error_code:
                            raise RunError(502, "model_error", "Gemini could not finish this request.", run)

                        stage = event.node_info.name
                        if stage == ANALYZER and event.output is not None and run.analysis is None:
                            run.analysis = AmbiguityAnalysis.model_validate(event.output)
                            run.trace.finish(ANALYZER)
                            yield run.packet("analysis", analysis=run.analysis.model_dump(mode="json"))
                            if not run.analysis.needs_answers:
                                run.trace.enter("synthesizing")
                                yield run.packet("trace")

                        if event.long_running_tool_ids:
                            matches = [
                                call
                                for call in event.get_function_calls()
                                if call.id in event.long_running_tool_ids
                            ]
                            if len(matches) != 1 or not run.analysis or not run.analysis.needs_answers:
                                raise RuntimeError("Unexpected workflow interruption")
                            pending = matches[0]
                            run.invocation_id = event.invocation_id

                        if stage == SYNTHESIZER and event.partial and event.content:
                            delta = "".join(
                                part.text
                                for part in event.content.parts or []
                                if part.text and not part.thought
                            )
                            if delta:
                                run.trace.synthesis_token()
                                partial += delta
                                yield run.packet("spec_delta", delta=delta, preview=spec_preview(partial))
                        if stage == SYNTHESIZER and event.output is not None:
                            synthesis = ActionableSpec.model_validate(event.output)
                            run.trace.synthesis_token()
                            run.trace.finish(SYNTHESIZER)

            # Let ADK finish writing its invocation events before making the run resumable.
            if pending is not None and run.analysis:
                run.interrupt = pending
                run.trace.enter("awaiting_answers")
                terminal = run.packet("clarification", questions=run.analysis.clarifying_questions)
            elif synthesis is not None:
                run.spec = synthesis
                run.trace.enter("completed")
                terminal = run.packet("spec", spec=synthesis.model_dump(mode="json"))
            else:
                raise RunError(502, "empty_result", "Gemini returned no execution plan.", run)
        except (TimeoutError, ValidationError, RunError) as exc:
            run.trace.enter("failed")
            if isinstance(exc, RunError):
                code, message_text = exc.code, str(exc)
            elif isinstance(exc, TimeoutError):
                code, message_text = "timeout", "This run timed out. Analyze the request again."
            else:
                code, message_text = "invalid_output", "Gemini returned an invalid response. Try again."
            logger.warning("Run %s failed with %s", run.id, code)
            terminal = run.packet("error", code=code, message=message_text)
        except Exception as exc:
            run.trace.enter("failed")
            logger.warning("Run %s failed with %s", run.id, type(exc).__name__)
            terminal = run.packet(
                "error", code="workflow_error", message="Momentum could not finish the run. Try again."
            )
        finally:
            run.expires_at = monotonic() + self.ttl_seconds
            run.busy = False
            if run.interrupt is None:
                if run.trace.transitions[-1].state not in ("completed", "failed"):
                    run.trace.enter("failed")
                # A disconnected client can cancel the enclosing ASGI task group.
                cleanup = asyncio.create_task(self.forget_session(run))
                await asyncio.shield(cleanup)
        yield terminal


def spec_preview(partial: str) -> dict[str, str | list[str]]:
    """Recover displayable fields while Gemini is still emitting JSON."""
    try:
        value = from_json(partial, allow_partial="trailing-strings")
    except ValueError:
        return {}
    if not isinstance(value, dict):
        return {}
    return {
        name: entry
        for name, entry in value.items()
        if name in ActionableSpec.model_fields
        and (
            isinstance(entry, str) or isinstance(entry, list) and all(isinstance(item, str) for item in entry)
        )
    }
