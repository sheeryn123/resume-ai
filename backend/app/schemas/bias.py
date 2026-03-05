from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class BiasAuditRequest(BaseModel):
    job_id: int
    protected_attribute: str = Field(
        ..., description="Attribute to audit: gender, ethnicity, age_group"
    )
    threshold: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Minimum acceptable disparate impact ratio (4/5 rule = 0.8)",
    )
    score_threshold: float = Field(
        default=70.0,
        ge=0.0,
        le=100.0,
        description="Score above which a candidate is considered 'selected'",
    )


class GroupMetric(BaseModel):
    group_name: str
    total_count: int
    selected_count: int
    selection_rate: float
    average_score: float
    score_std: float


class FlaggedIssue(BaseModel):
    issue_type: str
    severity: str
    description: str
    affected_groups: List[str]
    metric_value: float
    threshold: float


class BiasAuditResponse(BaseModel):
    id: int
    job_id: int
    audit_type: str
    protected_attribute: str
    total_candidates: int
    demographic_parity: Optional[float] = None
    equalized_odds: Optional[float] = None
    disparate_impact_ratio: Optional[float] = None
    group_metrics: Optional[List[Dict[str, Any]]] = None
    flagged_issues: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[str]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AnonymizationConfig(BaseModel):
    remove_name: bool = True
    remove_email: bool = True
    remove_phone: bool = True
    remove_address: bool = True
    remove_age_indicators: bool = True
    remove_gender_indicators: bool = True
    remove_photo: bool = True
    custom_patterns: List[str] = []


class AnonymizationResponse(BaseModel):
    resume_id: int
    original_fields_removed: List[str]
    anonymized_text: str
    anonymized_data: Dict[str, Any]
