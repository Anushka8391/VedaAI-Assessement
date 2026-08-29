import json
import os
from typing import Any

from app.models.assessment import Answer, Assessment, Grade, Mapping, Question, Region, Summary

try:
    from google import genai
    from google.genai import types
except ImportError:  # Demo mode remains available without the optional SDK.
    genai = None
    types = None


PROMPT = """You are extracting a biology assessment. Return JSON only with keys questions and answers. Preserve printed question order and labelled subparts. Each answer must have answer_id, question_number (null when uncertain), text, page, and regions with normalized x,y,width,height from 0 to 1. Do not invent numbering."""


async def extract_with_gemini(question_bytes: bytes, question_name: str, answer_bytes: bytes, answer_name: str) -> dict:
    key = os.getenv("GEMINI_API_KEY")
    if not key or genai is None or types is None:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    client = genai.Client(api_key=key)
    model = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")
    response = client.models.generate_content(
        model=model,
        contents=[PROMPT, types.Part.from_bytes(data=question_bytes, mime_type=_mime(question_name)), types.Part.from_bytes(data=answer_bytes, mime_type=_mime(answer_name))],
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def normalize_assessment_payload(payload: dict[str, Any]) -> Assessment:
    questions = [_coerce_question(item) for item in payload.get("questions", [])]
    answers = [_coerce_answer(item) for item in payload.get("answers", [])]
    mappings = [_coerce_mapping(item) for item in payload.get("mappings", [])]
    grades = [_coerce_grade(item) for item in payload.get("grades", [])]
    summary = Summary.model_validate(payload.get("summary", {})) if payload.get("summary") else Summary(earned=0, total=0, answered=0, questionCount=len(questions))
    pages = payload.get("pages", [])
    mode = payload.get("mode", "gemini")
    return Assessment(questions=questions, answers=answers, mappings=mappings, grades=grades, pages=pages, summary=summary, mode=mode)


def _coerce_question(item: Any) -> Question:
    if isinstance(item, Question):
        return item
    question = dict(item)
    if "id" not in question and "question_id" in question:
        question["id"] = question["question_id"]
    if "number" not in question and "q" in question:
        question["number"] = str(question["q"])
    if "text" not in question and "question" in question:
        question["text"] = question["question"]
    return Question.model_validate(question)


def _coerce_answer(item: Any) -> Answer:
    if isinstance(item, Answer):
        return item
    answer = dict(item)
    if "answer_id" not in answer and "id" in answer:
        answer["answer_id"] = answer["id"]
    if "question_number" not in answer and "q" in answer:
        answer["question_number"] = answer["q"]
    if "regions" not in answer and "boxes" in answer:
        answer["regions"] = answer["boxes"]
    if "regions" in answer and isinstance(answer["regions"], list):
        answer["regions"] = [_coerce_region(region) for region in answer["regions"]]
    return Answer.model_validate(answer)


def _coerce_mapping(item: Any) -> Mapping:
    if isinstance(item, Mapping):
        return item
    mapping = dict(item)
    if "questionId" not in mapping and "question_id" in mapping:
        mapping["questionId"] = mapping["question_id"]
    if "answerId" not in mapping and "answer_id" in mapping:
        mapping["answerId"] = mapping["answer_id"]
    if "confidence" not in mapping and "score" in mapping:
        mapping["confidence"] = float(mapping["score"])
    return Mapping.model_validate(mapping)


def _coerce_grade(item: Any) -> Grade:
    if isinstance(item, Grade):
        return item
    return Grade.model_validate(dict(item))


def _coerce_region(item: Any) -> Region:
    if isinstance(item, Region):
        return item
    return Region.model_validate(dict(item))


def _mime(filename: str) -> str:
    if filename.lower().endswith(".pdf"):
        return "application/pdf"
    return "image/png" if filename.lower().endswith(".png") else "image/jpeg"
