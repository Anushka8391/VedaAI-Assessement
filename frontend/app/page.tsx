"use client";

import Image from "next/image";
import { ChangeEvent, DragEvent, useState } from "react";

type UploadKind = "question" | "answer";
type Region = { page: number; x: number; y: number; width: number; height: number };
type Question = { id: string; number: string; text: string; marks: number; page?: number };
type Answer = { answer_id: string; question_number: string | null; text: string; page: number; regions: Region[] };
type Mapping = { questionId: string; answerId: string | null; status: "matched" | "unanswered" | "unmatched_answer" | "uncertain"; score?: number; maxScore?: number; confidence?: number; correctness?: string; feedback?: string };
type Grade = { questionId: string; score: number | null; maxScore: number | null; correctness: string; feedback: string };
type AssessmentResponse = { questions: Question[]; answers: Answer[]; mappings: Mapping[]; grades: Grade[]; pages: string[]; summary: { earned: number; total: number; answered: number; questionCount: number }; mode?: "demo" | "gemini" };

const fallbackAssessment: AssessmentResponse = {
  questions: [
    { id: "q1", number: "1", text: "Explain the process of photosynthesis.", marks: 4, page: 1 },
    { id: "q2", number: "2", text: "Describe the flow of blood through the human heart.", marks: 5, page: 1 },
    { id: "q3", number: "3", text: "What is the function of chloroplasts?", marks: 3, page: 1 },
    { id: "q4", number: "4", text: "Explain how an alveolus is adapted for gaseous exchange.", marks: 4, page: 2 },
    { id: "q5", number: "5", text: "Describe the main stages of digestion in humans.", marks: 5, page: 2 },
    { id: "q11a", number: "11(a)", text: "Define transpiration.", marks: 2, page: 3 },
    { id: "q11b", number: "11(b)", text: "State two factors that affect the rate of transpiration.", marks: 3, page: 3 },
  ],
  answers: [
    { answer_id: "ans_1", question_number: "2", text: "Blood enters the right atrium, moves to the right ventricle, then to the lungs. Oxygenated blood returns to the left atrium and is pumped from the left ventricle to the body.", page: 1, regions: [{ page: 1, x: 0.12, y: 0.16, width: 0.75, height: 0.2 }] },
    { answer_id: "ans_2", question_number: "1", text: "Photosynthesis is when green plants use light energy to convert carbon dioxide and water into glucose and oxygen.", page: 1, regions: [{ page: 1, x: 0.1, y: 0.43, width: 0.78, height: 0.15 }] },
    { answer_id: "ans_3", question_number: "4", text: "The alveolus has a large surface area, a thin wall and a rich blood supply. This gives a short diffusion distance for gases.", page: 2, regions: [{ page: 2, x: 0.11, y: 0.22, width: 0.76, height: 0.14 }] },
    { answer_id: "ans_4", question_number: "11(a)", text: "Transpiration is the loss of water vapour from the leaves of a plant, mainly through the stomata.", page: 3, regions: [{ page: 3, x: 0.1, y: 0.17, width: 0.77, height: 0.13 }] },
    { answer_id: "ans_5", question_number: null, text: "The kidney filters the blood in the nephron and useful substances are reabsorbed.", page: 3, regions: [{ page: 3, x: 0.12, y: 0.57, width: 0.72, height: 0.12 }] },
  ],
  mappings: [
    { questionId: "q1", answerId: "ans_2", status: "matched", score: 4, maxScore: 4, correctness: "Correct", feedback: "Clear explanation with the key reactants, product and role of chlorophyll." },
    { questionId: "q2", answerId: "ans_1", status: "matched", score: 4, maxScore: 5, correctness: "Mostly correct", feedback: "The route is accurate. Add the valves and the pulmonary artery for full marks." },
    { questionId: "q3", answerId: null, status: "unanswered", score: 0, maxScore: 3, correctness: "Not answered", feedback: "No answer region was detected for this question." },
    { questionId: "q4", answerId: "ans_3", status: "matched", score: 4, maxScore: 4, correctness: "Correct", feedback: "Good use of surface area, thin walls and blood supply." },
    { questionId: "q5", answerId: null, status: "unanswered", score: 0, maxScore: 5, correctness: "Not answered", feedback: "No answer region was detected for this question." },
    { questionId: "q11a", answerId: "ans_4", status: "matched", score: 2, maxScore: 2, correctness: "Correct", feedback: "Accurate definition with the main route of water loss." },
    { questionId: "q11b", answerId: null, status: "unanswered", score: 0, maxScore: 3, correctness: "Not answered", feedback: "No answer region was detected for this question." },
  ],
  grades: [
    { questionId: "q1", score: 4, maxScore: 4, correctness: "Correct", feedback: "Clear explanation with the key reactants, product and role of chlorophyll." },
    { questionId: "q2", score: 4, maxScore: 5, correctness: "Mostly correct", feedback: "The route is accurate. Add the valves and the pulmonary artery for full marks." },
    { questionId: "q3", score: 0, maxScore: 3, correctness: "Not answered", feedback: "No answer region was detected for this question." },
    { questionId: "q4", score: 4, maxScore: 4, correctness: "Correct", feedback: "Good use of surface area, thin walls and blood supply." },
    { questionId: "q5", score: 0, maxScore: 5, correctness: "Not answered", feedback: "No answer region was detected for this question." },
    { questionId: "q11a", score: 2, maxScore: 2, correctness: "Correct", feedback: "Accurate definition with the main route of water loss." },
    { questionId: "q11b", score: 0, maxScore: 3, correctness: "Not answered", feedback: "No answer region was detected for this question." },
  ],
  pages: [],
  summary: { earned: 18, total: 26, answered: 4, questionCount: 7 },
  mode: "demo",
};

