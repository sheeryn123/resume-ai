from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.match import (
    ComparisonResponse,
    MatchRequest,
    MatchResultResponse,
    RankingResponse,
)
from app.services.matching_service import MatchingService

router = APIRouter()


@router.post("/match", response_model=List[MatchResultResponse])
async def match_resumes(
    match_request: MatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = MatchingService(db)
    results = await service.match_resumes_to_job(
        job_id=match_request.job_id,
        user_id=current_user.id,
        resume_ids=match_request.resume_ids,
        use_anonymized=match_request.use_anonymized,
    )
    return [MatchResultResponse.model_validate(r) for r in results]


@router.get("/ranking/{job_id}", response_model=RankingResponse)
async def get_ranking(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = MatchingService(db)
    ranking = await service.get_ranking(job_id, current_user.id)

    from app.services.job_service import JobService
    job_service = JobService(db)
    job = await job_service.get_job(job_id, current_user.id)

    return RankingResponse(
        job_id=job_id,
        job_title=job.title,
        total_candidates=len(ranking),
        results=[MatchResultResponse(**r) for r in ranking],
    )


@router.get("/compare/{job_id}")
async def compare_candidates(
    job_id: int,
    resume_ids: str = Query(..., description="Comma-separated resume IDs"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ids = [int(x.strip()) for x in resume_ids.split(",") if x.strip()]
    service = MatchingService(db)
    comparison = await service.get_comparison(job_id, ids, current_user.id)
    return comparison


@router.get("/detail/{match_id}")
async def get_match_detail(
    match_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = MatchingService(db)
    return await service.get_match_detail(match_id, current_user.id)
