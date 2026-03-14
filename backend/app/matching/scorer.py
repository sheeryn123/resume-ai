from typing import Any, Dict, List, Optional

from app.matching.semantic_matcher import SemanticMatcher
from app.matching.skill_matcher import SkillMatcher
from app.matching.experience_matcher import ExperienceMatcher
from app.matching.education_matcher import EducationMatcher
from app.nlp.skill_taxonomy import SkillTaxonomy


DEFAULT_WEIGHTS = {
    "semantic": 0.25,
    "skills": 0.30,
    "experience": 0.25,
    "education": 0.10,
    "certifications": 0.10,
}


class Scorer:
    """Weighted rubric scoring engine that combines all matching components."""

    def __init__(
        self,
        semantic_matcher: SemanticMatcher = None,
        skill_taxonomy: SkillTaxonomy = None,
        model_name: str = "all-MiniLM-L6-v2",
    ):
        self.semantic_matcher = semantic_matcher or SemanticMatcher(model_name)
        taxonomy = skill_taxonomy or SkillTaxonomy()
        self.skill_matcher = SkillMatcher(taxonomy)
        self.experience_matcher = ExperienceMatcher()
        self.education_matcher = EducationMatcher()

    def score_candidate(
        self,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any],
        weights: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        w = self._normalize_weights(weights or job_data.get("scoring_weights") or DEFAULT_WEIGHTS)

        semantic_result = self._score_semantic(resume_data, job_data)
        skill_result = self._score_skills(resume_data, job_data)
        experience_result = self._score_experience(resume_data, job_data)
        education_result = self._score_education(resume_data, job_data)
        cert_result = self._score_certifications(resume_data, job_data)

        overall = (
            w["semantic"] * semantic_result["score"]
            + w["skills"] * skill_result["score"]
            + w["experience"] * experience_result["score"]
            + w["education"] * education_result["score"]
            + w["certifications"] * cert_result["score"]
        )

        overall_pct = round(overall * 100, 2)
        recommendation = self._get_recommendation(overall_pct)

        return {
            "overall_score": overall_pct,
            "semantic_score": round(semantic_result["score"] * 100, 2),
            "skill_score": round(skill_result["score"] * 100, 2),
            "experience_score": round(experience_result["score"] * 100, 2),
            "education_score": round(education_result["score"] * 100, 2),
            "certification_score": round(cert_result["score"] * 100, 2),
            "weights_applied": w,
            "matched_skills": skill_result.get("matched_required", []) + skill_result.get("matched_preferred", []),
            "missing_skills": skill_result.get("missing_required", []),
            "recommendation": recommendation,
            "score_breakdown": {
                "semantic": semantic_result,
                "skills": skill_result,
                "experience": experience_result,
                "education": education_result,
                "certifications": cert_result,
            },
        }

    def rank_candidates(
        self,
        resumes: List[Dict[str, Any]],
        job_data: Dict[str, Any],
        weights: Optional[Dict[str, float]] = None,
    ) -> List[Dict[str, Any]]:
        scored = []
        for resume in resumes:
            result = self.score_candidate(resume, job_data, weights)
            result["resume_id"] = resume.get("id")
            result["candidate_name"] = resume.get("candidate_name")
            result["candidate_email"] = resume.get("candidate_email")
            scored.append(result)

        scored.sort(key=lambda x: x["overall_score"], reverse=True)

        for rank, item in enumerate(scored, 1):
            item["rank"] = rank

        return scored

    def _score_semantic(self, resume_data: Dict, job_data: Dict) -> Dict[str, Any]:
        resume_embedding = resume_data.get("embedding")
        job_embedding = job_data.get("embedding")

        if resume_embedding and job_embedding:
            score = self.semantic_matcher.compute_similarity(resume_embedding, job_embedding)
            return {"score": score, "method": "embedding_similarity"}

        resume_text = self._build_resume_text(resume_data)
        job_text = self._build_job_text(job_data)

        if resume_text and job_text:
            score = self.semantic_matcher.match_texts(resume_text, job_text)
            return {"score": score, "method": "text_similarity"}

        return {"score": 0.5, "method": "fallback"}

    def _score_skills(self, resume_data: Dict, job_data: Dict) -> Dict[str, Any]:
        candidate_skills = resume_data.get("skills", [])
        required_skills = job_data.get("required_skills", [])
        preferred_skills = job_data.get("preferred_skills", [])

        return self.skill_matcher.match(candidate_skills, required_skills, preferred_skills)

    def _score_experience(self, resume_data: Dict, job_data: Dict) -> Dict[str, Any]:
        return self.experience_matcher.match(
            candidate_years=resume_data.get("years_of_experience"),
            candidate_level=resume_data.get("experience_level"),
            candidate_experience=resume_data.get("experience"),
            required_min_years=job_data.get("min_experience_years"),
            required_max_years=job_data.get("max_experience_years"),
            required_level=job_data.get("experience_level"),
        )

    def _score_education(self, resume_data: Dict, job_data: Dict) -> Dict[str, Any]:
        return self.education_matcher.match(
            candidate_education=resume_data.get("education"),
            required_education=job_data.get("required_education"),
            preferred_education=job_data.get("preferred_education"),
        )

    def _score_certifications(self, resume_data: Dict, job_data: Dict) -> Dict[str, Any]:
        candidate_certs = resume_data.get("certifications", [])
        required_certs = job_data.get("required_certifications", [])

        if not required_certs:
            bonus = min(0.2, len(candidate_certs) * 0.05)
            return {"score": 0.8 + bonus, "matched": [], "missing": [], "reason": "No certifications required"}

        candidate_cert_names = set()
        for cert in candidate_certs:
            name = cert.get("name", cert) if isinstance(cert, dict) else cert
            candidate_cert_names.add(name.lower().strip())

        matched = []
        missing = []

        for req_cert in required_certs:
            req_lower = req_cert.lower().strip()
            found = False
            for cc in candidate_cert_names:
                if req_lower in cc or cc in req_lower:
                    found = True
                    matched.append(req_cert)
                    break
            if not found:
                missing.append(req_cert)

        score = len(matched) / len(required_certs) if required_certs else 1.0

        return {
            "score": round(score, 4),
            "matched": matched,
            "missing": missing,
            "reason": f"Matched {len(matched)}/{len(required_certs)} required certifications",
        }

    def _normalize_weights(self, weights: Dict[str, float]) -> Dict[str, float]:
        normalized = {}
        for key in DEFAULT_WEIGHTS:
            normalized[key] = weights.get(key, DEFAULT_WEIGHTS[key])

        total = sum(normalized.values())
        if total > 0 and abs(total - 1.0) > 0.001:
            normalized = {k: v / total for k, v in normalized.items()}

        return {k: round(v, 4) for k, v in normalized.items()}

    def _build_resume_text(self, resume_data: Dict) -> str:
        parts = []
        if resume_data.get("summary"):
            parts.append(resume_data["summary"])

        skills = resume_data.get("skills", [])
        skill_names = []
        for s in skills:
            if isinstance(s, dict):
                skill_names.append(s.get("name", ""))
            else:
                skill_names.append(str(s))
        if skill_names:
            parts.append("Skills: " + ", ".join(skill_names))

        for exp in resume_data.get("experience", []):
            exp_parts = []
            if exp.get("title"):
                exp_parts.append(exp["title"])
            if exp.get("company"):
                exp_parts.append(f"at {exp['company']}")
            if exp.get("description"):
                exp_parts.append(exp["description"])
            if exp_parts:
                parts.append(" ".join(exp_parts))

        return " ".join(parts)

    def _build_job_text(self, job_data: Dict) -> str:
        parts = []
        if job_data.get("title"):
            parts.append(job_data["title"])
        if job_data.get("description"):
            parts.append(job_data["description"])

        skills = job_data.get("required_skills", [])
        if skills:
            parts.append("Required skills: " + ", ".join(skills))

        pref_skills = job_data.get("preferred_skills", [])
        if pref_skills:
            parts.append("Preferred skills: " + ", ".join(pref_skills))

        responsibilities = job_data.get("responsibilities", [])
        if responsibilities:
            parts.append("Responsibilities: " + ". ".join(responsibilities))

        return " ".join(parts)

    def _get_recommendation(self, score: float) -> str:
        if score >= 85:
            return "strong_match"
        elif score >= 70:
            return "good_match"
        elif score >= 55:
            return "moderate_match"
        elif score >= 40:
            return "weak_match"
        else:
            return "poor_match"
