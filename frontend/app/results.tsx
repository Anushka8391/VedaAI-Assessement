import Image from "next/image";
import { useState } from "react";

import type { Assessment } from "./types";

export function Results({ assessment, reset }: { assessment: Assessment; reset: () => void }) {
  const [selected, setSelected] = useState(assessment.questions[0]?.id ?? "");
  const [page, setPage] = useState(1);

  const { questions, answers, mappings, grades, pages, summary, unmatchedAnswerIds } = assessment;
  const isDemo = assessment.mode === "demo";
  const question = questions.find((item) => item.id === selected);
  const grade = grades.find((item) => item.questionId === selected);
  const mapping = mappings.find((item) => item.questionId === selected);
  const answer = answers.find((item) => item.answer_id === mapping?.answerId);
  const percent = summary.total ? Math.round((summary.earned / summary.total) * 100) : null;
  const pageImage = pages[page - 1];

  function select(id: string) {
    setSelected(id);
    const answerId = mappings.find((item) => item.questionId === id)?.answerId;
    const match = answers.find((item) => item.answer_id === answerId);
    if (match) setPage(match.page);
  }

  return (
    <>
      {isDemo && (
        <div className="demo-banner" role="status">
          <strong>SAMPLE DATA.</strong> This is a fixed example, not a result from any file you uploaded.
        </div>
      )}
      <header className="results-header">
        <div>
          <div className="eyebrow">{isDemo ? "SAMPLE ASSESSMENT" : "ASSESSMENT REVIEW"}</div>
          <h1>Assessment review</h1>
          <p>{isDemo ? "Example marks and feedback" : "Marks and feedback are AI suggestions. Check them before using them."}</p>
        </div>
        <button className="outline-button" onClick={reset}>＋ New assessment</button>
      </header>

      <section className="results-grid">
        <div className="question-panel">
          <div className="panel-heading">
            <div>
              <span className="section-label">QUESTIONS</span>
              <strong>{summary.answered} of {summary.questionCount} answered</strong>
            </div>
          </div>
          {questions.map((item) => {
            const itemGrade = grades.find((value) => value.questionId === item.id);
            const itemMapping = mappings.find((value) => value.questionId === item.id);
            return (
              <button className={item.id === selected ? "question-card selected" : "question-card"} key={item.id} onClick={() => select(item.id)}>
                <span className="question-number">{item.number}</span>
                <span className="question-copy">
                  <strong>{item.text}</strong>
                  <small>{itemGrade?.correctness}{itemMapping?.status === "uncertain" ? " · check this match" : ""}</small>
                </span>
                <span className="score">{itemGrade?.score ?? "–"}<small>/{item.marks ?? "–"}</small></span>
              </button>
            );
          })}
          {unmatchedAnswerIds.length > 0 && (
            <div className="unmatched-note">
              <div>
                <strong>Answers not matched to a question ({unmatchedAnswerIds.length})</strong>
                {answers.filter((item) => unmatchedAnswerIds.includes(item.answer_id)).map((item) => (
                  <small key={item.answer_id}>Page {item.page}: {item.text}</small>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="viewer-panel">
          <div className="viewer-top">
            <div>
              <span className="section-label">ANSWER SHEET</span>
              <strong>Question {question?.number}</strong>
            </div>
          </div>
          <div className="document-stage">
            {pageImage ? (
              <div className="document-page">
                <Image src={pageImage} alt={`Answer sheet page ${page}`} width={1200} height={1600} unoptimized />
                {answer?.regions.filter((region) => region.page === page).map((region, index) => (
                  <div className="answer-highlight" key={index} style={{ left: `${region.x * 100}%`, top: `${region.y * 100}%`, width: `${region.width * 100}%`, height: `${region.height * 100}%` }}>
                    <span>Selected answer</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="no-page">{isDemo ? "The sample has no page images." : "No page image available."}</p>
            )}
          </div>
          {pages.length > 0 && (
            <div className="viewer-bottom">
              <button aria-label="Previous page" disabled={page <= 1} onClick={() => setPage(page - 1)}>←</button>
              <span>Page <strong>{page}</strong> of {pages.length}</span>
              <button aria-label="Next page" disabled={page >= pages.length} onClick={() => setPage(page + 1)}>→</button>
            </div>
          )}
        </div>

        <aside className="feedback-panel">
          <span className="section-label">TOTAL</span>
          <p className="total">{summary.earned} <small>/ {summary.total}</small></p>
          <p>
            {percent === null ? "No marks could be graded" : `${percent}% of graded marks`}
            {summary.ungraded > 0 ? ` · ${summary.ungraded} question(s) not graded` : ""}
          </p>
          <div className="feedback-divider" />
          <span className="section-label">FEEDBACK FOR {question?.number}</span>
          <h2>{grade?.correctness}</h2>
          <p className="feedback-copy">{grade?.feedback}</p>
          {answer && (
            <div className="detected-answer">
              <span>{isDemo ? "Sample answer" : "Text read by AI"}</span>
              <p>{answer.text}</p>
            </div>
          )}
        </aside>
      </section>
    </>
  );
}
