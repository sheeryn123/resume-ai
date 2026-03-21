from typing import Any, Dict

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.job import JobDescription
from app.models.match import BiasAudit, MatchResult
from app.models.resume import Resume
from app.models.user import User

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    resume_count = await db.execute(
        select(func.count(Resume.id)).where(Resume.user_id == current_user.id)
    )
    total_resumes = resume_count.scalar() or 0

    parsed_count = await db.execute(
        select(func.count(Resume.id)).where(
            Resume.user_id == current_user.id,
            Resume.status == "parsed",
        )
    )
    parsed_resumes = parsed_count.scalar() or 0

    job_count = await db.execute(
        select(func.count(JobDescription.id)).where(
            JobDescription.user_id == current_user.id
        )
    )
    total_jobs = job_count.scalar() or 0

    active_job_count = await db.execute(
        select(func.count(JobDescription.id)).where(
            JobDescription.user_id == current_user.id,
            JobDescription.is_active == True,
        )
    )
    active_jobs = active_job_count.scalar() or 0

    user_job_ids = select(JobDescription.id).where(
        JobDescription.user_id == current_user.id
    )
    match_count = await db.execute(
        select(func.count(MatchResult.id)).where(
            MatchResult.job_id.in_(user_job_ids)
        )
    )
    total_matches = match_count.scalar() or 0

    avg_score_result = await db.execute(
        select(func.avg(MatchResult.overall_score)).where(
            MatchResult.job_id.in_(user_job_ids)
        )
    )
    avg_score = avg_score_result.scalar()
    avg_score = round(float(avg_score), 2) if avg_score else 0

    audit_count = await db.execute(
        select(func.count(BiasAudit.id)).where(
            BiasAudit.user_id == current_user.id
        )
    )
    total_audits = audit_count.scalar() or 0

    return {
        "resumes": {
            "total": total_resumes,
            "parsed": parsed_resumes,
            "pending": total_resumes - parsed_resumes,
        },
        "jobs": {
            "total": total_jobs,
            "active": active_jobs,
        },
        "matching": {
            "total_matches": total_matches,
            "average_score": avg_score,
        },
        "bias_audits": {
            "total": total_audits,
        },
    }


@router.get("/skills-distribution")
async def get_skills_distribution(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    result = await db.execute(
        select(Resume.skills).where(
            Resume.user_id == current_user.id,
            Resume.skills.isnot(None),
        )
    )
    all_skills = result.scalars().all()

    skill_counts: Dict[str, int] = {}
    category_counts: Dict[str, int] = {}

    for skills_list in all_skills:
        if not skills_list:
            continue
        for skill in skills_list:
            name = skill.get("name", "") if isinstance(skill, dict) else str(skill)
            category = skill.get("category", "Other") if isinstance(skill, dict) else "Other"

            skill_counts[name] = skill_counts.get(name, 0) + 1
            category_counts[category] = category_counts.get(category, 0) + 1

    top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:20]
    top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)

    return {
        "top_skills": [{"name": name, "count": count} for name, count in top_skills],
        "categories": [{"name": name, "count": count} for name, count in top_categories],
        "total_unique_skills": len(skill_counts),
    }


@router.get("/experience-distribution")
async def get_experience_distribution(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    result = await db.execute(
        select(Resume.years_of_experience, Resume.experience_level).where(
            Resume.user_id == current_user.id,
            Resume.years_of_experience.isnot(None),
        )
    )
    data = result.all()

    level_counts: Dict[str, int] = {}
    experience_ranges = {
        "0-2 years": 0,
        "2-5 years": 0,
        "5-10 years": 0,
        "10+ years": 0,
    }

    for years, level in data:
        if level:
            level_counts[level] = level_counts.get(level, 0) + 1

        if years < 2:
            experience_ranges["0-2 years"] += 1
        elif years < 5:
            experience_ranges["2-5 years"] += 1
        elif years < 10:
            experience_ranges["5-10 years"] += 1
        else:
            experience_ranges["10+ years"] += 1

    return {
        "by_level": level_counts,
        "by_range": experience_ranges,
        "total_candidates": len(data),
    }


@router.get("/matching-stats/{job_id}")
async def get_matching_stats(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    job_result = await db.execute(
        select(JobDescription).where(
            JobDescription.id == job_id,
            JobDescription.user_id == current_user.id,
        )
    )
    job = job_result.scalar_one_or_none()
    if not job:
        return {"error": "Job not found"}

    match_result = await db.execute(
        select(MatchResult).where(MatchResult.job_id == job_id).order_by(MatchResult.rank.asc())
    )
    matches = match_result.scalars().all()

    if not matches:
        return {
            "job_id": job_id,
            "job_title": job.title,
            "total_candidates": 0,
            "score_distribution": {},
            "recommendation_counts": {},
        }

    scores = [m.overall_score for m in matches]
    score_distribution = {
        "90-100": sum(1 for s in scores if s >= 90),
        "80-89": sum(1 for s in scores if 80 <= s < 90),
        "70-79": sum(1 for s in scores if 70 <= s < 80),
        "60-69": sum(1 for s in scores if 60 <= s < 70),
        "below_60": sum(1 for s in scores if s < 60),
    }

    recommendation_counts: Dict[str, int] = {}
    for m in matches:
        rec = m.recommendation or "unrated"
        recommendation_counts[rec] = recommendation_counts.get(rec, 0) + 1

    avg_scores = {
        "overall": round(sum(scores) / len(scores), 2),
        "semantic": round(
            sum(m.semantic_score or 0 for m in matches) / len(matches), 2
        ),
        "skills": round(
            sum(m.skill_score or 0 for m in matches) / len(matches), 2
        ),
        "experience": round(
            sum(m.experience_score or 0 for m in matches) / len(matches), 2
        ),
        "education": round(
            sum(m.education_score or 0 for m in matches) / len(matches), 2
        ),
    }

    common_missing = {}
    for m in matches:
        for skill in (m.missing_skills or []):
            common_missing[skill] = common_missing.get(skill, 0) + 1

    top_missing = sorted(common_missing.items(), key=lambda x: x[1], reverse=True)[:10]

    return {
        "job_id": job_id,
        "job_title": job.title,
        "total_candidates": len(matches),
        "score_distribution": score_distribution,
        "recommendation_counts": recommendation_counts,
        "average_scores": avg_scores,
        "top_missing_skills": [{"skill": s, "count": c} for s, c in top_missing],
    }
