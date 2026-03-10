# Hackathon Plan: Resume Skill Gap Analyzer

## 1. Market Research
*   **Existing solutions**: ATS (Applicant Tracking Systems) used by HR, consumer platforms like Jobscan or Resume Worded.
*   **Gaps or unmet needs**: Most tools are geared towards recruiters or are locked behind expensive paywalls for job seekers. They often lack a clear, visually intuitive, and actionable learning trajectory (e.g., "Take this specific free Coursera course to fill this exact gap").
*   **Target audience and their pain points**:
    *   Job seekers (esp. students, freshers, career changers) who struggle to understand why their resumes are rejected.
    *   Pain points: Guesswork in resume tailoring, lack of structured feedback, feeling overwhelmed by complex job descriptions.
*   **Trends, technologies, or stats**:
    *   Rise of AI-powered ATS systems (employers use AI, so candidates need tools to counter and adapt).
    *   Global (and especially Indian) tech hiring is highly competitive; exact skills matching is critical. Use of NLP (spaCy, Transformers) for resume parsing is trending.

## 2. Execution Plan (24-48 Hours Sprint)
*   **0-4 Hours (Ideation & Design)**:
    *   Finalize features for MVP.
    *   Identify datasets (e.g., Kaggle resume datasets, sample job descriptions).
    *   Create Figma wireframes for the UI (upload resume, paste job description, show results).
*   **4-16 Hours (Backend & AI Core - Python)**:
    *   Set up local Database (SQLite).
    *   Develop Resume Parser (extract text from PDF/DOCX using `PyPDF2` or `pdfminer`).
    *   Implement NLP logic (extract skills from Resume and JD using `spaCy` or keyword matching).
    *   Develop matching algorithm (calculate skill gap, similarity score).
*   **16-28 Hours (Frontend & API Integration)**:
    *   Develop modern frontend (React/Vite or Vanilla JS+CSS).
    *   Connect Frontend to Python (FastAPI/Flask) backend APIs.
    *   Build visual representations (e.g., Radar charts, progress bars for match %).
*   **28-36 Hours (Refinement & "Wow" Factor)**:
    *   Add course recommendation logic (map missing skills to dummy course links).
    *   UI polish (animations, loading states, smooth error handling).
*   **36-40 Hours (Testing & Bug Fixing)**:
    *   Test with different resume formats and complex job descriptions.
    *   Ensure the local database saves processing history properly.
*   **40-48 Hours (Pitch & Demo Prep)**:
    *   Record a smooth demo video (in case live demo fails).
    *   Prepare the pitch deck.
    *   Rehearse the presentation.

*   **Roles for Efficiency**:
    *   *Frontend Dev*: UI/UX, API integration, data visualization.
    *   *Backend/AI Dev*: Parser, NLP matching logic, database, API endpoints.
    *   *Presenter/Product*: Pitch deck creation, dataset gathering, QA testing, storytelling.

## 3. Minimum Viable Product (MVP)
Focus strictly on these features to ensure completion:
1.  **Drop Zone**: Upload a resume (PDF).
2.  **Input Area**: Paste a Job Description text.
3.  **Analysis Engine**: Extract skills from both inputs.
4.  **Results Dashboard**:
    *   Match Percentage (e.g., 75%).
    *   Matched Skills (Found in both).
    *   Missing Skills (In JD, missing in Resume).
5.  **Recommendations**: Actionable next steps (e.g., "Learn React: [Link]").

## 4. Unique Selling Proposition (USP)
*   **Visual Skill Gaps**: Interactive charts instead of boring text lists.
*   **Actionable Remediation**: Not just "what's missing", but "how to get it" (course suggestions).
*   **Privacy First**: Local database processing means resumes aren't sent to random cloud APIs (builds user trust).

## 5. Execution Perspectives (Tech Stacks)

*   **Tech Stack Option 1: Preferred (Professional, Fast, AI-Ready)**
    *   *Frontend*: React.js (Vite) + Tailwind CSS + Recharts (for visuals).
    *   *Backend*: Python with FastAPI (super fast, modern, automatic Swagger docs).
    *   *AI/ML*: `spaCy` for Named Entity Recognition (NER) to extract skills, `scikit-learn` for TF-IDF/cosine similarity.
    *   *Database*: SQLite (Local, zero setup) with SQLAlchemy ORM.

*   **Tech Stack Option 2: Alternative (Rapid Prototyping)**
    *   *Frontend & Backend*: Streamlit (Pure Python).
    *   *AI/ML*: `KeyBERT` or `YAKE` for quick keyword extraction.
    *   *Database*: Local CSV or TinyDB.
    *   *Pros*: Build the whole thing in half the time. *Cons*: Less "professional" custom UI.

*   **Tech Stack Option 3: Scale & Innovation**
    *   *Frontend*: Next.js.
    *   *Backend*: Django + Django REST Framework.
    *   *AI/ML*: HuggingFace Transformers (Sentence-BERT for semantic similarity).
    *   *Database*: Local PostgreSQL (via Docker).

## 6. Pitch Deck Outline
*   **Slide 1: Problem Statement**: Millions apply, few get interviewed. Contextualize the ATS black box.
*   **Slide 2: Market Insights**: 75% of resumes are rejected by ATS before a human sees them.
*   **Slide 3: Solution Overview**: "Resume Skill Gap Analyzer - Empowering candidates with AI insights."
*   **Slide 4: MVP Details**: Upload -> Parse -> Match -> Learn. (Show a snapshot of the UI here).
*   **Slide 5: USP**: Local privacy, actionable course links, transparent scoring.
*   **Slide 6: Technology Stack**: React + FastAPI + spaCy + SQLite.
*   **Slide 7: Future Roadmap**: Browser extension to auto-analyze LinkedIn jobs, cover letter generation.
*   **Slide 8: Team & Roles**: Introduction to the builders.

## 7. Tips for Beginners to Win
*   **Prioritize the Demo Presentation**: Judges remember what they see. A working, beautiful UI with hardcoded fallback data often beats a complex AI backend with a broken UI. **Never let your demo crash.**
*   **Focus on Impactful Storytelling**: Start the pitch with a relatable story. "Meet Rahul. He applied to 50 jobs..." Connect emotionally before showing the tech.
*   **Keep Solutions Innovative but Realistic**: Don't promise AGI. Deliver a solid parser and a great user experience that solves the immediate problem well.
*   **Nail the Q&A**: Anticipate questions like "How do you handle weird PDF formats?" or "How is this different from Jobscan?" and have practiced answers ready.
