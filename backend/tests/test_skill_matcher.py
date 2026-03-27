import pytest
from app.matching.skill_matcher import SkillMatcher
from app.nlp.skill_taxonomy import SkillTaxonomy


@pytest.fixture
def taxonomy():
    return SkillTaxonomy()


@pytest.fixture
def matcher(taxonomy):
    return SkillMatcher(taxonomy)


class TestSkillMatcher:
    def test_perfect_match(self, matcher):
        candidate = [{"name": "Python"}, {"name": "React"}, {"name": "Docker"}]
        required = ["Python", "React", "Docker"]
        result = matcher.match(candidate, required)
        assert result["score"] > 0.9
        assert len(result["missing_required"]) == 0

    def test_partial_match(self, matcher):
        candidate = [{"name": "Python"}, {"name": "React"}]
        required = ["Python", "React", "Docker", "Kubernetes"]
        result = matcher.match(candidate, required)
        assert 0.3 < result["score"] < 0.9
        assert "Docker" in result["missing_required"]

    def test_no_match(self, matcher):
        candidate = [{"name": "Java"}, {"name": "Spring Boot"}]
        required = ["Python", "React", "Docker"]
        result = matcher.match(candidate, required)
        assert result["score"] < 0.5

    def test_empty_requirements(self, matcher):
        candidate = [{"name": "Python"}, {"name": "React"}]
        result = matcher.match(candidate, [], [])
        assert result["score"] == 1.0

    def test_empty_candidate_skills(self, matcher):
        result = matcher.match([], ["Python", "React"])
        assert result["score"] < 0.3
        assert len(result["missing_required"]) == 2

    def test_preferred_skills_bonus(self, matcher):
        candidate = [{"name": "Python"}, {"name": "React"}, {"name": "TypeScript"}]
        required = ["Python", "React"]
        preferred = ["TypeScript", "GraphQL"]
        result = matcher.match(candidate, required, preferred)
        assert result["score"] > 0.8

    def test_synonym_matching(self, matcher):
        candidate = [{"name": "js"}]
        required = ["JavaScript"]
        result = matcher.match(candidate, required)
        assert len(result["matched_required"]) > 0

    def test_matched_and_missing_lists(self, matcher):
        candidate = [{"name": "Python"}, {"name": "Docker"}]
        required = ["Python", "React", "Docker"]
        result = matcher.match(candidate, required)
        assert "Python" in result["matched_required"]
        assert "Docker" in result["matched_required"]
        assert "React" in result["missing_required"]

    def test_extra_skills(self, matcher):
        candidate = [{"name": "Python"}, {"name": "Go"}, {"name": "Rust"}]
        required = ["Python"]
        result = matcher.match(candidate, required)
        assert len(result["extra_skills"]) >= 1

    def test_skill_gap_analysis(self, matcher):
        candidate = [{"name": "Python"}, {"name": "React"}]
        required = ["Python", "React", "Kubernetes", "Docker"]
        gap = matcher.compute_skill_gap(candidate, required)
        assert gap["coverage"] == 0.5
        assert len(gap["missing_skills"]) == 2
        assert len(gap["recommendations"]) == 2


class TestSkillTaxonomy:
    def test_match_exact(self, taxonomy):
        result = taxonomy.match_skill("Python")
        assert result is not None
        assert result[0] == "Python"

    def test_match_synonym(self, taxonomy):
        result = taxonomy.match_skill("js")
        assert result is not None
        assert result[0] == "JavaScript"

    def test_match_case_insensitive(self, taxonomy):
        result = taxonomy.match_skill("python")
        assert result is not None
        assert result[0] == "Python"

    def test_match_unknown(self, taxonomy):
        result = taxonomy.match_skill("UnknownTech123")
        assert result is None

    def test_get_category(self, taxonomy):
        cat = taxonomy.get_category("Python")
        assert cat == "Programming Languages"

    def test_get_related_skills(self, taxonomy):
        related = taxonomy.get_related_skills("Python")
        assert len(related) > 0
        assert "Python" not in related

    def test_find_skills_in_text(self, taxonomy):
        text = "Experience with Python, React, and Docker for building web apps"
        skills = taxonomy.find_skills(text)
        skill_names = [s[0] for s in skills]
        assert "Python" in skill_names
        assert "React" in skill_names
        assert "Docker" in skill_names

    def test_calculate_skill_similarity(self, taxonomy):
        sim = taxonomy.calculate_skill_similarity(
            ["Python", "React", "Docker"],
            ["Python", "React", "Kubernetes"],
        )
        assert 0.3 < sim < 1.0

    def test_get_all_categories(self, taxonomy):
        cats = taxonomy.get_all_categories()
        assert "Programming Languages" in cats
        assert "Databases" in cats

    def test_get_skills_in_category(self, taxonomy):
        skills = taxonomy.get_skills_in_category("Programming Languages")
        assert "Python" in skills
        assert "JavaScript" in skills
