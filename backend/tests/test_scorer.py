import pytest
from app.matching.scorer import Scorer, DEFAULT_WEIGHTS
from app.matching.experience_matcher import ExperienceMatcher
from app.matching.education_matcher import EducationMatcher


@pytest.fixture
def scorer():
    return Scorer(model_name="all-MiniLM-L6-v2")


class TestScorer:
    def test_score_candidate(self, scorer, sample_job_data):
        resume_data = {
            "id": 1,
            "candidate_name": "John Smith",
            "candidate_email": "john@test.com",
            "summary": "Experienced Python developer",
            "skills": [
                {"name": "Python", "category": "Programming Languages"},
                {"name": "React", "category": "Web Frameworks"},
                {"name": "PostgreSQL", "category": "Databases"},
                {"name": "Docker", "category": "DevOps & Infrastructure"},
                {"name": "AWS", "category": "Cloud Platforms"},
            ],
            "experience": [
                {"title": "Senior Software Engineer", "company": "Google",
                 "duration_months": 48, "description": "Built microservices"},
            ],
            "education": [
                {"degree": "Master of Science in Computer Science", "institution": "Stanford"},
            ],
            "certifications": [{"name": "AWS Certified Solutions Architect"}],
            "years_of_experience": 8.0,
            "experience_level": "senior",
        }

        result = scorer.score_candidate(resume_data, sample_job_data)
        assert "overall_score" in result
        assert 0 <= result["overall_score"] <= 100
        assert result["recommendation"] in [
            "strong_match", "good_match", "moderate_match", "weak_match", "poor_match"
        ]

    def test_rank_candidates(self, scorer, sample_job_data):
        resumes = [
            {
                "id": 1, "candidate_name": "Alice",
                "skills": [{"name": "Python"}, {"name": "React"}, {"name": "Docker"},
                           {"name": "AWS"}, {"name": "PostgreSQL"}],
                "experience": [{"title": "Senior Engineer", "duration_months": 60}],
                "education": [{"degree": "BS Computer Science"}],
                "certifications": [{"name": "AWS Certified Solutions Architect"}],
                "years_of_experience": 7.0,
                "experience_level": "senior",
                "summary": "Full-stack developer",
            },
            {
                "id": 2, "candidate_name": "Bob",
                "skills": [{"name": "Java"}, {"name": "Spring Boot"}],
                "experience": [{"title": "Junior Developer", "duration_months": 12}],
                "education": [{"degree": "BS Information Technology"}],
                "certifications": [],
                "years_of_experience": 1.0,
                "experience_level": "junior",
                "summary": "Java developer",
            },
        ]

        ranked = scorer.rank_candidates(resumes, sample_job_data)
        assert len(ranked) == 2
        assert ranked[0]["rank"] == 1
        assert ranked[1]["rank"] == 2
        assert ranked[0]["overall_score"] >= ranked[1]["overall_score"]
        assert ranked[0]["candidate_name"] == "Alice"

    def test_normalize_weights(self, scorer):
        weights = {"semantic": 0.5, "skills": 0.5, "experience": 0.5, "education": 0.5, "certifications": 0.5}
        normalized = scorer._normalize_weights(weights)
        total = sum(normalized.values())
        assert abs(total - 1.0) < 0.01

    def test_default_weights(self, scorer):
        normalized = scorer._normalize_weights(DEFAULT_WEIGHTS)
        total = sum(normalized.values())
        assert abs(total - 1.0) < 0.01

    def test_recommendation_thresholds(self, scorer):
        assert scorer._get_recommendation(90) == "strong_match"
        assert scorer._get_recommendation(75) == "good_match"
        assert scorer._get_recommendation(60) == "moderate_match"
        assert scorer._get_recommendation(45) == "weak_match"
        assert scorer._get_recommendation(30) == "poor_match"

    def test_score_with_custom_weights(self, scorer, sample_job_data):
        resume_data = {
            "id": 1,
            "skills": [{"name": "Python"}],
            "experience": [],
            "education": [],
            "certifications": [],
            "years_of_experience": 0,
            "experience_level": "junior",
            "summary": "",
        }

        weights = {"semantic": 0.0, "skills": 1.0, "experience": 0.0, "education": 0.0, "certifications": 0.0}
        result = scorer.score_candidate(resume_data, sample_job_data, weights)
        assert "overall_score" in result


class TestExperienceMatcher:
    def test_within_range(self):
        matcher = ExperienceMatcher()
        result = matcher.match(7, "senior", [], 5, 10, "senior")
        assert result["score"] > 0.8

    def test_below_minimum(self):
        matcher = ExperienceMatcher()
        result = matcher.match(2, "junior", [], 5, 10, "senior")
        assert result["score"] < 0.7

    def test_above_maximum(self):
        matcher = ExperienceMatcher()
        result = matcher.match(15, "lead", [], 5, 10, "senior")
        assert result["score"] > 0.5

    def test_exact_level_match(self):
        matcher = ExperienceMatcher()
        result = matcher.match(7, "senior", [], 5, None, "senior")
        assert result["component_scores"]["level"] == 1.0

    def test_no_requirements(self):
        matcher = ExperienceMatcher()
        result = matcher.match(5, "mid", [], None, None, None)
        assert result["score"] > 0

    def test_no_candidate_data(self):
        matcher = ExperienceMatcher()
        result = matcher.match(None, None, None, 5, 10, "senior")
        assert result["score"] > 0


class TestEducationMatcher:
    def test_meets_requirement(self):
        matcher = EducationMatcher()
        education = [{"degree": "Master of Science in Computer Science", "institution": "MIT"}]
        result = matcher.match(education, "Bachelor in Computer Science")
        assert result["score"] > 0.7

    def test_exceeds_requirement(self):
        matcher = EducationMatcher()
        education = [{"degree": "Ph.D in Computer Science"}]
        result = matcher.match(education, "Bachelor in Computer Science")
        assert result["score"] > 0.7

    def test_below_requirement(self):
        matcher = EducationMatcher()
        education = [{"degree": "Associate in IT"}]
        result = matcher.match(education, "Master in Computer Science")
        assert result["score"] < 0.7

    def test_no_education_data(self):
        matcher = EducationMatcher()
        result = matcher.match(None, "Bachelor in CS")
        assert result["score"] < 0.5

    def test_no_requirement(self):
        matcher = EducationMatcher()
        education = [{"degree": "BS Computer Science"}]
        result = matcher.match(education, None)
        assert result["score"] > 0.7

    def test_field_matching(self):
        matcher = EducationMatcher()
        education = [{"degree": "BS", "field": "Computer Science"}]
        result = matcher.match(education, "Bachelor in Computer Science")
        assert result["score"] > 0.5
