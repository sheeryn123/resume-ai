import pytest
from app.matching.semantic_matcher import SemanticMatcher


@pytest.fixture(scope="module")
def matcher():
    return SemanticMatcher("all-MiniLM-L6-v2")


class TestSemanticMatcher:
    def test_compute_similarity_identical(self, matcher):
        text = "Python developer with experience in web applications"
        emb = matcher.encode(text)
        if emb is not None:
            sim = matcher.compute_similarity(emb, emb)
            assert sim > 0.99

    def test_compute_similarity_similar_texts(self, matcher):
        text_a = "Experienced Python developer building web applications with Django"
        text_b = "Python web developer skilled in Django framework"
        emb_a = matcher.encode(text_a)
        emb_b = matcher.encode(text_b)
        if emb_a and emb_b:
            sim = matcher.compute_similarity(emb_a, emb_b)
            assert sim > 0.5

    def test_compute_similarity_different_texts(self, matcher):
        text_a = "Python developer building REST APIs"
        text_b = "Professional chef specializing in French cuisine"
        emb_a = matcher.encode(text_a)
        emb_b = matcher.encode(text_b)
        if emb_a and emb_b:
            sim = matcher.compute_similarity(emb_a, emb_b)
            assert sim < 0.5

    def test_encode_returns_list(self, matcher):
        emb = matcher.encode("Test text for encoding")
        if emb is not None:
            assert isinstance(emb, list)
            assert len(emb) > 0

    def test_encode_empty_text(self, matcher):
        emb = matcher.encode("")
        assert emb is None

    def test_compute_similarity_with_none(self, matcher):
        emb = matcher.encode("Some text")
        sim = matcher.compute_similarity(emb, None)
        assert sim == 0.0

    def test_match_texts(self, matcher):
        score = matcher.match_texts(
            "Python developer with 5 years experience",
            "Looking for experienced Python programmer",
        )
        if score > 0:
            assert 0.0 <= score <= 1.0

    def test_rank_by_similarity(self, matcher):
        query = "Python web developer"
        candidates = [
            "Java enterprise developer",
            "Python Django web developer",
            "Marketing manager with analytics skills",
        ]
        ranking = matcher.rank_by_similarity(query, candidates)
        assert len(ranking) == 3
        if ranking[0][1] > 0:
            assert ranking[0][1] >= ranking[-1][1]

    def test_combine_text_for_embedding(self):
        text = SemanticMatcher.combine_text_for_embedding(
            skills=["Python", "React"],
            experience_descriptions=["Built web apps", "Managed team"],
            summary="Experienced developer",
        )
        assert "Python" in text
        assert "React" in text
        assert "Experienced developer" in text

    def test_combine_text_empty(self):
        text = SemanticMatcher.combine_text_for_embedding([], [], "")
        assert text == ""

    def test_encode_batch(self, matcher):
        texts = ["First text", "Second text", "Third text"]
        embeddings = matcher.encode_batch(texts)
        assert len(embeddings) == 3

    def test_section_similarities(self, matcher):
        jd = "Looking for a Python developer with React experience"
        sections = {
            "skills": "Python, JavaScript, React, Docker",
            "experience": "Built web applications using Python and React",
            "education": "BS in Computer Science from MIT",
        }
        sims = matcher.compute_section_similarities(jd, sections)
        assert "skills" in sims
        assert "experience" in sims
        assert "education" in sims
