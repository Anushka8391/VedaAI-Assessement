"use client";

import { ChangeEvent, DragEvent, useState } from "react";

import { Results } from "./results";
import type { Assessment } from "./types";

type UploadKind = "question" | "answer";

// In production the backend is served from the same site under /svc (see vercel.json).
const API_URL = process.env.NEXT_PUBLIC_API_URL || (process.env.NODE_ENV === "production" ? "/svc" : "http://localhost:8000");
// Keep in step with MAX_FILE_BYTES on the server, which is the check that counts.
const MAX_FILE_BYTES = 10 * 1024 * 1024;
const ACCEPTED_TYPES = ["application/pdf", "image/png", "image/jpeg"];

export default function Home() {
  const [questionFile, setQuestionFile] = useState<File | null>(null);
  const [answerFile, setAnswerFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [assessment, setAssessment] = useState<Assessment | null>(null);

  function choose(kind: UploadKind, file?: File) {
    if (!file) return;
    if (!ACCEPTED_TYPES.includes(file.type) || file.size > MAX_FILE_BYTES) {
      setError("Use a PDF, PNG or JPG of at most 10 MB.");
      return;
    }
    setError("");
    if (kind === "question") setQuestionFile(file);
    else setAnswerFile(file);
  }

  async function load(path: string, init?: RequestInit) {
    setError("");
    setBusy(true);
    try {
      const response = await fetch(`${API_URL}${path}`, init);
      const payload = await response.json().catch(() => null);
      if (!response.ok || !Array.isArray(payload?.questions)) {
        throw new Error(typeof payload?.detail === "string" ? payload.detail : "The server could not complete the request.");
      }
      setAssessment(payload as Assessment);
    } catch (err) {
      // fetch throws a TypeError when the server cannot be reached.
      setError(err instanceof TypeError ? "Could not reach the server." : (err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function start() {
    if (!questionFile || !answerFile) return;
    const body = new FormData();
    body.append("question_paper", questionFile);
    body.append("answer_sheet", answerFile);
    load("/api/process", { method: "POST", body });
  }

  function reset() {
    setAssessment(null);
    setQuestionFile(null);
    setAnswerFile(null);
    setError("");
  }

  if (busy) {
    return (
      <Shell>
        <div className="processing">
          <div className="processing-orbit">✦</div>
          <span className="eyebrow">PLEASE WAIT</span>
          <h1>Working<span>...</span></h1>
          <p>Reading both documents can take a minute or two.</p>
          <div className="progress-line"><i /></div>
        </div>
      </Shell>
    );
  }

  if (assessment) {
    return (
      <Shell>
        <Results assessment={assessment} reset={reset} />
      </Shell>
    );
  }

  return (
    <Shell>
      <section className="upload-wrap">
        <div className="eyebrow">NEW ASSESSMENT</div>
        <h1>Upload question paper<br /><em>&amp; answer sheet</em></h1>
        <p className="lead">Match handwritten answers to questions and get suggested marks for a teacher to review.</p>
        <div className="teacher-art" aria-hidden="true">
          <div className="sun" />
          <div className="person"><div className="head" /><div className="body" /></div>
          <div className="paper">Aa<br /><small>∿ ∿ ∿</small></div>
        </div>
        <div className="upload-grid">
          <UploadCard kind="question" file={questionFile} choose={choose} remove={() => setQuestionFile(null)} />
          <UploadCard kind="answer" file={answerFile} choose={choose} remove={() => setAnswerFile(null)} />
        </div>
        {error && <p className="error-message" role="alert">{error}</p>}
        <div className="upload-footer">
          <span>PDF, PNG or JPG <b>·</b> Max 10 MB and 20 pages each</span>
          <button className="primary-button" disabled={!questionFile || !answerFile} onClick={start}>Start mapping <span>→</span></button>
        </div>
        <p className="demo-link">
          Files are sent to Google Gemini for processing.
          <button onClick={() => load("/api/demo")}>View a sample result (not your files)</button>
        </p>
      </section>
    </Shell>
  );
}

function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="app-shell">
      <div className="brand"><b>v</b> Veda<span>AI</span></div>
      <main className="main-content">{children}</main>
    </div>
  );
}

function UploadCard({ kind, file, choose, remove }: { kind: UploadKind; file: File | null; choose: (kind: UploadKind, file?: File) => void; remove: () => void }) {
  const isQuestion = kind === "question";

  function drop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    choose(kind, event.dataTransfer.files[0]);
  }

  return (
    <div className={file ? "upload-card selected" : "upload-card"} onDragOver={(event) => event.preventDefault()} onDrop={drop}>
      <div className={isQuestion ? "file-icon coral" : "file-icon green"}>{isQuestion ? "▤" : "✎"}</div>
      <div>
        <h2>Upload {isQuestion ? "question paper" : "answer sheet"}</h2>
        {file ? (
          <div className="file-detail">
            <strong>{file.name}</strong>
            <span>{file.type.split("/").pop()?.toUpperCase()} · {(file.size / 1024 / 1024).toFixed(1)} MB</span>
          </div>
        ) : (
          <p>
            Drag &amp; drop or <label htmlFor={`${kind}-file`}>browse files</label>
            <input id={`${kind}-file`} type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={(event: ChangeEvent<HTMLInputElement>) => choose(kind, event.target.files?.[0])} />
          </p>
        )}
      </div>
      {file && <button className="remove-button" onClick={remove} aria-label="Remove uploaded file">×</button>}
    </div>
  );
}
