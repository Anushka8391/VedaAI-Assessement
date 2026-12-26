from typing import Literal

from pydantic import BaseModel, Field


class Region(BaseModel):
    page: int = Field(ge=1)
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    width: float = Field(ge=0, le=1)
    height: float = Field(ge=0, le=1)


class Question(BaseModel):
    id: str
    number: str
    text: str
    marks: float | None = None
    page: int = 1


class Answer(BaseModel):
    answer_id: str
    question_number: str | None = None
    text: str
    page: int
    regions: list[Region] = []


class Mapping(BaseModel):
    questionId: str
    answerId: str | None = None
    confidence: float = Field(ge=0, le=1)
    status: Literal["matched", "unanswered", "uncertain"]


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
    ungraded: int = 0


class Assessment(BaseModel):
    questions: list[Question]
    answers: list[Answer]
    mappings: list[Mapping]
    grades: list[Grade]
    unmatchedAnswerIds: list[str] = []
    pages: list[str] = []
    summary: Summary
    mode: Literal["gemini", "demo"]


# The shape Gemini is asked to return. It is deliberately smaller than Assessment:
# totals, page images and the mode are decided by our code, never by the model.


class ModelRegion(BaseModel):
    page: int
    x: float
    y: float
    width: float
    height: float


class ModelQuestion(BaseModel):
    id: str
    number: str
    text: str
    marks: float | None = None
    page: int


class ModelAnswer(BaseModel):
    answer_id: str
    question_number: str | None = None
    text: str
    regions: list[ModelRegion]


class ModelResult(BaseModel):
    question_id: str
    answer_id: str | None = None
    confidence: float
    score: float | None = None
    correctness: Literal["Correct", "Partly correct", "Incorrect", "Not answered", "Needs review"]
    feedback: str


class ModelOutput(BaseModel):
    questions: list[ModelQuestion]
    answers: list[ModelAnswer]
    results: list[ModelResult]
