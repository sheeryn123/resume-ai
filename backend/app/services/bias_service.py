from typing import Any, Dict, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bias.anonymizer import Anonymizer
from app.bias.auditor import BiasAuditor
from app.config import get_settings
from app.core.exceptions import NotFoundException
from app.models.job import JobDescription
from app.models.match import BiasAudit, MatchResult
from app.models.resume import Resume

settings = get_settings()


class BiasService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.auditor = BiasAuditor(settings.spacy_model)
        self.anonymizer = Anonymizer(settings.spacy_model)

    async def run_bias_audit(
        self,
        job_id: int,
        user_id: int,
        protected_attribute: str,
        threshold: float = 0.8,
        score_threshold: float = 70.0,
    ) -> BiasAudit:
        job_result = await self.db.execute(
            select(JobDescription).where(
                JobDescription.id == job_id,
                JobDescription.user_id == user_id,
            )
        )
        job = job_result.scalar_one_or_none()
        if not job:
            raise NotFoundException("Job description not found")

        match_result = await self.db.execute(
            select(MatchResult).where(MatchResult.job_id == job_id)
        )
        matches = match_result.scalars().all()

        match_dicts = []
        for match in matches:
            resume_result = await self.db.execute(
                select(Resume).where(Resume.id == match.resume_id)
            )
            resume = resume_result.scalar_one_or_none()

            match_dicts.append({
                "resume_id": match.resume_id,
                "overall_score": match.overall_score,
                "candidate_name": resume.candidate_name if resume else None,
                "years_of_experience": resume.years_of_experience if resume else None,
            })

        audit_result = self.auditor.run_audit(
            match_results=match_dicts,
            protected_attribute=protected_attribute,
            threshold=threshold,
            score_threshold=score_threshold,
        )

        audit = BiasAudit(
            job_id=job_id,
            user_id=user_id,
            audit_type=audit_result["audit_type"],
            protected_attribute=protected_attribute,
            total_candidates=audit_result["total_candidates"],
            demographic_parity=audit_result["demographic_parity"],
            equalized_odds=audit_result.get("equalized_odds"),
            disparate_impact_ratio=audit_result["disparate_impact_ratio"],
            group_metrics=audit_result["group_metrics"],
            flagged_issues=audit_result["flagged_issues"],
            recommendations=audit_result["recommendations"],
        )
        self.db.add(audit)
        await self.db.flush()
        await self.db.refresh(audit)
        return audit

    async def get_audit(self, audit_id: int, user_id: int) -> BiasAudit:
        result = await self.db.execute(
            select(BiasAudit).where(
                BiasAudit.id == audit_id,
                BiasAudit.user_id == user_id,
            )
        )
        audit = result.scalar_one_or_none()
        if not audit:
            raise NotFoundException("Bias audit not found")
        return audit

    async def list_audits(
        self, job_id: int, user_id: int
    ) -> List[BiasAudit]:
        result = await self.db.execute(
            select(BiasAudit)
            .where(BiasAudit.job_id == job_id, BiasAudit.user_id == user_id)
            .order_by(BiasAudit.created_at.desc())
        )
        return list(result.scalars().all())

    async def anonymize_resume(
        self,
        resume_id: int,
        user_id: int,
        remove_name: bool = True,
        remove_email: bool = True,
        remove_phone: bool = True,
        remove_address: bool = True,
        remove_age_indicators: bool = True,
        remove_gender_indicators: bool = True,
    ) -> Dict[str, Any]:
        result = await self.db.execute(
            select(Resume).where(
                Resume.id == resume_id,
                Resume.user_id == user_id,
            )
        )
        resume = result.scalar_one_or_none()
        if not resume:
            raise NotFoundException("Resume not found")

        text_result = {}
        if resume.raw_text:
            text_result = self.anonymizer.anonymize_text(
                resume.raw_text,
                remove_name=remove_name,
                remove_email=remove_email,
                remove_phone=remove_phone,
                remove_address=remove_address,
                remove_age_indicators=remove_age_indicators,
                remove_gender_indicators=remove_gender_indicators,
            )

        structured_result = {}
        if resume.parsed_data:
            structured_result = self.anonymizer.anonymize_structured_data(
                resume.parsed_data,
                remove_name=remove_name,
                remove_email=remove_email,
                remove_phone=remove_phone,
            )

        resume.anonymized_data = {
            "text_anonymization": text_result,
            "structured_anonymization": structured_result,
        }

        await self.db.flush()
        await self.db.refresh(resume)

        return {
            "resume_id": resume.id,
            "original_fields_removed": text_result.get("removed_fields", []),
            "anonymized_text": text_result.get("anonymized_text", ""),
            "anonymized_data": structured_result,
        }

    async def bulk_anonymize(
        self, user_id: int, resume_ids: List[int]
    ) -> List[Dict[str, Any]]:
        results = []
        for rid in resume_ids:
            try:
                result = await self.anonymize_resume(rid, user_id)
                results.append(result)
            except NotFoundException:
                results.append({"resume_id": rid, "error": "Not found"})
        return results
