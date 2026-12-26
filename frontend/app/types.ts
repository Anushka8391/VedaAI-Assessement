export type Region = { page: number; x: number; y: number; width: number; height: number };
export type Question = { id: string; number: string; text: string; marks: number | null };
export type Answer = { answer_id: string; question_number: string | null; text: string; page: number; regions: Region[] };
export type Mapping = { questionId: string; answerId: string | null; confidence: number; status: "matched" | "unanswered" | "uncertain" };
export type Grade = { questionId: string; score: number | null; maxScore: number | null; correctness: string; feedback: string };

export type Assessment = {
  questions: Question[];
  answers: Answer[];
  mappings: Mapping[];
  grades: Grade[];
  unmatchedAnswerIds: string[];
  pages: string[];
  summary: { earned: number; total: number; answered: number; questionCount: number; ungraded: number };
  mode: "gemini" | "demo";
};
