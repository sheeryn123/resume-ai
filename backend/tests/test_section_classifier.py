import pytest
from app.nlp.section_classifier import SectionClassifier


@pytest.fixture
def classifier():
    return SectionClassifier()


class TestSectionClassifier:
    def test_classify_basic_resume(self, classifier, sample_resume_text):
        sections = classifier.classify(sample_resume_text)
        assert isinstance(sections, dict)
        assert len(sections) > 0

    def test_detect_experience_section(self, classifier):
        text = "EXPERIENCE\nSoftware Engineer at Google\n2020-2023"
        sections = classifier.classify(text)
        assert "experience" in sections

    def test_detect_education_section(self, classifier):
        text = "EDUCATION\nBS Computer Science\nStanford University"
        sections = classifier.classify(text)
        assert "education" in sections

    def test_detect_skills_section(self, classifier):
        text = "SKILLS\nPython, JavaScript, React, Docker"
        sections = classifier.classify(text)
        assert "skills" in sections

    def test_detect_summary_section(self, classifier):
        text = "PROFESSIONAL SUMMARY\nExperienced developer with 10+ years"
        sections = classifier.classify(text)
        assert "summary" in sections

    def test_detect_certifications_section(self, classifier):
        text = "CERTIFICATIONS\nAWS Solutions Architect\nPMP"
        sections = classifier.classify(text)
        assert "certifications" in sections

    def test_detect_projects_section(self, classifier):
        text = "PROJECTS\nE-commerce Platform - Built with React and Node.js"
        sections = classifier.classify(text)
        assert "projects" in sections

    def test_detect_multiple_sections(self, classifier, sample_resume_text):
        sections = classifier.classify(sample_resume_text)
        section_names = list(sections.keys())
        assert len(section_names) >= 3

    def test_header_detected(self, classifier, sample_resume_text):
        sections = classifier.classify(sample_resume_text)
        assert "header" in sections

    def test_get_section_names(self, classifier, sample_resume_text):
        names = classifier.get_section_names(sample_resume_text)
        assert isinstance(names, list)
        assert len(names) > 0

    def test_has_section(self, classifier):
        text = "SKILLS\nPython, Java\n\nEDUCATION\nBS CS Stanford"
        assert classifier.has_section(text, "skills") is True
        assert classifier.has_section(text, "volunteer") is False

    def test_get_section_content(self, classifier):
        text = "SKILLS\nPython, Java, React\n\nEDUCATION\nBS CS Stanford"
        content = classifier.get_section(text, "skills")
        assert "Python" in content

    def test_empty_text(self, classifier):
        sections = classifier.classify("")
        assert isinstance(sections, dict)

    def test_case_insensitive(self, classifier):
        text = "Work Experience\nSoftware Engineer at Google"
        sections = classifier.classify(text)
        assert "experience" in sections
