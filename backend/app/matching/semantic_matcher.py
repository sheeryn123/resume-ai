import logging
from functools import lru_cache
from typing import List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)

_model_cache = {}


class SemanticMatcher:
    """Semantic similarity matching using sentence-transformers."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            if self.model_name not in _model_cache:
                try:
                    from sentence_transformers import SentenceTransformer
                    _model_cache[self.model_name] = SentenceTransformer(self.model_name)
                    logger.info(f"Loaded sentence-transformer model: {self.model_name}")
                except Exception as e:
                    logger.warning(f"Could not load sentence-transformer model: {e}")
                    return None
            self._model = _model_cache[self.model_name]
        return self._model

    def encode(self, text: str) -> Optional[List[float]]:
        if not text or not self.model:
            return None
        try:
            embedding = self.model.encode(text, convert_to_numpy=True, show_progress_bar=False)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Encoding error: {e}")
            return None

    def encode_batch(self, texts: List[str]) -> List[Optional[List[float]]]:
        if not texts or not self.model:
            return [None] * len(texts)
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False, batch_size=32)
            return [emb.tolist() for emb in embeddings]
        except Exception as e:
            logger.error(f"Batch encoding error: {e}")
            return [None] * len(texts)

    def compute_similarity(self, embedding_a: List[float], embedding_b: List[float]) -> float:
        if embedding_a is None or embedding_b is None:
            return 0.0

        a = np.array(embedding_a)
        b = np.array(embedding_b)

        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)

        if norm_a == 0 or norm_b == 0:
            return 0.0

        cosine_sim = np.dot(a, b) / (norm_a * norm_b)
        return float(max(0.0, min(1.0, cosine_sim)))

    def match_texts(self, text_a: str, text_b: str) -> float:
        emb_a = self.encode(text_a)
        emb_b = self.encode(text_b)
        return self.compute_similarity(emb_a, emb_b)

    def rank_by_similarity(
        self, query_text: str, candidate_texts: List[str]
    ) -> List[Tuple[int, float]]:
        if not candidate_texts:
            return []

        query_emb = self.encode(query_text)
        if query_emb is None:
            return [(i, 0.0) for i in range(len(candidate_texts))]

        candidate_embs = self.encode_batch(candidate_texts)
        scores = []
        for i, emb in enumerate(candidate_embs):
            similarity = self.compute_similarity(query_emb, emb)
            scores.append((i, similarity))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores

    def compute_section_similarities(
        self,
        jd_text: str,
        resume_sections: dict,
    ) -> dict:
        jd_emb = self.encode(jd_text)
        if jd_emb is None:
            return {section: 0.0 for section in resume_sections}

        results = {}
        for section_name, section_text in resume_sections.items():
            if not section_text:
                results[section_name] = 0.0
                continue
            section_emb = self.encode(section_text)
            results[section_name] = self.compute_similarity(jd_emb, section_emb)

        return results

    @staticmethod
    def combine_text_for_embedding(
        skills: List[str],
        experience_descriptions: List[str],
        summary: str = "",
    ) -> str:
        parts = []
        if summary:
            parts.append(summary)
        if skills:
            parts.append("Skills: " + ", ".join(skills))
        if experience_descriptions:
            parts.append("Experience: " + " ".join(experience_descriptions))
        return " ".join(parts)
