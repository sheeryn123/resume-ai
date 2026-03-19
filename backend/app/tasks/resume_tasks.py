import logging
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.nlp.entity_extractor import EntityExtractor
from app.nlp.preprocessor import ResumePreprocessor
from app.nlp.text_extractor import TextExtractor
from app.matching.semantic_matcher import SemanticMatcher
from app.models.resume import Resume
from app.tasks import celery_app

logger = logging.getLogger(__name__)
settings = get_settings()


def _get_sync_session():
    engine = create_engine(settings.sync_database_url)
    Session = sessionmaker(bind=engine)
    return Session()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def parse_resume_task(self, resume_id: int):
    """Parse a resume asynchronously via Celery."""
    session = _get_sync_session()
    try:
        resume = session.query(Resume).get(resume_id)
        if not resume:
            logger.error(f"Resume {resume_id} not found")
            return {"status": "error", "message": "Resume not found"}

        if not resume.raw_text and os.path.exists(resume.file_path):
            raw_text = TextExtractor.extract(resume.file_path)
            preprocessor = ResumePreprocessor()
            resume.raw_text = preprocessor.preprocess(raw_text)

        if not resume.raw_text:
            resume.status = "error"
            session.commit()
            return {"status": "error", "message": "No text content found"}

        extractor = EntityExtractor(settings.spacy_model)
        parsed_data = extractor.extract_all(resume.raw_text)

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

        try:
            matcher = SemanticMatcher(settings.sentence_transformer_model)
            skill_names = [s["name"] for s in parsed_data.get("skills", [])]
            exp_descs = [
                e.get("description", "")
                for e in parsed_data.get("experience", [])
                if e.get("description")
            ]
            embedding_text = SemanticMatcher.combine_text_for_embedding(
                skill_names, exp_descs, parsed_data.get("summary", "")
            )
            resume.embedding = matcher.encode(embedding_text)
        except Exception as e:
            logger.warning(f"Could not generate embedding for resume {resume_id}: {e}")

        session.commit()
        logger.info(f"Successfully parsed resume {resume_id}")
        return {
            "status": "success",
            "resume_id": resume_id,
            "skills_found": len(parsed_data.get("skills", [])),
            "experience_entries": len(parsed_data.get("experience", [])),
        }
    except Exception as exc:
        session.rollback()
        logger.error(f"Error parsing resume {resume_id}: {exc}")
        try:
            resume = session.query(Resume).get(resume_id)
            if resume:
                resume.status = "error"
                session.commit()
        except Exception:
            pass
        raise self.retry(exc=exc)
    finally:
        session.close()


@celery_app.task
def batch_parse_resumes(resume_ids: list):
    """Parse multiple resumes in sequence."""
    results = []
    for rid in resume_ids:
        try:
            result = parse_resume_task.delay(rid)
            results.append({"resume_id": rid, "task_id": result.id})
        except Exception as e:
            results.append({"resume_id": rid, "error": str(e)})
    return results


@celery_app.task
def generate_embeddings_task(resume_ids: list):
    """Generate or refresh embeddings for specified resumes."""
    session = _get_sync_session()
    try:
        matcher = SemanticMatcher(settings.sentence_transformer_model)
        updated = 0

        for rid in resume_ids:
            resume = session.query(Resume).get(rid)
            if not resume or not resume.parsed_data:
                continue

            skill_names = [s["name"] for s in (resume.skills or [])]
            exp_descs = [
                e.get("description", "")
                for e in (resume.experience or [])
                if e.get("description")
            ]
            embedding_text = SemanticMatcher.combine_text_for_embedding(
                skill_names, exp_descs, resume.summary or ""
            )
            resume.embedding = matcher.encode(embedding_text)
            updated += 1

        session.commit()
        return {"status": "success", "updated": updated}
    except Exception as e:
        session.rollback()
        logger.error(f"Error generating embeddings: {e}")
        return {"status": "error", "message": str(e)}
    finally:
        session.close()