function size(bytes: number) { return `${(bytes / 1024 / 1024).toFixed(1)} MB`; }

export default function Home() {
  const [questionFile, setQuestionFile] = useState<File | null>(null);
  const [answerFile, setAnswerFile] = useState<File | null>(null);
  const [screen, setScreen] = useState<"upload" | "processing" | "results">("upload");
  const [selected, setSelected] = useState("");
  const [page, setPage] = useState(1);
  const [error, setError] = useState("");
  const [assessment, setAssessment] = useState<AssessmentResponse | null>(null);

  const activeAssessment = assessment ?? fallbackAssessment;
  const selectedQuestion = activeAssessment.questions.find((item) => item.id === selected) ?? activeAssessment.questions[0];
  const selectedMapping = activeAssessment.mappings.find((item) => item.questionId === selectedQuestion?.id) ?? {
    questionId: selectedQuestion?.id ?? "",
    answerId: null,
    status: "unanswered",
    score: 0,
    maxScore: selectedQuestion?.marks ?? 0,
    correctness: "Not answered",
    feedback: "No answer data was returned for this question.",
  };
  const selectedAnswer = activeAssessment.answers.find((item) => item.answer_id === selectedMapping.answerId);

  function choose(kind: UploadKind, file?: File) {
    if (!file) return;
    if (!(file.type === "application/pdf" || file.type === "image/png" || file.type === "image/jpeg") || file.size > 25 * 1024 * 1024) {
      setError("Use a PDF, PNG or JPG under 25 MB.");
      return;
    }
    setError("");
    if (kind === "question") setQuestionFile(file); else setAnswerFile(file);
  }

  function drop(kind: UploadKind, event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    choose(kind, event.dataTransfer.files[0]);
  }

  async function start() {
    setError("");
    if (!questionFile || !answerFile) {
      setError("Add both the question paper and answer sheet before starting the mapping.");
      return;
    }

    setScreen("processing");

    try {
      const body = new FormData();
      body.append("question_paper", questionFile);
      body.append("answer_sheet", answerFile);

      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/process`, { method: "POST", body });
      const payload = await response.json();

      if (!response.ok || !payload || !Array.isArray(payload.questions) || !Array.isArray(payload.answers)) {
        throw new Error(payload?.detail || "The backend could not generate a valid assessment result.");
      }

      const nextAssessment = payload as AssessmentResponse;
      setAssessment(nextAssessment);
      setSelected(nextAssessment.questions[0]?.id ?? "");
      setPage(1);
      setError("");
      setScreen("results");
      return;
    } catch (err) {
      setAssessment(null);
      setError(err instanceof Error ? err.message : "The upload failed. Please try again.");
      setScreen("upload");
      return;
    }
  }

  function selectQuestion(id: string) {
    setSelected(id);
    const match = activeAssessment.answers.find((item) => item.answer_id === activeAssessment.mappings.find((mapping) => mapping.questionId === id)?.answerId);
    if (match) setPage(match.page);
  }

  function reset() {
    setScreen("upload");
    setQuestionFile(null);
    setAnswerFile(null);
    setAssessment(null);
    setSelected("");
    setPage(1);
    setError("");
  }

  if (screen === "processing") {
    return <Shell><div className="processing"><div className="processing-orbit">✦</div><span className="eyebrow">PLEASE WAIT</span><h1>Extracting<span>...</span></h1><p>This may take a while. We&apos;re reading every detail<br />of the paper and matching it to the right answer.</p><div className="progress-line"><i /></div><small>Analysing handwritten responses</small></div></Shell>;
  }

  if (screen === "results") {
    return (
      <Results
        assessment={activeAssessment}
        selected={selectedQuestion?.id ?? activeAssessment.questions[0]?.id ?? ""}
        select={selectQuestion}
        page={page}
        setPage={setPage}
        selectedAnswer={selectedAnswer}
        mapping={selectedMapping}
        reset={reset}
      />
    );
  }

  return <Shell><header className="topbar"><span className="crumb">Home / New assessment</span><button className="help-button">? <span>Help center</span></button></header><section className="upload-wrap"><div className="eyebrow">NEW ASSESSMENT <span>•</span> 01</div><h1>Upload question paper<br /><em>&amp; answer sheets</em></h1><p className="lead">Turn handwritten work into clear, actionable insight for every student.</p><div className="teacher-art" aria-hidden="true"><div className="sun" /><div className="person"><div className="head" /><div className="body" /></div><div className="paper">Aa<br /><small>∿ ∿ ∿</small></div></div><div className="upload-grid"><UploadCard kind="question" file={questionFile} choose={choose} drop={drop} remove={() => setQuestionFile(null)} /><UploadCard kind="answer" file={answerFile} choose={choose} drop={drop} remove={() => setAnswerFile(null)} /></div>{error && <p className="error-message">{error}</p>}<div className="upload-footer"><span>PDF, PNG or JPG <b>·</b> Max 25 MB each</span><button className="primary-button" disabled={!questionFile || !answerFile} onClick={start}>Start mapping <span>→</span></button></div><p className="demo-link">Powered by Gemini <span>·</span> Demo mode available</p></section></Shell>;
}

function Shell({ children, active = "Home" }: { children: React.ReactNode; active?: string }) { return <div className="app-shell"><aside className="sidebar"><div className="brand"><b>v</b> Veda<span>AI</span></div><div className="toolkit">✦ <small>AI Teacher&apos;s Toolkit</small></div><nav>{["Home", "My Classroom", "Assignments", "Exams", "My Library"].map((item) => <button className={active === item ? "nav-item active" : "nav-item"} key={item}>{item === "Home" ? "⌂" : "▣"}<span>{item}</span></button>)}</nav><div className="profile"><div className="avatar">AC</div><div><strong>Alex Carter</strong><small>Biology teacher</small></div><button>···</button></div></aside><main className="main-content">{children}</main></div>; }

function UploadCard({ kind, file, choose, drop, remove }: { kind: UploadKind; file: File | null; choose: (kind: UploadKind, file?: File) => void; drop: (kind: UploadKind, event: DragEvent<HTMLDivElement>) => void; remove: () => void }) { const question = kind === "question"; return <div className={file ? "upload-card selected" : "upload-card"} onDragOver={(event) => event.preventDefault()} onDrop={(event) => drop(kind, event)}><div className={question ? "file-icon coral" : "file-icon green"}>{question ? "▤" : "✎"}</div><div><h2>Upload {question ? "question paper" : "answer sheet"}</h2>{file ? <div className="file-detail"><strong>{file.name}</strong><span>{file.type.split("/").pop()?.toUpperCase()} · {size(file.size)}</span></div> : <p>Drag &amp; drop or <label htmlFor={`${kind}-file`}>browse files</label><input id={`${kind}-file`} type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={(event: ChangeEvent<HTMLInputElement>) => choose(kind, event.target.files?.[0])} /></p>}</div>{file && <button className="remove-button" onClick={remove} aria-label="Remove uploaded file">×</button>}</div>; }

function Results({ assessment, selected, select, page, setPage, selectedAnswer, mapping, reset }: { assessment: AssessmentResponse; selected: string; select: (id: string) => void; page: number; setPage: (page: number) => void; selectedAnswer?: Answer; mapping: Mapping; reset: () => void }) {
  const question = assessment.questions.find((item) => item.id === selected) ?? assessment.questions[0];
  const pageImage = assessment.pages[page - 1];
  const totalAnswered = assessment.summary?.answered ?? 0;
  const scorePercent = assessment.summary.total ? Math.round((assessment.summary.earned / assessment.summary.total) * 100) : 0;

  return <Shell active="Assignments"><header className="results-header"><div><div className="eyebrow">ASSESSMENT REVIEW <span>•</span> BIOLOGY 101</div><h1>{question?.text ? "Assessment review" : "Cell biology & human systems"}</h1><p>Handwritten assessment · {assessment.mode === "demo" ? "Demo mode" : "AI processed"}</p></div><button className="outline-button" onClick={reset}>＋ New assessment</button></header><div className="mobile-tabs"><button className="active">Questions <b>{assessment.questions.length}</b></button><button>Answer sheet</button></div><section className="results-grid"><div className="question-panel"><div className="panel-heading"><div><span className="section-label">QUESTIONS</span><strong>{totalAnswered} of {assessment.summary.questionCount} answered</strong></div><span className="filter">All ▾</span></div>{assessment.questions.map((item) => { const itemMapping = assessment.mappings.find((value) => value.questionId === item.id) ?? { questionId: item.id, answerId: null, status: "unanswered", score: 0, maxScore: item.marks, correctness: "Not answered", feedback: "No answer was returned." }; return <button className={item.id === selected ? "question-card selected" : "question-card"} key={item.id} onClick={() => select(item.id)}><span className="question-number">{item.number}</span><span className="question-copy"><strong>{item.text}</strong><small>{itemMapping.correctness ?? "Not answered"}</small></span><span className={itemMapping.status === "unanswered" ? "score muted" : "score"}>{itemMapping.score ?? 0}<small>/{itemMapping.maxScore ?? item.marks}</small></span></button>; })}<div className="unmatched-note">＋ <span><strong>1 unmatched answer</strong><small>Review answers without a question number</small></span></div></div><div className="viewer-panel"><div className="viewer-top"><div><span className="section-label">ANSWER SHEET</span><strong>{question?.number ?? "Question"} highlighted</strong></div><div className="viewer-actions"><button aria-label="Zoom out">−</button><span>82%</span><button aria-label="Zoom in">＋</button><button aria-label="More options">···</button></div></div><div className="document-stage"><div className="document-page">{pageImage ? <Image src={pageImage} alt="Answer sheet preview" width={1200} height={1600} unoptimized style={{ width: "100%", height: "100%", objectFit: "contain", borderRadius: 8 }} /> : <><div className="paper-heading">BIOLOGY 101 <span>ANSWER SHEET</span></div><div className="student-line">Student response booklet <span>Page {page}</span></div>{Array.from({ length: 10 }, (_, index) => <div className="ink-line" key={index}><span>{index === 1 && page === 1 ? "Blood enters the right atrium and moves to the right ventricle..." : index === 4 && page === 1 ? "Photosynthesis uses light energy to make glucose." : ""}</span></div>)}</>}{selectedAnswer?.regions.filter((region) => region.page === page).map((region) => <div className="answer-highlight" key={`${region.x}-${region.y}`} style={{ left: `${region.x * 100}%`, top: `${region.y * 100}%`, width: `${region.width * 100}%`, height: `${region.height * 100}%` }}><span>Selected answer</span></div>)}</div></div><div className="viewer-bottom"><button disabled={page <= 1} onClick={() => setPage(page - 1)}>←</button><span>Page <strong>{page}</strong> of {Math.max(1, assessment.pages.length || 3)}</span><button disabled={page >= Math.max(1, assessment.pages.length || 3)} onClick={() => setPage(page + 1)}>→</button></div></div><aside className="feedback-panel"><div className="score-ring"><strong>{assessment.summary.earned}</strong><span>/ {assessment.summary.total}</span></div><span className="section-label">AI EVALUATION</span><h2>{mapping.correctness ?? "Not answered"}</h2><p>Overall score · {scorePercent}%</p><div className="feedback-divider" /><span className="section-label">FEEDBACK FOR {question?.number ?? "Question"}</span><p className="feedback-copy">{mapping.feedback ?? "No answer feedback available."}</p>{selectedAnswer && <div className="detected-answer"><span>Detected answer</span><p>{selectedAnswer.text}</p></div>}</aside></section></Shell>; }
