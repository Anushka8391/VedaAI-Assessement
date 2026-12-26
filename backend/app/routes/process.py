import logging
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.assessment import Assessment
from app.services.assessment_builder import build_assessment
from app.services.demo_data import demo_assessment
from app.services.document_processing import (
    MAX_FILE_BYTES,
    Document,
    InvalidUpload,
    inspect_document,
    render_pages,
)
from app.services.gemini_service import (
    GeminiError,
    GeminiNotConfigured,
    extract_with_gemini,
)

router = APIRouter()
logger = logging.getLogger(__name__)


async def _read(upload: UploadFile, label: str) -> Document:
    # Read one byte past the limit so that oversized files are detected.
    return inspect_document(await upload.read(MAX_FILE_BYTES + 1), label)


@router.post("/process", response_model=Assessment)
async def process_assessment(
    question_paper: Annotated[UploadFile, File()], answer_sheet: Annotated[UploadFile, File()]
) -> Assessment:
    # A failure here is always reported as an error. We never substitute sample data.
    try:
        question = await _read(question_paper, "question paper")
        answer = await _read(answer_sheet, "answer sheet")
        pages = render_pages(answer)
        output = await extract_with_gemini((question.content, question.mime), (answer.content, answer.mime))
        return build_assessment(output, pages)
    except InvalidUpload as error:
        raise HTTPException(error.status_code, error.message) from error
    except GeminiNotConfigured as error:
        raise HTTPException(503, "AI marking is not set up on this server. You can view the sample demo instead.") from error
    except (GeminiError, ValueError) as error:
        logger.warning("Assessment failed: %s", error)
        raise HTTPException(502, "The AI service could not process these files. Please try again.") from error


@router.get("/demo", response_model=Assessment)
async def demo() -> Assessment:
    return demo_assessment()
