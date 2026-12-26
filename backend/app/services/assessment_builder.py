"""Turns the model's output into an Assessment, without trusting it blindly."""

import math

from app.models.assessment import (
    Answer,
    Assessment,
    Grade,
    Mapping,
    ModelOutput,
    ModelRegion,
    Question,
    Region,
    Summary,
)

# Matches below this confidence are shown to the teacher as uncertain.
CONFIDENCE_THRESHOLD = 0.6


def build_assessment(output: ModelOutput, pages: list[str]) -> Assessment:
    if not output.questions:
        raise ValueError("No questions were found in the question paper.")

    questions: list[Question] = []
    for item in output.questions:
        if any(existing.id == item.id for existing in questions):
            raise ValueError("The model returned duplicate question ids.")
        marks = item.marks if item.marks is not None and math.isfinite(item.marks) and item.marks > 0 else None
        questions.append(Question(id=item.id, number=item.number, text=item.text, marks=marks, page=max(1, item.page)))

    answers: dict[str, Answer] = {}
    for item in output.answers:
        regions = [r for r in (_region(region, len(pages)) for region in item.regions) if r]
        answers[item.answer_id] = Answer(
            answer_id=item.answer_id,
            question_number=item.question_number,
            text=item.text,
            page=regions[0].page if regions else 1,
            regions=regions,
        )

    results = {}
    for result in output.results:
        results.setdefault(result.question_id, result)

    mappings: list[Mapping] = []
    grades: list[Grade] = []
    used: set[str] = set()

    for question in questions:
        result = results.get(question.id)
        answer_id = result.answer_id if result else None
        confidence = _clamp(result.confidence, 0, 1) if result else 0
        score = result.score if result else None
        correctness = result.correctness if result else "Needs review"
        feedback = result.feedback if result else "The AI returned no result for this question."

        # An answer id that does not exist, or is already taken, cannot be trusted.
        bad_reference = answer_id is not None and (answer_id not in answers or answer_id in used)

        if result is None or bad_reference:
            status, answer_id, score, correctness = "uncertain", None, None, "Needs review"
            if bad_reference:
                feedback = "The AI could not link this question to an answer reliably."
        elif answer_id is None:
            status, correctness = "unanswered", "Not answered"
            score = 0
        else:
            status = "matched" if confidence >= CONFIDENCE_THRESHOLD else "uncertain"
            used.add(answer_id)

        if question.marks is None or score is None or not math.isfinite(score):
            score = None
        else:
            score = _clamp(score, 0, question.marks)

        mappings.append(Mapping(questionId=question.id, answerId=answer_id, confidence=confidence, status=status))
        grades.append(Grade(questionId=question.id, score=score, maxScore=question.marks, correctness=correctness, feedback=feedback))

    return Assessment(
        questions=questions,
        answers=list(answers.values()),
        mappings=mappings,
        grades=grades,
        unmatchedAnswerIds=[answer_id for answer_id in answers if answer_id not in used],
        pages=pages,
        summary=summarize(mappings, grades),
        mode="gemini",
    )


def summarize(mappings: list[Mapping], grades: list[Grade]) -> Summary:
    """Totals cover graded questions only. They are always computed here, never by the model."""
    graded = [grade for grade in grades if grade.score is not None and grade.maxScore is not None]
    return Summary(
        earned=sum(grade.score for grade in graded),
        total=sum(grade.maxScore for grade in graded),
        answered=sum(1 for mapping in mappings if mapping.answerId),
        questionCount=len(mappings),
        ungraded=len(grades) - len(graded),
    )


def _region(region: ModelRegion, page_count: int) -> Region | None:
    values = (region.x, region.y, region.width, region.height)
    if not (1 <= region.page <= page_count) or not all(math.isfinite(v) for v in values):
        return None
    x, y = _clamp(region.x, 0, 1), _clamp(region.y, 0, 1)
    width, height = _clamp(region.width, 0, 1 - x), _clamp(region.height, 0, 1 - y)
    if width == 0 or height == 0:
        return None
    return Region(page=region.page, x=x, y=y, width=width, height=height)


def _clamp(value: float, low: float, high: float) -> float:
    if not math.isfinite(value):
        return low
    return max(low, min(high, value))
