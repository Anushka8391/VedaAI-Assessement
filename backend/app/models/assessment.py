from typing import Literal

from pydantic import BaseModel, Field


class Region(BaseModel):
    page: int
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    width: float = Field(ge=0, le=1)
    height: float = Field(ge=0, le=1)


class Question(BaseModel):
    id: str
    number: str
    text: str
    marks: int | None = None
    page: int


class Answer(BaseModel):
    answer_id: str
    question_number: str | None = None
    text: str
    page: int
    regions: list[Region]


class Mapping(BaseModel):
    questionId: str
    answerId: str | None = None
    confidence: float = Field(ge=0, le=1)
    status: Literal["matched", "unanswered", "unmatched_answer", "uncertain"]


class Grade(BaseModel):
    questionId: str
    score: float | None = None
    maxScore: float | None = None
    correctness: str
    feedback: str


class Summary(BaseModel):
    earned: float
    total: float
    answered: int
    questionCount: int


class Assessment(BaseModel):
    questions: list[Question]
    answers: list[Answer]
    mappings: list[Mapping]
    grades: list[Grade]
    pages: list[str] = []
    summary: Summary
    mode: Literal["gemini", "demo"]
