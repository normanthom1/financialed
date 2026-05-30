"""Pydantic models describing the lesson-plan request and the Groq response."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LessonRequest(BaseModel):
    year_level: int
    strand_code: str
    strand_name: str
    topic: str
    minutes: int
    class_context: str = ""
    prior_knowledge: str = ""
    include_te_reo: bool = True
    candidate_objectives: list[dict] = Field(
        default_factory=list,
        description="Candidate {code, description} dicts the model may select from for objectives_covered.",
    )

    def cache_key_payload(self) -> str:
        return "|".join(
            [
                str(self.year_level),
                self.strand_code,
                self.topic.strip().lower(),
                str(self.minutes),
                self.class_context.strip().lower(),
                self.prior_knowledge.strip().lower(),
                "tr" if self.include_te_reo else "no",
            ]
        )


class LessonSection(BaseModel):
    name: str
    minutes: int
    teacher_actions: list[str] = Field(default_factory=list)
    student_tasks: list[str] = Field(default_factory=list)


class WorksheetQuestion(BaseModel):
    question: str
    answer: str


class ExitTicket(BaseModel):
    prompt: str
    expected: str


class TeReoTerm(BaseModel):
    term: str
    translation: str
    usage_note: str = ""


class SuggestedResource(BaseModel):
    provider: str
    title: str
    why: str


class LessonResponse(BaseModel):
    learning_intentions: list[str]
    success_criteria: list[str]
    objectives_covered: list[str] = Field(
        description="Objective codes from the candidate list that this lesson actually addresses."
    )
    lesson_outline: list[LessonSection]
    worksheet_questions: list[WorksheetQuestion]
    exit_ticket: list[ExitTicket]
    differentiation: dict[str, list[str]] = Field(
        default_factory=lambda: {"extension": [], "support": []}
    )
    te_reo_glossary: list[TeReoTerm] = Field(default_factory=list)
    suggested_resources: list[SuggestedResource] = Field(default_factory=list)
