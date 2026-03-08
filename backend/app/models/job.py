from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import relationship

from app.database import Base


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=True)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, nullable=True)
    preferred_skills = Column(JSON, nullable=True)
    min_experience_years = Column(Float, nullable=True)
    max_experience_years = Column(Float, nullable=True)
    experience_level = Column(String(20), nullable=True)
    required_education = Column(String(100), nullable=True)
    preferred_education = Column(String(100), nullable=True)
    required_certifications = Column(JSON, nullable=True)
    responsibilities = Column(JSON, nullable=True)
    benefits = Column(JSON, nullable=True)
    location = Column(String(255), nullable=True)
    remote_policy = Column(String(50), nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    embedding = Column(JSON, nullable=True)
    scoring_weights = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="job_descriptions")
    match_results = relationship("MatchResult", back_populates="job", cascade="all, delete-orphan")
    bias_audits = relationship("BiasAudit", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<JobDescription(id={self.id}, title={self.title})>"
