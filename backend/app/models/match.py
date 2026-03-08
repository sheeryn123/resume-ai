from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.database import Base


class MatchResult(Base):
    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    overall_score = Column(Float, nullable=False)
    semantic_score = Column(Float, nullable=True)
    skill_score = Column(Float, nullable=True)
    experience_score = Column(Float, nullable=True)
    education_score = Column(Float, nullable=True)
    certification_score = Column(Float, nullable=True)
    score_breakdown = Column(JSON, nullable=True)
    matched_skills = Column(JSON, nullable=True)
    missing_skills = Column(JSON, nullable=True)
    rank = Column(Integer, nullable=True)
    recommendation = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (UniqueConstraint("job_id", "resume_id", name="uq_job_resume"),)

    job = relationship("JobDescription", back_populates="match_results")
    resume = relationship("Resume", back_populates="match_results")

    def __repr__(self):
        return f"<MatchResult(job_id={self.job_id}, resume_id={self.resume_id}, score={self.overall_score})>"


class BiasAudit(Base):
    __tablename__ = "bias_audits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    audit_type = Column(String(50), nullable=False)
    protected_attribute = Column(String(50), nullable=False)
    total_candidates = Column(Integer, nullable=False)
    demographic_parity = Column(Float, nullable=True)
    equalized_odds = Column(Float, nullable=True)
    disparate_impact_ratio = Column(Float, nullable=True)
    group_metrics = Column(JSON, nullable=True)
    flagged_issues = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job = relationship("JobDescription", back_populates="bias_audits")
    user = relationship("User", back_populates="bias_audits")

    def __repr__(self):
        return f"<BiasAudit(id={self.id}, job_id={self.job_id}, type={self.audit_type})>"
