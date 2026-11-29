"""Contracts shared by the Gemini calls, ADK workflow and HTTP API."""

from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

AMBIGUITY_THRESHOLD = 0.60
MAX_QUESTIONS = 3
MAX_REQUEST_LENGTH = 8_000
MAX_ANSWER_LENGTH = 1_000

NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
AnswerText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=MAX_ANSWER_LENGTH)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)


class AmbiguityAnalysis(Contract):
    is_ambiguous: bool = Field(description="True if critical constraints are missing.")
    ambiguity_score: float = Field(ge=0, le=1, description="0 is fully clear and 1 is highly vague.")
    detected_gaps: list[NonEmptyText] = Field(description="Specific missing constraints, in priority order.")
    clarifying_questions: list[NonEmptyText] = Field(
        max_length=MAX_QUESTIONS,
        description="Targeted, non-redundant questions for the highest-impact gaps.",
    )

    @model_validator(mode="after")
    def validate_clarification(self) -> Self:
        if self.is_ambiguous != (self.ambiguity_score >= AMBIGUITY_THRESHOLD):
            raise ValueError("The ambiguity flag must agree with the score threshold.")
        normalized = {q.casefold().rstrip("? ") for q in self.clarifying_questions}
        if len(normalized) != len(self.clarifying_questions):
            raise ValueError("Clarifying questions must be distinct.")
        if self.needs_answers and (not self.detected_gaps or not self.clarifying_questions):
            raise ValueError("A high-ambiguity request requires gaps and at least one clarifying question.")
        return self

    @property
    def needs_answers(self) -> bool:
        return self.is_ambiguous and self.ambiguity_score >= AMBIGUITY_THRESHOLD


class ActionableSpec(Contract):
    objective: NonEmptyText = Field(description="Single-sentence goal.")
    confirmed_constraints: list[NonEmptyText] = Field(
        description="Explicit facts from the request or answers."
    )
    execution_steps: list[NonEmptyText] = Field(min_length=1, description="Ordered, concrete action items.")
    open_risks: list[NonEmptyText] = Field(description="Unresolved edge cases or assumptions.")
    stakeholder_message: NonEmptyText = Field(description="Diplomatic, ready-to-send response.")


class AnalyzeRequest(Contract):
    request: NonEmptyText = Field(max_length=MAX_REQUEST_LENGTH)


class ClarificationAnswers(Contract):
    answers: list[AnswerText] = Field(min_length=1, max_length=MAX_QUESTIONS)
