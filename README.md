# VedaAI – AI-Powered Assessment Platform

VedaAI is an AI-powered assessment platform designed for educational institutions and teachers to simplify the evaluation of student answer sheets.

The application provides a workflow to upload question papers and student answer sheets and process them to generate structured assessment insights.

## 🚀 Live Demo

https://veda-ai-assessment.vercel.app

## 📦 GitHub Repository

https://github.com/Anushka8391/VedaAI-Assessment

## ✨ Key Features

- Upload question papers
- Upload student answer sheets
- AI-assisted document processing
- Assessment and evaluation workflow
- Structured assessment results
- Teacher-oriented dashboard
- Clean and responsive user interface
- Frontend and backend maintained in a single monorepository

## 🛠️ Tech Stack

### Frontend
- Next.js
- React
- TypeScript
- Tailwind CSS

### Backend
- Python
- FastAPI
- REST APIs

### AI / Processing
- Google Gemini API
- Document processing and assessment services

### Development Tools
- Git & GitHub
- Vercel

## 📁 Project Structure

```text
VedaAI-Assessment/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   └── assessment.py
│   │   ├── routes/
│   │   │   └── process.py
│   │   ├── services/
│   │   │   ├── demo_data.py
│   │   │   ├── document_processing.py
│   │   │   └── gemini_service.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── app/
│   ├── public/
│   ├── package.json
│   ├── next.config.ts
│   └── tsconfig.json
│
├── .gitignore
└── README.md

⚙️ Local Setup
1. Clone the repository
git clone https://github.com/Anushka8391/VedaAI-Assessment.git
cd VedaAI-Assessment
2. Backend Setup
cd backend

python -m venv venv
Windows
venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Create a .env file using .env.example and add the required API configuration.

Start the FastAPI server:

uvicorn app.main:app --reload

The backend will run locally on:

http://localhost:8000
3. Frontend Setup

Open another terminal:

cd frontend
npm install
npm run dev

The frontend will run locally on:

http://localhost:3000
🔐 Environment Variables

Create the required environment files locally using the provided example files.

Do not commit API keys, secrets, or other sensitive credentials to GitHub.

Example:

backend/.env
frontend/.env.local

Refer to the respective .env.example files for the required configuration.

🧑‍🏫 Basic Workflow
Open the VedaAI application.
Navigate to the assessment workflow.
Upload the question paper.
Upload the corresponding answer sheet.
Start the assessment/processing workflow.
Review the generated assessment information.
🌐 Deployment

The frontend application is deployed using Vercel.

Live application:

https://veda-ai-assessment.vercel.app

The project follows a monorepo structure, with both the frontend and backend maintained inside the same GitHub repository.

🎯 Project Objective

The objective of VedaAI is to reduce the manual effort involved in evaluating student answer sheets by providing an AI-assisted workflow for document processing and assessment.

👩‍💻 Author

Anushka Singh

GitHub:
https://github.com/Anushka8391/VedaAI-Assessement


### Now do only these 3 steps

1. **Save** this as the root:
   `VedaAI-Assessment/README.md`
2. Run:
   ```bash
   git add README.md
   git commit -m "Add project README"
   git push
