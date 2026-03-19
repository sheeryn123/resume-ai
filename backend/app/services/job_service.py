from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.config import get_settings
from app.models.job import JobDescription
from app.matching.semantic_matcher import SemanticMatcher
from app.schemas.job import JobCreate, JobUpdate

settings = get_settings()


class JobService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.semantic_matcher = SemanticMatcher(settings.sentence_transformer_model)

    async def create_job(self, user_id: int, job_data: JobCreate) -> JobDescription:
        description_text = self._build_embedding_text(job_data)
        embedding = self.semantic_matcher.encode(description_text)

        scoring_weights = None
        if job_data.scoring_weights:
            scoring_weights = job_data.scoring_weights.model_dump()

        job = JobDescription(
            user_id=user_id,
            title=job_data.title,
            company=job_data.company,
            description=job_data.description,
            required_skills=job_data.required_skills,
            preferred_skills=job_data.preferred_skills,
            min_experience_years=job_data.min_experience_years,
            max_experience_years=job_data.max_experience_years,
            experience_level=job_data.experience_level,
            required_education=job_data.required_education,
            preferred_education=job_data.preferred_education,
            required_certifications=job_data.required_certifications,
            responsibilities=job_data.responsibilities,
            benefits=job_data.benefits,
            location=job_data.location,
            remote_policy=job_data.remote_policy,
            salary_min=job_data.salary_min,
            salary_max=job_data.salary_max,
            embedding=embedding,
            scoring_weights=scoring_weights,
        )
        self.db.add(job)
        await self.db.flush()
        await self.db.refresh(job)
        return job

    async def update_job(
        self, job_id: int, user_id: int, job_data: JobUpdate
    ) -> JobDescription:
        job = await self.get_job(job_id, user_id)

        update_data = job_data.model_dump(exclude_unset=True)
        if "scoring_weights" in update_data and update_data["scoring_weights"]:
            update_data["scoring_weights"] = update_data["scoring_weights"].model_dump()

        for key, value in update_data.items():
            setattr(job, key, value)

        needs_reembed = any(
            k in update_data
            for k in ["title", "description", "required_skills", "preferred_skills", "responsibilities"]
        )
        if needs_reembed:
            job_create_data = JobCreate(
                title=job.title,
                description=job.description,
                required_skills=job.required_skills or [],
                preferred_skills=job.preferred_skills or [],
                responsibilities=job.responsibilities or [],
            )
            description_text = self._build_embedding_text(job_create_data)
            job.embedding = self.semantic_matcher.encode(description_text)

        await self.db.flush()
        await self.db.refresh(job)
        return job

    async def get_job(self, job_id: int, user_id: int) -> JobDescription:
        result = await self.db.execute(
            select(JobDescription).where(
                JobDescription.id == job_id,
                JobDescription.user_id == user_id,
            )
        )
        job = result.scalar_one_or_none()
        if not job:
            raise NotFoundException("Job description not found")
        return job

    async def list_jobs(
        self, user_id: int, active_only: bool = False
    ) -> Tuple[List[JobDescription], int]:
        query = select(JobDescription).where(JobDescription.user_id == user_id)
        if active_only:
            query = query.where(JobDescription.is_active == True)
        query = query.order_by(JobDescription.created_at.desc())

        result = await self.db.execute(query)
        jobs = result.scalars().all()

        count_query = select(func.count(JobDescription.id)).where(
            JobDescription.user_id == user_id
        )
        if active_only:
            count_query = count_query.where(JobDescription.is_active == True)
        count_result = await self.db.execute(count_query)
        total = count_result.scalar()

        return list(jobs), total

    async def delete_job(self, job_id: int, user_id: int) -> None:
        job = await self.get_job(job_id, user_id)
        await self.db.delete(job)
        await self.db.flush()

    def get_job_as_dict(self, job: JobDescription) -> Dict[str, Any]:
        return {
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "description": job.description,
            "required_skills": job.required_skills or [],
            "preferred_skills": job.preferred_skills or [],
            "min_experience_years": job.min_experience_years,
            "max_experience_years": job.max_experience_years,
            "experience_level": job.experience_level,
            "required_education": job.required_education,
            "preferred_education": job.preferred_education,
            "required_certifications": job.required_certifications or [],
            "responsibilities": job.responsibilities or [],
            "embedding": job.embedding,
            "scoring_weights": job.scoring_weights,
        }

    def _build_embedding_text(self, job_data: JobCreate) -> str:
        parts = [job_data.title, job_data.description]

        if job_data.required_skills:
            parts.append("Required skills: " + ", ".join(job_data.required_skills))

        if job_data.preferred_skills:
            parts.append("Preferred skills: " + ", ".join(job_data.preferred_skills))

        if job_data.responsibilities:
            parts.append("Responsibilities: " + ". ".join(job_data.responsibilities))

        return " ".join(parts)
