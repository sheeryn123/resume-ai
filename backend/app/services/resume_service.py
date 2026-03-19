import io
import os
import uuid
import zipfile
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import (
    BadRequestException,
    FileTooLargeException,
    NotFoundException,
    UnsupportedFileTypeException,
)
from app.models.resume import Resume
from app.nlp.entity_extractor import EntityExtractor
from app.nlp.preprocessor import ResumePreprocessor
from app.nlp.text_extractor import TextExtractor
from app.matching.semantic_matcher import SemanticMatcher

settings = get_settings()


class ResumeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.text_extractor = TextExtractor()
        self.preprocessor = ResumePreprocessor()
        self.entity_extractor = EntityExtractor(settings.spacy_model)
        self.semantic_matcher = SemanticMatcher(settings.sentence_transformer_model)

    async def upload_and_parse(
        self, user_id: int, filename: str, content: bytes
    ) -> Resume:
        file_type = TextExtractor.get_file_type(filename)
        if not file_type:
            raise UnsupportedFileTypeException(filename)

        size_mb = len(content) / (1024 * 1024)
        if size_mb > settings.max_upload_size_mb:
            raise FileTooLargeException(settings.max_upload_size_mb)

        unique_name = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(settings.upload_dir, unique_name)

        os.makedirs(settings.upload_dir, exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(content)

        raw_text = TextExtractor.extract_from_bytes(content, file_type)
        cleaned_text = self.preprocessor.preprocess(raw_text)
        parsed_data = self.entity_extractor.extract_all(cleaned_text)

        skill_names = [s["name"] for s in parsed_data.get("skills", [])]
        exp_descs = [
            e.get("description", "") for e in parsed_data.get("experience", []) if e.get("description")
        ]
        embedding_text = SemanticMatcher.combine_text_for_embedding(
            skill_names, exp_descs, parsed_data.get("summary", "")
        )
        embedding = self.semantic_matcher.encode(embedding_text)

        resume = Resume(
            user_id=user_id,
            filename=filename,
            file_path=file_path,
            file_type=file_type,
            raw_text=cleaned_text,
            candidate_name=parsed_data.get("candidate_name"),
            candidate_email=parsed_data.get("candidate_email"),
            candidate_phone=parsed_data.get("candidate_phone"),
            parsed_data=parsed_data,
            skills=parsed_data.get("skills"),
            education=parsed_data.get("education"),
            experience=parsed_data.get("experience"),
            certifications=parsed_data.get("certifications"),
            summary=parsed_data.get("summary"),
            years_of_experience=parsed_data.get("years_of_experience"),
            experience_level=parsed_data.get("experience_level"),
            embedding=embedding,
            status="parsed",
        )
        self.db.add(resume)
        await self.db.flush()
        await self.db.refresh(resume)
        return resume

    async def upload_bulk(
        self, user_id: int, zip_content: bytes
    ) -> List[Resume]:
        resumes = []
        errors = []

        try:
            with zipfile.ZipFile(io.BytesIO(zip_content)) as zf:
                for file_info in zf.infolist():
                    if file_info.is_dir():
                        continue

                    filename = os.path.basename(file_info.filename)
                    if not TextExtractor.is_supported(filename):
                        errors.append({"filename": filename, "error": "Unsupported file type"})
                        continue

                    try:
                        file_content = zf.read(file_info.filename)
                        resume = await self.upload_and_parse(user_id, filename, file_content)
                        resumes.append(resume)
                    except Exception as e:
                        errors.append({"filename": filename, "error": str(e)})
        except zipfile.BadZipFile:
            raise BadRequestException("Invalid ZIP file")

        return resumes

    async def get_resume(self, resume_id: int, user_id: int) -> Resume:
        result = await self.db.execute(
            select(Resume).where(Resume.id == resume_id, Resume.user_id == user_id)
        )
        resume = result.scalar_one_or_none()
        if not resume:
            raise NotFoundException("Resume not found")
        return resume

    async def list_resumes(
        self, user_id: int, page: int = 1, page_size: int = 20
    ) -> Tuple[List[Resume], int]:
        count_result = await self.db.execute(
            select(func.count(Resume.id)).where(Resume.user_id == user_id)
        )
        total = count_result.scalar()

        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(Resume)
            .where(Resume.user_id == user_id)
            .order_by(Resume.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        resumes = result.scalars().all()

        return list(resumes), total

    async def delete_resume(self, resume_id: int, user_id: int) -> None:
        resume = await self.get_resume(resume_id, user_id)

        if os.path.exists(resume.file_path):
            os.remove(resume.file_path)

        await self.db.delete(resume)
        await self.db.flush()

    async def reparse_resume(self, resume_id: int, user_id: int) -> Resume:
        resume = await self.get_resume(resume_id, user_id)

        if not resume.raw_text:
            if os.path.exists(resume.file_path):
                raw_text = TextExtractor.extract(resume.file_path)
                resume.raw_text = self.preprocessor.preprocess(raw_text)
            else:
                raise BadRequestException("Resume file not found for reparsing")

        parsed_data = self.entity_extractor.extract_all(resume.raw_text)

        resume.candidate_name = parsed_data.get("candidate_name")
        resume.candidate_email = parsed_data.get("candidate_email")
        resume.candidate_phone = parsed_data.get("candidate_phone")
        resume.parsed_data = parsed_data
        resume.skills = parsed_data.get("skills")
        resume.education = parsed_data.get("education")
        resume.experience = parsed_data.get("experience")
        resume.certifications = parsed_data.get("certifications")
        resume.summary = parsed_data.get("summary")
        resume.years_of_experience = parsed_data.get("years_of_experience")
        resume.experience_level = parsed_data.get("experience_level")
        resume.status = "parsed"

        skill_names = [s["name"] for s in parsed_data.get("skills", [])]
        exp_descs = [
            e.get("description", "") for e in parsed_data.get("experience", []) if e.get("description")
        ]
        embedding_text = SemanticMatcher.combine_text_for_embedding(
            skill_names, exp_descs, parsed_data.get("summary", "")
        )
        resume.embedding = self.semantic_matcher.encode(embedding_text)

        await self.db.flush()
        await self.db.refresh(resume)
        return resume

    def get_resume_as_dict(self, resume: Resume) -> Dict[str, Any]:
        return {
            "id": resume.id,
            "candidate_name": resume.candidate_name,
            "candidate_email": resume.candidate_email,
            "candidate_phone": resume.candidate_phone,
            "summary": resume.summary,
            "skills": resume.skills or [],
            "education": resume.education or [],
            "experience": resume.experience or [],
            "certifications": resume.certifications or [],
            "years_of_experience": resume.years_of_experience,
            "experience_level": resume.experience_level,
            "embedding": resume.embedding,
            "raw_text": resume.raw_text,
        }
