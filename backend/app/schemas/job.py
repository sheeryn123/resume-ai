from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ScoringWeights(BaseModel):
    semantic: float = Field(default=0.25, ge=0, le=1)
    skills: float = Field(default=0.30, ge=0, le=1)
    experience: float = Field(default=0.25, ge=0, le=1)
    education: float = Field(default=0.10, ge=0, le=1)
    certifications: float = Field(default=0.10, ge=0, le=1)


class JobCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    company: Optional[str] = None
    description: str = Field(..., min_length=20)
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    min_experience_years: Optional[float] = None
    max_experience_years: Optional[float] = None
    experience_level: Optional[str] = None
    required_education: Optional[str] = None
    preferred_education: Optional[str] = None
    required_certifications: List[str] = []
    responsibilities: List[str] = []
    benefits: List[str] = []
    location: Optional[str] = None
    remote_policy: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    scoring_weights: Optional[ScoringWeights] = None


class JobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    min_experience_years: Optional[float] = None
    max_experience_years: Optional[float] = None
    experience_level: Optional[str] = None
    required_education: Optional[str] = None
    preferred_education: Optional[str] = None
    required_certifications: Optional[List[str]] = None
    responsibilities: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    location: Optional[str] = None
    remote_policy: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    scoring_weights: Optional[ScoringWeights] = None
    is_active: Optional[bool] = None


class JobResponse(BaseModel):
    id: int
    title: str
    company: Optional[str] = None
    description: str
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    min_experience_years: Optional[float] = None
    max_experience_years: Optional[float] = None
    experience_level: Optional[str] = None
    required_education: Optional[str] = None
    preferred_education: Optional[str] = None
    required_certifications: Optional[List[str]] = None
    responsibilities: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    location: Optional[str] = None
    remote_policy: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    scoring_weights: Optional[Dict[str, Any]] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    jobs: List[JobResponse]
    total: int
