from typing import Any, Dict, List, Optional

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import NotFoundException
from app.matching.scorer import Scorer
from app.models.job import JobDescription
from app.models.match import MatchResult
from app.models.resume import Resume
from app.services.job_service import JobService
from app.services.resume_service import ResumeService

settings = get_settings()


class MatchingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.scorer = Scorer(model_name=settings.sentence_transformer_model)
        self.resume_service = ResumeService(db)
        self.job_service = JobService(db)

    async def match_resumes_to_job(
        self,
        job_id: int,
        user_id: int,
        resume_ids: Optional[List[int]] = None,
        use_anonymized: bool = False,
    ) -> List[MatchResult]:
        job = await self.job_service.get_job(job_id, user_id)
        job_data = self.job_service.get_job_as_dict(job)

        if resume_ids:
            result = await self.db.execute(
                select(Resume).where(
                    Resume.id.in_(resume_ids),
                    Resume.user_id == user_id,
                    Resume.status == "parsed",
                )
            )
        else:
            result = await self.db.execute(
                select(Resume).where(
                    Resume.user_id == user_id,
                    Resume.status == "parsed",
                )
            )
        resumes = result.scalars().all()

        if not resumes:
            return []

        resume_dicts = []
        for resume in resumes:
            rd = self.resume_service.get_resume_as_dict(resume)
            if use_anonymized and resume.anonymized_data:
                rd.update({
                    "candidate_name": None,
                    "candidate_email": None,
                    "candidate_phone": None,
                })
            resume_dicts.append(rd)

        ranked = self.scorer.rank_candidates(resume_dicts, job_data)

        await self.db.execute(
            delete(MatchResult).where(
                MatchResult.job_id == job_id,
                MatchResult.resume_id.in_([r.id for r in resumes]),
            )
        )

        match_results = []
        for scored in ranked:
            match = MatchResult(
                job_id=job_id,
                resume_id=scored["resume_id"],
                overall_score=scored["overall_score"],
                semantic_score=scored.get("semantic_score"),
                skill_score=scored.get("skill_score"),
                experience_score=scored.get("experience_score"),
                education_score=scored.get("education_score"),
                certification_score=scored.get("certification_score"),
                score_breakdown=scored.get("score_breakdown"),
                matched_skills=scored.get("matched_skills"),
                missing_skills=scored.get("missing_skills"),
                rank=scored.get("rank"),
                recommendation=scored.get("recommendation"),
            )
            self.db.add(match)
            match_results.append(match)

        await self.db.flush()
        for m in match_results:
            await self.db.refresh(m)

        return match_results

    async def get_ranking(
        self, job_id: int, user_id: int
    ) -> List[Dict[str, Any]]:
        job = await self.job_service.get_job(job_id, user_id)

        result = await self.db.execute(
            select(MatchResult)
            .where(MatchResult.job_id == job_id)
            .order_by(MatchResult.rank.asc())
        )
        matches = result.scalars().all()

        ranking = []
        for match in matches:
            resume_result = await self.db.execute(
                select(Resume).where(Resume.id == match.resume_id)
            )
            resume = resume_result.scalar_one_or_none()

            ranking.append({
                "id": match.id,
                "job_id": match.job_id,
                "resume_id": match.resume_id,
                "overall_score": match.overall_score,
                "semantic_score": match.semantic_score,
                "skill_score": match.skill_score,
                "experience_score": match.experience_score,
                "education_score": match.education_score,
                "certification_score": match.certification_score,
                "score_breakdown": match.score_breakdown,
                "matched_skills": match.matched_skills,
                "missing_skills": match.missing_skills,
                "rank": match.rank,
                "recommendation": match.recommendation,
                "candidate_name": resume.candidate_name if resume else None,
                "candidate_email": resume.candidate_email if resume else None,
                "created_at": match.created_at,
            })

        return ranking

    async def get_comparison(
        self, job_id: int, resume_ids: List[int], user_id: int
    ) -> Dict[str, Any]:
        job = await self.job_service.get_job(job_id, user_id)

        result = await self.db.execute(
            select(MatchResult).where(
                MatchResult.job_id == job_id,
                MatchResult.resume_id.in_(resume_ids),
            )
        )
        matches = result.scalars().all()

        candidates = []
        all_skills = set()

        for match in matches:
            resume_result = await self.db.execute(
                select(Resume).where(Resume.id == match.resume_id)
            )
            resume = resume_result.scalar_one_or_none()
            if not resume:
                continue

            skills = [s.get("name", s) if isinstance(s, dict) else s for s in (resume.skills or [])]
            all_skills.update(skills)

            highest_degree = ""
            if resume.education:
                for edu in resume.education:
                    if edu.get("degree"):
                        highest_degree = edu["degree"]

            candidates.append({
                "resume_id": resume.id,
                "candidate_name": resume.candidate_name,
                "scores": {
                    "overall": match.overall_score,
                    "semantic": match.semantic_score or 0,
                    "skills": match.skill_score or 0,
                    "experience": match.experience_score or 0,
                    "education": match.education_score or 0,
                    "certifications": match.certification_score or 0,
                },
                "skills": skills,
                "experience_years": resume.years_of_experience,
                "education": highest_degree,
            })

        skill_matrix = {}
        for skill in sorted(all_skills):
            skill_matrix[skill] = {}
            for candidate in candidates:
                skill_matrix[skill][candidate["resume_id"]] = skill in candidate["skills"]

        return {
            "job_id": job_id,
            "job_title": job.title,
            "candidates": candidates,
            "skill_matrix": skill_matrix,
        }

    async def get_match_detail(
        self, match_id: int, user_id: int
    ) -> Dict[str, Any]:
        result = await self.db.execute(
            select(MatchResult).where(MatchResult.id == match_id)
        )
        match = result.scalar_one_or_none()
        if not match:
            raise NotFoundException("Match result not found")

        job_result = await self.db.execute(
            select(JobDescription).where(
                JobDescription.id == match.job_id,
                JobDescription.user_id == user_id,
            )
        )
        if not job_result.scalar_one_or_none():
            raise NotFoundException("Match result not found")

        resume_result = await self.db.execute(
            select(Resume).where(Resume.id == match.resume_id)
        )
        resume = resume_result.scalar_one_or_none()

        return {
            "id": match.id,
            "job_id": match.job_id,
            "resume_id": match.resume_id,
            "overall_score": match.overall_score,
            "semantic_score": match.semantic_score,
            "skill_score": match.skill_score,
            "experience_score": match.experience_score,
            "education_score": match.education_score,
            "certification_score": match.certification_score,
            "score_breakdown": match.score_breakdown,
            "matched_skills": match.matched_skills,
            "missing_skills": match.missing_skills,
            "rank": match.rank,
            "recommendation": match.recommendation,
            "candidate_name": resume.candidate_name if resume else None,
            "candidate_email": resume.candidate_email if resume else None,
            "candidate_skills": resume.skills if resume else None,
            "candidate_experience": resume.experience if resume else None,
            "candidate_education": resume.education if resume else None,
            "created_at": match.created_at,
        }
