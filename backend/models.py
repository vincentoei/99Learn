import re
from datetime import date, datetime
from typing import Annotated, Final, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)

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
ClarificationField = Literal["geography", "period", "temporal_scope"]
TemporalScope = Literal["timeless", "current", "historical"]
EvidenceReason = Literal[
    "missing_passages",
    "publication_date_unknown",
    "publication_too_old",
    "source_context",
    "insufficient_questions",
]


class GenerationRequest(Contract):
    topic: Annotated[str, Field(min_length=3, max_length=300)] = DEFAULT_TOPIC
    difficulty: Difficulty = "easy"
    count: Literal[5, 10] = 5
    refinement: Annotated[str, Field(max_length=300)] = ""
    geography: Annotated[str, Field(max_length=120)] = ""
    period: Annotated[str, Field(max_length=120)] = ""
    temporal_scope: TemporalScope | None = None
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
    publication_date_evidence: "PublicationDateEvidence | None" = None
    passages: list[Passage]
    context: SourceContext | None = None


class PublicationDateEvidence(Contract):
    kind: Literal["provider_metadata", "passage", "page_metadata", "page_header"]
    value: Annotated[str, Field(min_length=1, max_length=500)]
    source_url: HttpUrl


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
    plausible_distractors: bool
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
    finish_reason: str | None = None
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
    difficulty: Difficulty
    sources: list[Source]
    metadata: Metadata

    @model_validator(mode="after")
    def complete_evidence_contract(self) -> "Quiz":
        """Shared final checks for live generation, offers and saved playback."""
        if len(self.questions) != self.count or self.count > self.requested_count:
            raise ValueError("Quiz counts must match the retained Questions")
        if {q.id for q in self.questions} != {f"q{i + 1}" for i in range(self.count)}:
            raise ValueError("Question identifiers must be unique and complete")
        if (
            len({re.sub(r"\W+", "", q.text.casefold()) for q in self.questions})
            != self.count
        ):
            raise ValueError("Question wording must be distinct")
        sources = {source.id: source for source in self.sources}
        passages = {
            passage.id: (source.id, passage.text)
            for source in self.sources
            for passage in source.passages
        }
        if len(sources) != len(self.sources) or len(passages) != sum(
            len(source.passages) for source in self.sources
        ):
            raise ValueError("Source and passage identifiers must be unique")
        for source in self.sources:
            if source.context and source.context.source_id != source.id:
                raise ValueError("Source context must reference its Source")
        for question in self.questions:
            for citation in question.citations:
                retained = passages.get(citation.passage_id)
                if (
                    retained is None
                    or retained[0] != citation.source_id
                    or citation.quote not in retained[1]
                ):
                    raise ValueError(
                        "Citations must reference retained evidence verbatim"
                    )
        return self


class SavedExample(Contract):
    id: Literal["valuation-fundamentals", "professional-skills", "buyer-objections"]
    record_url: HttpUrl
    quiz: Quiz


class SavedExampleFailure(Contract):
    outcome: Literal["example_unavailable"] = "example_unavailable"
    message: str = (
        "This saved example is unavailable or failed validation. No Quiz was loaded."
    )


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
    evidence_reason: EvidenceReason | None = None
