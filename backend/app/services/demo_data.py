"""Fixed sample result for showing the interface. It is never built from uploaded files."""

from app.models.assessment import Answer, Assessment, Grade, Mapping, Question, Region
from app.services.assessment_builder import summarize

# (id, number, marks, question)
_QUESTIONS = [
    ("q1", "1", 4, "Explain the process of photosynthesis."),
    ("q2", "2", 5, "Describe the flow of blood through the human heart."),
    ("q3", "3", 3, "What is the function of chloroplasts?"),
    ("q4", "4", 4, "Explain how an alveolus is adapted for gaseous exchange."),
    ("q11a", "11(a)", 2, "Define transpiration."),
]

# (id, label written by the student, page, top, answer)
_ANSWERS = [
    ("ans_1", "2", 1, 0.16, "Blood enters the right atrium, moves to the right ventricle, then to the lungs. It returns to the left atrium and is pumped from the left ventricle to the body."),
    ("ans_2", "1", 1, 0.43, "Green plants use light energy to convert carbon dioxide and water into glucose and oxygen."),
    ("ans_3", "4", 2, 0.22, "The alveolus has a large surface area, a thin wall and a rich blood supply."),
    ("ans_4", "11(a)", 2, 0.57, "Transpiration is the loss of water vapour from leaves, mainly through the stomata."),
    ("ans_5", None, 2, 0.75, "The kidney filters the blood in the nephron."),
]

# question id: (answer id, score, correctness, feedback)
_RESULTS = {
    "q1": ("ans_2", 4, "Correct", "Clear explanation of reactants and products."),
    "q2": ("ans_1", 4, "Partly correct", "The route is right. Mention the valves and the pulmonary artery."),
    "q3": (None, 0, "Not answered", "No answer was found for this question."),
    "q4": ("ans_3", 4, "Correct", "Covers surface area, thin walls and blood supply."),
    "q11a": ("ans_4", 2, "Correct", "Accurate definition."),
}


def demo_assessment() -> Assessment:
    questions = [Question(id=i, number=n, marks=m, text=t) for i, n, m, t in _QUESTIONS]
    answers = [
        Answer(answer_id=i, question_number=label, page=page, text=text, regions=[Region(page=page, x=0.1, y=top, width=0.8, height=0.15)])
        for i, label, page, top, text in _ANSWERS
    ]
    mappings = [
        Mapping(questionId=q.id, answerId=_RESULTS[q.id][0], confidence=1 if _RESULTS[q.id][0] else 0, status="matched" if _RESULTS[q.id][0] else "unanswered")
        for q in questions
    ]
    grades = [
        Grade(questionId=q.id, score=_RESULTS[q.id][1], maxScore=q.marks, correctness=_RESULTS[q.id][2], feedback=_RESULTS[q.id][3])
        for q in questions
    ]
    return Assessment(
        questions=questions,
        answers=answers,
        mappings=mappings,
        grades=grades,
        unmatchedAnswerIds=["ans_5"],
        summary=summarize(mappings, grades),
        mode="demo",
    )
