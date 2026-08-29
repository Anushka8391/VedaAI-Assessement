from fastapi import APIRouter, File, UploadFile

from app.models.assessment import Assessment
from app.services.demo_data import demo_assessment
from app.services.document_processing import render_pages
from app.services.gemini_service import extract_with_gemini, normalize_assessment_payload

router = APIRouter()


@router.post("/process", response_model=Assessment)
async def process_assessment(
    question_paper: UploadFile = File(...), answer_sheet: UploadFile = File(...)
) -> Assessment:
    question_content = await question_paper.read()
    answer_content = await answer_sheet.read()
    try:
        extracted = await extract_with_gemini(question_content, question_paper.filename or "question.pdf", answer_content, answer_sheet.filename or "answers.pdf")
        if not isinstance(extracted, dict) or not isinstance(extracted.get("questions"), list) or not isinstance(extracted.get("answers"), list):
            raise ValueError("Gemini response is missing questions or answers.")

        result = normalize_assessment_payload(extracted)
        result.mode = "gemini"
        return result
    except (RuntimeError, ValueError, TypeError):
        result = demo_assessment()
        result.mode = "demo"
        result.pages = await render_pages(answer_content, answer_sheet.filename or "answers.pdf")
        return result
