"""Deterministic, auditable scoring for the golden hidden-context suite."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

from momentum_agent.schemas import MAX_QUESTIONS, ActionableSpec, Contract, NonEmptyText
from pydantic import Field, model_validator

DATASET = Path(__file__).parent / "datasets" / "golden_v1.jsonl"

# The annotations describe the intent of a question, with concise aliases for common phrasing.
QUESTION_TOPICS: dict[str, str] = {
    "approval": r"approv\w*|sign[- ]?off|sign\s*off|who.{0,32}authorize",
    "audience": r"audience|recipients?|who.{0,45}(?:for|see|read|receiv|us(?:e|ing)|access|target)",
    "budget": r"budgets?|cost (?:ceiling|limit|cap)|spend|how much.{0,25}cost",
    "channel": r"channel|where.{0,35}(?:post|send|share|publish|deliver)|how.{0,20}distribut|slack|email",
    "compliance": r"compliance|polic(?:y|ies)|regulated|legal requirement|regulat\w*|consent",
    "coverage": r"regions?|geograph\w*|markets?|countries|country|locations?|which.{0,30}(?:sites?|offices?)",
    "data_fields": r"fields?|columns?|attributes?|what data.{0,25}(?:include|collect)|detail.{0,8}level",
    "data_source": (
        r"data sources?|source of truth|which.{0,35}(?:data|logs|records|dashboard|system)|pull.{0,15}from"
    ),
    "deadline": (
        r"deadlines?|due\b|by when|time(?:frame|line)|how soon|"
        r"when.{0,36}(?:need|ready|complete|deliver|due|finish|target)|what time"
    ),
    "environment": r"environments?|production|staging|sandbox|which.{0,20}(?:cluster|account|tenant)",
    "format": r"formats?|artifact|file type|template|length|pdf|spreadsheet|\bcsv\b|one.page|slide deck",
    "handoff": r"hand[- ]?off|dependencies|dependenc\w*|prerequisite|blockers?|what.{0,20}before",
    "impact": r"impacts?|blast radius|affected|outage|how many users|severity",
    "language": r"languages?|localiz\w*|translat\w*|english|french|spanish|arabic",
    "next_update": r"check[- ]?in|next update|cadence|update.{0,15}(?:frequency|interval)|how often",
    "owner": r"owners?|responsib\w*|who.{0,35}(?:own|lead|coordinate|handle|maintain|implement|run|manage)",
    "permissions": (
        r"permissions?|roles?|privileges?|who.{0,30}(?:authorized|allowed|can.{0,8}access)|access controls?"
    ),
    "privacy": r"privacy|pii|personal data|identifi\w*|anonym\w*|redact\w*|sensitive|mask\w*",
    "retention": r"retention|delet\w*|purge|how long.{0,20}(?:keep|retain|stor)|storage duration|expir\w*",
    "rollback": r"roll.?back|revert|backout|back.out|abort|fallback|stop condition",
    "scope": (
        r"scop\w*|what.{0,30}(?:include|exclude|cover|focus)|"
        r"which.{0,30}(?:feature|process|customer|order|team|type)"
    ),
    "sla": r"sla|service.level|response time|turnaround|resolution time|time to (?:respond|resolve)",
    "success": r"success|acceptance|definition of done|metrics?|kpis?|threshold|measure|target.{0,15}rate",
    "volume": r"volumes?|scale|capacity|how many|row limit|rate limit|maximum|size cap|row cap",
    "window": (
        r"maintenance window|deploy(?:ment)? window|time slot|which hours|blackout|"
        r"when.{0,30}(?:deploy|schedule|switch|run|perform)"
    ),
}


class HiddenConstraint(Contract):
    topic: str
    fact: NonEmptyText
    value_terms: list[list[NonEmptyText]] = Field(min_length=1)

    def matches_question(self, text: str) -> bool:
        return question_targets(text, self.topic)


class Case(Contract):
    id: NonEmptyText
    domain: NonEmptyText
    vague_prompt: NonEmptyText
    known_topics: list[str]
    hidden_constraints: list[HiddenConstraint] = Field(min_length=3, max_length=5)

    @model_validator(mode="after")
    def validate_annotation(self) -> "Case":
        hidden = {item.topic for item in self.hidden_constraints}
        known = set(self.known_topics)
        if (hidden | known) - QUESTION_TOPICS.keys() or hidden & known:
            raise ValueError("Every question topic must be known or hidden exactly once.")
        if len(hidden) != len(self.hidden_constraints) or len(known) != len(self.known_topics):
            raise ValueError("Question topics must be unique in each case.")
        for item in self.hidden_constraints:
            if any(not group for group in item.value_terms) or not constraint_matches(item, item.fact):
                raise ValueError(f"{self.id}/{item.topic}: value terms must match the annotated fact itself.")
            if constraint_matches(item, self.vague_prompt):
                raise ValueError(f"{self.id}/{item.topic}: the initial prompt reveals a hidden fact.")
        return self


def load_dataset(path: Path = DATASET) -> tuple[list[Case], str]:
    raw = path.read_bytes()
    cases = [Case.model_validate(json.loads(line)) for line in raw.splitlines() if line.strip()]
    if len(cases) != 40 or len({case.id for case in cases}) != 40:
        raise ValueError("A golden benchmark requires exactly 40 distinct cases.")
    return cases, hashlib.sha256(raw).hexdigest()


def normalize(text: str) -> str:
    folded = unicodedata.normalize("NFKC", text).casefold().replace("%", " percent ")
    folded = re.sub(r"(?<=\d),(?=\d{3}\b)", "", folded)
    return " ".join(re.findall(r"[^\W_]+", folded))


def constraint_matches(item: HiddenConstraint, constraint: str) -> bool:
    text = f" {normalize(constraint)} "
    return all(any(f" {normalize(alias)} " in text for alias in group) for group in item.value_terms)


def question_targets(text: str, topic: str) -> bool:
    return re.search(QUESTION_TOPICS[topic], text, re.IGNORECASE) is not None


def recovery(case: Case, spec: ActionableSpec | None) -> list[str]:
    confirmed = spec.confirmed_constraints if spec else []
    return [
        item.topic
        for item in case.hidden_constraints
        if any(constraint_matches(item, constraint) for constraint in confirmed)
    ]


def precision(case: Case, questions: list[str]) -> list[bool]:
    seen: set[str] = set()
    results = []
    for question in questions:
        targets = {item.topic for item in case.hidden_constraints if item.matches_question(question)}
        asks_known = any(question_targets(question, topic) for topic in case.known_topics)
        results.append(bool(targets - seen) and not asks_known)
        if not asks_known:
            seen.update(targets)
    return results


def turn_efficient(rounds: int, questions: list[str], spec: ActionableSpec | None) -> bool:
    return spec is not None and rounds <= 1 and len(questions) <= MAX_QUESTIONS
