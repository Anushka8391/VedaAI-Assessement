# VedaAI: handwritten assessment review (prototype)

Upload a question paper and one student's answer sheet. Google Gemini reads both, matches handwritten
answers to questions and suggests marks and feedback. A teacher reviews the result on a page that
highlights each answer on the answer sheet.

This is a prototype. Marks are **AI suggestions**, and accuracy has not been measured.

## How it works

1. The FastAPI backend checks both files and renders the answer sheet pages.
2. Gemini gets both files and returns questions, answers with their positions, and one result per
   question, following a fixed JSON schema.
3. The backend validates that output: it drops impossible regions, refuses to reuse an answer, keeps
   scores within the printed marks, and calculates the totals itself.
4. The Next.js frontend shows the result.

If anything fails, you get an error. Sample data is shown only when you click
**View a sample result**, and it is labelled as sample data.

## Running locally

Needs Python 3.12 or newer and Node.js 22 or newer.

Backend:

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env
uvicorn app.main:app --reload  # http://localhost:8000
```

Frontend, in another terminal:

```bash
cd frontend
npm ci
npm run dev                    # http://localhost:3000
```

## Configuration

| Variable | Where | Meaning |
|---|---|---|
| `GEMINI_API_KEY` | `backend/.env` | Needed for real marking. Without it only the sample works |
| `GEMINI_MODEL` | `backend/.env` | Defaults to `gemini-3.8-flash` |
| `FRONTEND_URL` | `backend/.env` | Origin allowed by CORS |
| `NEXT_PUBLIC_API_URL` | `frontend/.env.local` | Backend address, default `http://localhost:8000` |

## Limits

PDF, PNG or JPG, up to 10 MB and 20 pages per file. The type is detected from the file contents.

## Tests

The tests replace the Gemini client with a fake, so they need no key and no network.

```bash
cd backend && pip install -r requirements-dev.txt && pytest && ruff check app tests
cd frontend && npm run lint && npm run build
```

## Known limitations

- No sign-in, database or rate limit. Do not expose it publicly with a paid API key.
- No marking scheme input: the model judges answers from its own knowledge.
- Handwriting recognition and highlight positions can be wrong.
- Uploaded files are sent to Google. Do not upload real student data without permission.
- Hosting platforms may allow smaller requests or responses than the limits above.
