from datetime import date, datetime
from typing import Annotated, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

DEFAULT_TOPIC: Final = (
    "Property valuation fundamentals: comparable sales, location and condition"
)
Text = Annotated[str, Field(min_length=1, max_length=1600)]
FailureOutcome = Literal[
    "access_denied",
    "evidence_shortfall",
    "provider_failure",
    "timeout",
    "invalid_candidate",
    "credits_exhausted",
    "refused",
    "incomplete_output",
    "call_limit",
    "clarification",
    "out_of_domain",
    "offer_five",
]
ValidationCheck = Literal[
    "question_schema",
    "question_identifiers",
    "question_wording",
    "evidence_reference",
    "evidence_quote",
    "review_schema",
    "review_rejected",
]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


Difficulty = Literal["easy", "medium", "hard"]
ClarificationField = Literal["geography", "period"]


class GenerationRequest(Contract):
    topic: Annotated[str, Field(min_length=3, max_length=300)] = DEFAULT_TOPIC
    difficulty: Difficulty = "easy"
    count: Literal[5, 10] = 5
    refinement: Annotated[str, Field(max_length=300)] = ""
    geography: Annotated[str, Field(max_length=120)] = ""
    period: Annotated[str, Field(max_length=120)] = ""
    accept_five_token: Annotated[str, Field(max_length=120000)] = ""


class TopicScope(Contract):
    in_domain: bool
    location_dependent: bool
    geography: str | None
    temporal_scope: Literal["timeless", "current", "historical"]
    requested_period: str | None


class TopicContext(TopicScope):
    topic: str
    refinement: str


class Passage(Contract):
    id: str
    text: Text


class SourceContext(Contract):
    source_id: str
    publisher: Text
    authority: Literal["government", "statistics", "research", "industry", "other"]
    suitability_note: Text
    geography: str | None
    segment: str | None
    metric: str | None
    reporting_period: str | None


class Source(Contract):
    id: str
    url: HttpUrl
    title: Text
    retrieved_at: datetime
    publication_date: date | None
    passages: list[Passage]
    context: SourceContext | None = None


class Choice(Contract):
    id: Literal["A", "B", "C", "D"]
    text: Text


class Citation(Contract):
    source_id: str
    passage_id: str
    quote: Annotated[str, Field(min_length=12, max_length=1600)]


class QuestionContent(Contract):
    id: str
    text: Text
    choices: Annotated[list[Choice], Field(min_length=4, max_length=4)]
    correct_choice_id: Literal["A", "B", "C", "D"]
    explanation: Text

    @field_validator("choices")
    @classmethod
    def distinct_choices(cls, choices: list[Choice]) -> list[Choice]:
        if {c.id for c in choices} != {"A", "B", "C", "D"} or len(
            {" ".join(c.text.casefold().split()) for c in choices}
        ) != 4:
            raise ValueError(
                "Four distinct choices with unique identifiers are required"
            )
        return choices


class Question(QuestionContent):
    citations: Annotated[list[Citation], Field(min_length=1, max_length=3)]


class PassageSelection(Contract):
    passage_id: str


class GeneratedQuestion(QuestionContent):
    citations: Annotated[list[PassageSelection], Field(min_length=1, max_length=3)]


class GeneratedCandidate(Contract):
    questions: Annotated[list[GeneratedQuestion], Field(min_length=5, max_length=10)]


class Candidate(Contract):
    questions: Annotated[list[Question], Field(min_length=5, max_length=10)]


class QuestionReview(Contract):
    question_id: str
    supported: bool
    single_answer: bool
    distinct_learning_point: bool
    easy_english: bool
    suitable_source: bool
    reasoning_type: Literal["identify", "interpret", "apply"]
    reasoning_requirement: Annotated[str, Field(min_length=12, max_length=400)]
    matches_difficulty: bool
    matches_context: bool
    scope_consistent: bool


class Review(Contract):
    approved: bool
    sources: list[SourceContext]
    questions: Annotated[list[QuestionReview], Field(min_length=5, max_length=10)]


class CallRecord(Contract):
    stage: str
    requested_model: str
    actual_model: str | None
    provider: str | None
    max_tokens: int
    temperature: float | None
    reasoning_effort: str
    elapsed_ms: int
    status: str
    usage: dict[str, int | float | None]


class Metadata(Contract):
    generated_at: datetime
    elapsed_ms: int
    deadline_seconds: float
    search_engine: Literal["exa"] = "exa"
    calls: list[CallRecord]
    review_notice: str = "Model review is fallible and does not guarantee correctness."


class Quiz(Candidate):
    topic: str
    count: Literal[5, 10]
    requested_count: Literal[5, 10]
    context: TopicContext
    difficulty: Difficulty = "easy"
    sources: list[Source]
    metadata: Metadata


class GenerationSuccess(Contract):
    outcome: Literal["success"] = "success"
    quiz: Quiz


class GenerationFailure(Contract):
    outcome: FailureOutcome
    message: str
    metadata: Metadata | None = None
    validation_check: ValidationCheck | None = None
    offer_token: str | None = None
    clarification_field: ClarificationField | None = None
