from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from typing_extensions import Annotated

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
SourceId = Annotated[str, StringConstraints(pattern=r"^S[0-9]{2,}$")]
RequirementId = Annotated[str, StringConstraints(pattern=r"^REQ-[0-9]{2,}$")]
DecisionId = Annotated[str, StringConstraints(pattern=r"^D-[0-9]{2,}$")]
MilestoneId = Annotated[str, StringConstraints(pattern=r"^M-[0-9]{2,}$")]
DependencyId = Annotated[str, StringConstraints(pattern=r"^DEP-[0-9]{2,}$")]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class WorkspaceInput(Model):
    source: Annotated[str, StringConstraints(strip_whitespace=True, min_length=30, max_length=25_000)]
    clarification: Annotated[str, StringConstraints(strip_whitespace=True, max_length=6_000)] = ""


class Fact(Model):
    statement: Text
    source_id: SourceId
    quote: Text


class Decision(Model):
    id: DecisionId
    category: Literal["scope", "ownership", "timing", "SLA", "handoff", "conflict", "approval"]
    issue: Text
    question: Text
    decision_owner: Text | None
    source_ids: list[SourceId]


class Intake(Model):
    facts: list[Fact] = Field(min_length=1)
    decisions: list[Decision]


class Requirement(Model):
    id: RequirementId
    statement: Text
    acceptance: Text
    status: Literal["confirmed", "proposed", "blocked"]
    source_ids: list[SourceId] = Field(min_length=1)
    decision_ids: list[DecisionId]


class Raci(Model):
    requirement_id: RequirementId
    responsible: Text | None
    accountable: Text | None
    consulted: list[Text]
    informed: list[Text]


class Milestone(Model):
    id: MilestoneId
    name: Text
    timing: Text | None
    exit_criteria: Text
    requirement_ids: list[RequirementId] = Field(min_length=1)
    depends_on: list[MilestoneId]
    decision_ids: list[DecisionId]


class Dependency(Model):
    id: DependencyId
    prerequisite: Text
    receiving_team: Text | None
    effect: Text
    requirement_ids: list[RequirementId] = Field(min_length=1)
    source_ids: list[SourceId] = Field(min_length=1)


class ServiceLevel(Model):
    requirement_id: RequirementId
    measure: Text
    target: Text | None
    source_ids: list[SourceId]


class Risk(Model):
    condition: Text
    effect: Text
    mitigation: Text
    decision_ids: list[DecisionId]


class Spec(Model):
    title: Text
    objective: Text
    in_scope: list[Text] = Field(min_length=1)
    out_of_scope: list[Text]
    requirements: list[Requirement] = Field(min_length=1)
    raci: list[Raci] = Field(min_length=1)
    milestones: list[Milestone] = Field(min_length=1)
    dependencies: list[Dependency]
    service_levels: list[ServiceLevel]
    risks: list[Risk]


class Change(Model):
    section: Literal["scope", "requirements", "raci", "milestones", "dependencies", "service_levels", "risks"]
    severity: Literal["blocker", "major", "minor"]
    defect: Text
    before: Text | None
    after: Text | None


class Review(Model):
    findings: list[Change]
    extra_decisions: list[Decision]
    final: Spec


class Delivery(Model):
    intake: Intake
    final: Spec
