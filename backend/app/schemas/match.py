from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class MatchRequest(BaseModel):
    job_id: int
    resume_ids: Optional[List[int]] = None
    use_anonymized: bool = False


class ScoreBreakdown(BaseModel):
    semantic_score: float
    skill_score: float
    experience_score: float
    education_score: float
    certification_score: float
    weights_applied: Dict[str, float]


class MatchResultResponse(BaseModel):
    id: int
    job_id: int
    resume_id: int
    overall_score: float
    semantic_score: Optional[float] = None
    skill_score: Optional[float] = None
    experience_score: Optional[float] = None
    education_score: Optional[float] = None
    certification_score: Optional[float] = None
    score_breakdown: Optional[Dict[str, Any]] = None
    matched_skills: Optional[List[str]] = None
    missing_skills: Optional[List[str]] = None
    rank: Optional[int] = None
    recommendation: Optional[str] = None
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RankingResponse(BaseModel):
    job_id: int
    job_title: str
    total_candidates: int
    results: List[MatchResultResponse]


class ComparisonItem(BaseModel):
    resume_id: int
    candidate_name: Optional[str] = None
    scores: Dict[str, float]
    skills: List[str]
    experience_years: Optional[float] = None
    education: Optional[str] = None


class ComparisonResponse(BaseModel):
    job_id: int
    job_title: str
    candidates: List[ComparisonItem]
    skill_matrix: Dict[str, Dict[int, bool]]
