"""
main.py  –  FastAPI application entry point
"""
import json
import os
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import init_db, get_db
from models import AnalysisHistory
from nlp_engine import analyze

# ── App setup ──────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Resume Skill Gap Analyzer API",
    description="Powered by Python NLP + FastAPI + SQLite",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # Open for hackathon; lock down in production
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()


# ── Routes ──────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Resume Skill Gap Analyzer API is running!"}


@app.post("/analyze", tags=["Analysis"])
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(""),
    job_title: str = Form(""),
    db: Session = Depends(get_db),
):
    """
    Upload a PDF/DOCX resume and paste a job description.
    Returns skill match score, gap analysis, and course recommendations.
    """
    if not resume.filename:
        raise HTTPException(status_code=400, detail="Resume file is required.")

    allowed_extensions = {"pdf", "docx", "doc", "txt"}
    ext = resume.filename.rsplit(".", 1)[-1].lower() if "." in resume.filename else ""
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '.{ext}'. Please upload PDF, DOCX, or TXT.",
        )

    if not job_description.strip() and not job_title.strip():
        raise HTTPException(status_code=400, detail="Please provide a target role or job description.")

    # Read uploaded file
    resume_bytes = await resume.read()

    # Core analysis
    result = analyze(resume_bytes, resume.filename, job_description, job_title)

    # Persist to SQLite
    history_entry = AnalysisHistory(
        resume_filename=result["resume_filename"],
        job_title=result["job_title"],
        match_score=result["match_score"],
        matched_skills=json.dumps(result["matched_skills"]),
        missing_skills=json.dumps(result["missing_skills"]),
        resume_skills=json.dumps(result["resume_skills"]),
        jd_skills=json.dumps(result["jd_skills"]),
        recommendations=json.dumps(result["recommendations"]),
        additional_suggestions=json.dumps(result.get("additional_suggestions", [])),
    )
    db.add(history_entry)
    db.commit()
    db.refresh(history_entry)

    result["id"] = history_entry.id
    result["created_at"] = history_entry.created_at.isoformat()
    return result


@app.get("/history", tags=["History"])
def get_history(limit: int = 20, db: Session = Depends(get_db)):
    """Return the last N analysis runs saved in SQLite."""
    records = (
        db.query(AnalysisHistory)
        .order_by(AnalysisHistory.id.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "resume_filename": r.resume_filename,
            "job_title": r.job_title,
            "match_score": r.match_score,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in records
    ]


@app.get("/history/{record_id}", tags=["History"])
def get_history_detail(record_id: int, db: Session = Depends(get_db)):
    """Retrieve full details of a single analysis run."""
    record = db.query(AnalysisHistory).filter(AnalysisHistory.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found.")
    return {
        "id": record.id,
        "resume_filename": record.resume_filename,
        "job_title": record.job_title,
        "match_score": record.match_score,
        "matched_skills": json.loads(record.matched_skills),
        "missing_skills": json.loads(record.missing_skills),
        "resume_skills": json.loads(record.resume_skills),
        "jd_skills": json.loads(record.jd_skills),
        "recommendations": json.loads(record.recommendations),
        "additional_suggestions": json.loads(record.additional_suggestions or "[]"),
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }


@app.delete("/history/{record_id}", tags=["History"])
def delete_history(record_id: int, db: Session = Depends(get_db)):
    record = db.query(AnalysisHistory).filter(AnalysisHistory.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found.")
    db.delete(record)
    db.commit()
    return {"detail": "Record deleted."}
