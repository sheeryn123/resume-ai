from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.bias import (
    AnonymizationConfig,
    AnonymizationResponse,
    BiasAuditRequest,
    BiasAuditResponse,
)
from app.services.bias_service import BiasService

router = APIRouter()


@router.post("/audit", response_model=BiasAuditResponse, status_code=201)
async def run_bias_audit(
    audit_request: BiasAuditRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = BiasService(db)
    audit = await service.run_bias_audit(
        job_id=audit_request.job_id,
        user_id=current_user.id,
        protected_attribute=audit_request.protected_attribute,
        threshold=audit_request.threshold,
        score_threshold=audit_request.score_threshold,
    )
    return BiasAuditResponse.model_validate(audit)


@router.get("/audit/{audit_id}", response_model=BiasAuditResponse)
async def get_audit(
    audit_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = BiasService(db)
    audit = await service.get_audit(audit_id, current_user.id)
    return BiasAuditResponse.model_validate(audit)


@router.get("/audits/{job_id}", response_model=List[BiasAuditResponse])
async def list_audits(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = BiasService(db)
    audits = await service.list_audits(job_id, current_user.id)
    return [BiasAuditResponse.model_validate(a) for a in audits]


@router.post("/anonymize/{resume_id}", response_model=AnonymizationResponse)
async def anonymize_resume(
    resume_id: int,
    config: AnonymizationConfig = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = BiasService(db)
    cfg = config or AnonymizationConfig()
    result = await service.anonymize_resume(
        resume_id=resume_id,
        user_id=current_user.id,
        remove_name=cfg.remove_name,
        remove_email=cfg.remove_email,
        remove_phone=cfg.remove_phone,
        remove_address=cfg.remove_address,
        remove_age_indicators=cfg.remove_age_indicators,
        remove_gender_indicators=cfg.remove_gender_indicators,
    )
    return AnonymizationResponse(**result)


@router.post("/anonymize-bulk")
async def bulk_anonymize(
    resume_ids: List[int],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = BiasService(db)
    results = await service.bulk_anonymize(current_user.id, resume_ids)
    return {"results": results, "total": len(results)}
