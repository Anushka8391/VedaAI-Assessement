from app.models.assessment import Assessment, Grade, Mapping, Question, Answer, Region, Summary


def demo_assessment() -> Assessment:
    questions = [
        Question(id="q1", number="1", text="Explain the process of photosynthesis.", marks=4, page=1),
        Question(id="q2", number="2", text="Describe the flow of blood through the human heart.", marks=5, page=1),
        Question(id="q3", number="3", text="What is the function of chloroplasts?", marks=3, page=1),
        Question(id="q4", number="4", text="Explain how an alveolus is adapted for gaseous exchange.", marks=4, page=2),
        Question(id="q5", number="5", text="Describe the main stages of digestion in humans.", marks=5, page=2),
        Question(id="q11a", number="11(a)", text="Define transpiration.", marks=2, page=3),
        Question(id="q11b", number="11(b)", text="State two factors that affect the rate of transpiration.", marks=3, page=3),
    ]
    answers = [
        Answer(answer_id="ans_1", question_number="2", text="Blood enters the right atrium, moves to the right ventricle, then to the lungs. Oxygenated blood returns to the left atrium and is pumped from the left ventricle to the body.", page=1, regions=[Region(page=1, x=.12, y=.16, width=.75, height=.2)]),
        Answer(answer_id="ans_2", question_number="1", text="Photosynthesis is when green plants use light energy to convert carbon dioxide and water into glucose and oxygen.", page=1, regions=[Region(page=1, x=.1, y=.43, width=.78, height=.15)]),
        Answer(answer_id="ans_3", question_number="4", text="The alveolus has a large surface area, a thin wall and a rich blood supply. This gives a short diffusion distance for gases.", page=2, regions=[Region(page=2, x=.11, y=.22, width=.76, height=.14)]),
        Answer(answer_id="ans_4", question_number="11(a)", text="Transpiration is the loss of water vapour from the leaves of a plant, mainly through the stomata.", page=3, regions=[Region(page=3, x=.1, y=.17, width=.77, height=.13)]),
        Answer(answer_id="ans_5", question_number=None, text="The kidney filters the blood in the nephron and useful substances are reabsorbed.", page=3, regions=[Region(page=3, x=.12, y=.57, width=.72, height=.12)]),
    ]
    pairs = [("q1", "ans_2", .98), ("q2", "ans_1", .96), ("q4", "ans_3", .94), ("q11a", "ans_4", .99)]
    mappings = [Mapping(questionId=q.id, answerId=next((a for a in answers if a.answer_id == answer_id), None).answer_id if answer_id else None, confidence=confidence, status="matched") for q, answer_id, confidence in pairs for q in [next(question for question in questions if question.id == q)]]
    mappings += [Mapping(questionId=q.id, confidence=0, status="unanswered") for q in questions if q.id not in {item.questionId for item in mappings}]
    feedback = {"q1": "Clear explanation with the key reactants, product and role of chlorophyll.", "q2": "The route is accurate. Add the valves and the pulmonary artery for full marks.", "q4": "Good use of surface area, thin walls and blood supply.", "q11a": "Accurate definition with the main route of water loss."}
    grades = [Grade(questionId=q.id, score=4 if q.id in {"q1", "q4", "q2"} else 2 if q.id == "q11a" else 0, maxScore=q.marks, correctness="Correct" if q.id in {"q1", "q4", "q11a"} else "Mostly correct" if q.id == "q2" else "Not answered", feedback=feedback.get(q.id, "No answer region was detected for this question.")) for q in questions]
    return Assessment(questions=questions, answers=answers, mappings=mappings, grades=grades, pages=[], summary=Summary(earned=18, total=26, answered=4, questionCount=7), mode="demo")
