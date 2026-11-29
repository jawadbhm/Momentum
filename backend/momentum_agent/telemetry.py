"""Small, request-scoped trace derived from ADK events and monotonic clocks."""

from dataclasses import dataclass, field
from time import perf_counter
from typing import Literal

from google.adk.events import Event
from pydantic import BaseModel

from .agent import ANALYZER, SYNTHESIZER

Phase = Literal["analyzing", "awaiting_answers", "synthesizing", "completed", "failed"]


class Transition(BaseModel):
    state: Phase
    elapsed_ms: int


class Trace(BaseModel):
    model_id: str
    stage_timings_ms: dict[str, int]
    input_tokens: int | None
    output_tokens: int | None
    usage_complete: bool
    state_transitions: list[Transition]
    synthesis_ttft_ms: int | None


@dataclass
class RunTrace:
    model_id: str
    started_at: float = field(default_factory=perf_counter)
    transitions: list[Transition] = field(default_factory=list)
    stage_timings: dict[str, int] = field(default_factory=dict)
    stage_start: dict[str, float] = field(default_factory=dict)
    counts: dict[str, tuple[int, int]] = field(default_factory=dict)
    synthesis_ttft_ms: int | None = None

    def enter(self, state: Phase) -> None:
        now = perf_counter()
        self.transitions.append(Transition(state=state, elapsed_ms=round((now - self.started_at) * 1_000)))
        if state == "analyzing":
            self.stage_start[ANALYZER] = now
        if state == "synthesizing":
            self.stage_start[SYNTHESIZER] = now
        if state == "failed":
            for stage in self.stage_start:
                self.finish(stage)

    def finish(self, stage: str) -> None:
        if stage in self.stage_start and stage not in self.stage_timings:
            self.stage_timings[stage] = round((perf_counter() - self.stage_start[stage]) * 1_000)

    def synthesis_token(self) -> None:
        if self.synthesis_ttft_ms is None:
            self.synthesis_ttft_ms = round((perf_counter() - self.stage_start[SYNTHESIZER]) * 1_000)

    def observe(self, event: Event) -> None:
        stage = event.node_info.name
        usage = event.usage_metadata
        if stage in (ANALYZER, SYNTHESIZER) and not event.partial and usage:
            if usage.prompt_token_count is not None and usage.candidates_token_count is not None:
                self.counts[stage] = (
                    usage.prompt_token_count,
                    usage.candidates_token_count + (usage.thoughts_token_count or 0),
                )

    def snapshot(self) -> Trace:
        return Trace(
            model_id=self.model_id,
            stage_timings_ms=self.stage_timings,
            input_tokens=sum(count[0] for count in self.counts.values()) if self.counts else None,
            output_tokens=sum(count[1] for count in self.counts.values()) if self.counts else None,
            usage_complete=bool(self.counts) and self.counts.keys() == self.stage_start.keys(),
            state_transitions=self.transitions,
            synthesis_ttft_ms=self.synthesis_ttft_ms,
        )
