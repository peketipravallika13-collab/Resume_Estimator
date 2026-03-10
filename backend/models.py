from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime


class Base(DeclarativeBase):
    pass


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)
    resume_filename = Column(String(255), nullable=False)
    job_title = Column(String(255), nullable=True)
    match_score = Column(Float, nullable=False)
    matched_skills = Column(Text, nullable=False)   # JSON string
    missing_skills = Column(Text, nullable=False)   # JSON string
    resume_skills = Column(Text, nullable=False)    # JSON string
    jd_skills = Column(Text, nullable=False)        # JSON string
    recommendations = Column(Text, nullable=False)         # JSON string
    additional_suggestions = Column(Text, nullable=True)   # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
