import pytest
from app.nlp.entity_extractor import EntityExtractor


@pytest.fixture(scope="module")
def extractor():
    return EntityExtractor("en_core_web_sm")


class TestEntityExtractor:
    def test_extract_all_returns_dict(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert isinstance(result, dict)
        assert "skills" in result
        assert "education" in result
        assert "experience" in result

    def test_extract_email(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert result["candidate_email"] == "john.smith@email.com"

    def test_extract_phone(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert result["candidate_phone"] is not None

    def test_extract_skills(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        skill_names = [s["name"] for s in result["skills"]]
        assert "Python" in skill_names
        assert "React" in skill_names
        assert "Docker" in skill_names

    def test_extract_education(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert len(result["education"]) >= 1
        degrees = [e.get("degree", "") for e in result["education"]]
        assert any("Master" in d or "M.S." in d or "Science" in d for d in degrees)

    def test_extract_experience(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert len(result["experience"]) >= 1

    def test_extract_certifications(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        cert_names = [c["name"] for c in result["certifications"]]
        assert any("AWS" in c for c in cert_names)

    def test_extract_years_of_experience(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert result["years_of_experience"] is not None
        assert result["years_of_experience"] > 0

    def test_extract_experience_level(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert result["experience_level"] in ["junior", "mid", "senior", "lead"]

    def test_empty_text(self, extractor):
        result = extractor.extract_all("")
        assert result["skills"] == []
        assert result["education"] == []

    def test_minimal_text(self, extractor):
        text = "Alice Johnson\nalice@test.com\nPython developer with 3 years experience"
        result = extractor.extract_all(text)
        assert isinstance(result, dict)

    def test_extract_summary(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert result["summary"] is not None
        assert len(result["summary"]) > 0

    def test_sections_found(self, extractor, sample_resume_text):
        result = extractor.extract_all(sample_resume_text)
        assert "sections_found" in result
        assert isinstance(result["sections_found"], list)
