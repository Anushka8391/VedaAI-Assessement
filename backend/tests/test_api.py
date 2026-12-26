import base64

import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.assessment import ModelOutput
from app.services import document_processing, gemini_service

client = TestClient(app)


def pdf(pages: int = 1) -> bytes:
    with pymupdf.open() as document:
        for _ in range(pages):
            document.new_page().insert_text((72, 72), "1. Photosynthesis uses light.")
        return document.tobytes()


def upload(question: bytes | None = None, answer: bytes | None = None):
    return client.post(
        "/api/process",
        files={
            "question_paper": ("q.pdf", question or pdf(), "application/pdf"),
            "answer_sheet": ("a.pdf", answer or pdf(2), "application/pdf"),
        },
    )


def model_output(**changes) -> ModelOutput:
    region = {"page": 1, "x": 0.1, "y": 0.1, "width": 0.5, "height": 0.2}
    data = {
        "questions": [
            {"id": "q1", "number": "1", "text": "Explain photosynthesis.", "marks": 4, "page": 1},
            {"id": "q2", "number": "2", "text": "Define osmosis.", "marks": 2, "page": 1},
            {"id": "q3", "number": "3", "text": "Draw a cell.", "marks": None, "page": 1},
        ],
        "answers": [
            {"answer_id": "a1", "question_number": "1", "text": "Plants use light.", "regions": [region]},
            {"answer_id": "a2", "question_number": None, "text": "Kidneys filter blood.", "regions": [{**region, "page": 9}]},
        ],
        "results": [
            {"question_id": "q1", "answer_id": "a1", "confidence": 0.9, "score": 3, "correctness": "Partly correct", "feedback": "Mention oxygen."},
            {"question_id": "q2", "answer_id": None, "confidence": 0, "score": None, "correctness": "Not answered", "feedback": "Missing."},
            {"question_id": "q3", "answer_id": None, "confidence": 0, "score": 5, "correctness": "Not answered", "feedback": "Missing."},
        ],
    }
    data.update(changes)
    return ModelOutput.model_validate(data)


class FakeGemini:
    """Stands in for genai.Client, so the real service code runs without a network."""

    def __init__(self, text=None, error=None):
        self.text, self.error, self.calls = text, error, []

    def __call__(self, **kwargs):
        fake = self

        class Models:
            async def generate_content(self, **call):
                fake.calls.append(call)
                if fake.error:
                    raise fake.error
                return type("Response", (), {"text": fake.text})()

        return type("Client", (), {"aio": type("Aio", (), {"models": Models()})()})()


@pytest.fixture
def gemini(monkeypatch):
    def install(text=None, error=None):
        fake = FakeGemini(text, error)
        monkeypatch.setenv("GEMINI_API_KEY", "test-key")
        monkeypatch.delenv("GEMINI_MODEL", raising=False)
        monkeypatch.setattr(gemini_service.genai, "Client", fake)
        return fake

    return install


def test_real_mode_returns_mapping_grades_summary_and_pages(gemini):
    fake = gemini(model_output().model_dump_json())
    response = upload()
    assert response.status_code == 200, response.text
    body = response.json()

    assert body["mode"] == "gemini"
    assert [m["status"] for m in body["mappings"]] == ["matched", "unanswered", "unanswered"]
    assert [g["score"] for g in body["grades"]] == [3, 0, None]  # q3 has no printed marks
    assert body["summary"] == {"earned": 3, "total": 6, "answered": 1, "questionCount": 3, "ungraded": 1}
    assert body["unmatchedAnswerIds"] == ["a2"]
    assert body["answers"][1]["regions"] == []  # page 9 does not exist
    assert len(body["pages"]) == 2
    assert base64.b64decode(body["pages"][0].split(",")[1]).startswith(b"\xff\xd8")

    call = fake.calls[0]
    assert call["model"] == "gemini-3.8-flash"
    assert call["config"].response_schema is ModelOutput
    assert "results:" in call["contents"][0]


def test_model_cannot_exceed_marks_or_reuse_an_answer(gemini):
    results = [
        {"question_id": "q1", "answer_id": "a1", "confidence": 0.3, "score": 99, "correctness": "Correct", "feedback": "x"},
        {"question_id": "q2", "answer_id": "a1", "confidence": 1, "score": 2, "correctness": "Correct", "feedback": "x"},
    ]
    gemini(model_output(results=results).model_dump_json())
    body = upload().json()

    assert [m["status"] for m in body["mappings"]] == ["uncertain", "uncertain", "uncertain"]
    assert [g["score"] for g in body["grades"]] == [4, None, None]
    assert body["summary"]["earned"] == 4 and body["summary"]["total"] == 4


@pytest.mark.parametrize(
    "text, error",
    [("not json", None), ('{"questions": []}', None), (None, None), (None, RuntimeError("boom secret"))],
)
def test_ai_failure_is_an_error_and_never_demo_data(gemini, text, error):
    gemini(text, error)
    response = upload()
    assert response.status_code == 502
    assert "questions" not in response.json()
    assert "secret" not in response.text


def test_missing_key_is_an_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = upload()
    assert response.status_code == 503
    assert "demo" in response.json()["detail"]


def test_demo_is_explicit_and_consistent():
    body = client.get("/api/demo").json()
    assert body["mode"] == "demo" and body["pages"] == []
    assert body["summary"]["earned"] == sum(g["score"] for g in body["grades"])
    assert body["summary"]["total"] == sum(g["maxScore"] for g in body["grades"])


@pytest.mark.parametrize(
    "content, status",
    [(b"hello, not a pdf", 415), (b"%PDF-broken", 400), (b"\x89PNG\r\n\x1a\nbroken", 400)],
)
def test_rejects_bad_files(content, status):
    assert upload(answer=content).status_code == status


def test_rejects_too_many_pages():
    assert upload(answer=pdf(document_processing.MAX_PAGES + 1)).status_code == 413


def test_rejects_a_large_file():
    big = b"%PDF-" + b"0" * document_processing.MAX_FILE_BYTES
    assert upload(answer=big).status_code == 413


def test_accepts_png_images(gemini):
    gemini(model_output().model_dump_json())
    png = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 20, 20), False).tobytes("png")
    response = upload(question=png, answer=png)
    assert response.status_code == 200, response.text
    assert response.json()["pages"][0].startswith("data:image/png;base64,")


def test_reads_jpeg_dimensions():
    jpeg = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 30, 20), False).tobytes("jpg")
    assert document_processing._image_size(jpeg, "image/jpeg") == (30, 20)
    assert document_processing.inspect_document(jpeg, "answer sheet").mime == "image/jpeg"


def test_rejects_huge_image_dimensions(monkeypatch):
    monkeypatch.setattr(document_processing, "MAX_IMAGE_PIXELS", 10)
    png = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 20, 20), False).tobytes("png")
    assert upload(answer=png).status_code == 413


def test_rejects_an_oversized_request_body():
    body = b"0" * (22 * 1024 * 1024)
    headers = {"content-type": "multipart/form-data; boundary=x"}
    assert client.post("/api/process", content=body, headers=headers).status_code == 413

    def chunks():  # no Content-Length header
        yield b'--x\r\nContent-Disposition: form-data; name="answer_sheet"; filename="a"\r\n\r\n'
        for _ in range(22):
            yield b"0" * (1024 * 1024)

    assert client.post("/api/process", content=chunks(), headers=headers).status_code == 413
