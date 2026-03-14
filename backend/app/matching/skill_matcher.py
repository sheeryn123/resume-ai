from typing import Any, Dict, List, Set, Tuple

from app.nlp.skill_taxonomy import SkillTaxonomy


class SkillMatcher:
    """Match candidate skills against job requirements using the skill taxonomy."""

    def __init__(self, taxonomy: SkillTaxonomy = None):
        self.taxonomy = taxonomy or SkillTaxonomy()

    def match(
        self,
        candidate_skills: List[Dict[str, Any]],
        required_skills: List[str],
        preferred_skills: List[str] = None,
    ) -> Dict[str, Any]:
        if not required_skills and not preferred_skills:
            return {
                "score": 1.0,
                "matched_required": [],
                "missing_required": [],
                "matched_preferred": [],
                "missing_preferred": [],
                "extra_skills": [s.get("name", s) if isinstance(s, dict) else s for s in candidate_skills],
                "detail": {},
            }

        candidate_canonical = set()
        candidate_categories = set()
        for skill in candidate_skills:
            name = skill.get("name", skill) if isinstance(skill, dict) else skill
            result = self.taxonomy.match_skill(name)
            if result:
                candidate_canonical.add(result[0].lower())
                candidate_categories.add(result[1])
            else:
                candidate_canonical.add(name.lower())

        matched_required = []
        missing_required = []
        req_details = {}

        for req_skill in (required_skills or []):
            found, match_type = self._find_match(req_skill, candidate_canonical, candidate_categories)
            if found:
                matched_required.append(req_skill)
                req_details[req_skill] = {"matched": True, "match_type": match_type}
            else:
                missing_required.append(req_skill)
                req_details[req_skill] = {"matched": False, "match_type": "none"}

        matched_preferred = []
        missing_preferred = []

        for pref_skill in (preferred_skills or []):
            found, match_type = self._find_match(pref_skill, candidate_canonical, candidate_categories)
            if found:
                matched_preferred.append(pref_skill)
            else:
                missing_preferred.append(pref_skill)

        required_count = len(required_skills or [])
        preferred_count = len(preferred_skills or [])

        if required_count > 0:
            required_score = len(matched_required) / required_count
        else:
            required_score = 1.0

        if preferred_count > 0:
            preferred_score = len(matched_preferred) / preferred_count
        else:
            preferred_score = 1.0

        score = 0.75 * required_score + 0.25 * preferred_score

        all_required_lower = {s.lower() for s in (required_skills or [])}
        all_preferred_lower = {s.lower() for s in (preferred_skills or [])}
        extra_skills = []
        for skill in candidate_skills:
            name = skill.get("name", skill) if isinstance(skill, dict) else skill
            canonical = self.taxonomy.get_canonical_name(name)
            if (canonical.lower() not in all_required_lower and
                canonical.lower() not in all_preferred_lower):
                extra_skills.append(name)

        return {
            "score": round(score, 4),
            "matched_required": matched_required,
            "missing_required": missing_required,
            "matched_preferred": matched_preferred,
            "missing_preferred": missing_preferred,
            "extra_skills": extra_skills,
            "required_match_rate": round(required_score, 4),
            "preferred_match_rate": round(preferred_score, 4),
            "detail": req_details,
        }

    def _find_match(
        self,
        skill_name: str,
        candidate_skills: Set[str],
        candidate_categories: Set[str],
    ) -> Tuple[bool, str]:
        result = self.taxonomy.match_skill(skill_name)
        if result:
            canonical, category = result
            if canonical.lower() in candidate_skills:
                return True, "exact"

            related = self.taxonomy.get_related_skills(skill_name)
            for rel in related:
                if rel.lower() in candidate_skills:
                    return True, "related"

            if category in candidate_categories:
                return False, "category_match"
        else:
            if skill_name.lower() in candidate_skills:
                return True, "exact"

            for cs in candidate_skills:
                if skill_name.lower() in cs or cs in skill_name.lower():
                    return True, "partial"

        return False, "none"

    def compute_skill_gap(
        self,
        candidate_skills: List[Dict[str, Any]],
        required_skills: List[str],
    ) -> Dict[str, Any]:
        result = self.match(candidate_skills, required_skills)

        gap_analysis = {
            "coverage": result["required_match_rate"],
            "missing_skills": result["missing_required"],
            "recommendations": [],
        }

        for missing in result["missing_required"]:
            related = self.taxonomy.get_related_skills(missing)
            candidate_names = {
                (s.get("name", s) if isinstance(s, dict) else s).lower()
                for s in candidate_skills
            }
            has_related = [r for r in related if r.lower() in candidate_names]
            if has_related:
                gap_analysis["recommendations"].append({
                    "skill": missing,
                    "related_skills_present": has_related,
                    "difficulty": "moderate",
                })
            else:
                gap_analysis["recommendations"].append({
                    "skill": missing,
                    "related_skills_present": [],
                    "difficulty": "significant",
                })

        return gap_analysis
