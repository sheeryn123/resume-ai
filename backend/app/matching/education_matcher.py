import re
from typing import Any, Dict, List, Optional


class EducationMatcher:
    """Match candidate education against job requirements."""

    DEGREE_HIERARCHY = {
        "high school": 0,
        "diploma": 1,
        "associate": 2,
        "bachelor": 3,
        "b.s.": 3,
        "b.a.": 3,
        "b.sc": 3,
        "b.tech": 3,
        "b.e.": 3,
        "bs": 3,
        "ba": 3,
        "bsc": 3,
        "btech": 3,
        "master": 4,
        "m.s.": 4,
        "m.a.": 4,
        "m.sc": 4,
        "m.tech": 4,
        "m.e.": 4,
        "ms": 4,
        "ma": 4,
        "msc": 4,
        "mtech": 4,
        "mba": 4,
        "ph.d": 5,
        "phd": 5,
        "doctorate": 5,
        "doctor": 5,
    }

    FIELD_GROUPS = {
        "computer_science": [
            "computer science", "cs", "computing", "informatics",
            "software engineering", "computer engineering",
            "information technology", "it",
        ],
        "engineering": [
            "engineering", "electrical engineering", "mechanical engineering",
            "civil engineering", "chemical engineering", "aerospace engineering",
            "biomedical engineering", "industrial engineering",
        ],
        "data_science": [
            "data science", "statistics", "mathematics", "applied mathematics",
            "data analytics", "machine learning", "artificial intelligence",
        ],
        "business": [
            "business", "business administration", "management",
            "finance", "accounting", "economics", "marketing",
            "mba", "commerce",
        ],
        "design": [
            "design", "graphic design", "ux design", "ui design",
            "interaction design", "visual design", "industrial design",
        ],
        "science": [
            "physics", "chemistry", "biology", "biotechnology",
            "life sciences", "environmental science",
        ],
    }

    def match(
        self,
        candidate_education: Optional[List[Dict[str, Any]]],
        required_education: Optional[str],
        preferred_education: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not required_education and not preferred_education:
            return {
                "score": 0.8,
                "reason": "No education requirement specified",
                "details": {},
            }

        if not candidate_education:
            return {
                "score": 0.3,
                "reason": "No education data found on resume",
                "details": {},
            }

        highest_degree = self._get_highest_degree(candidate_education)
        candidate_fields = self._extract_fields(candidate_education)
        candidate_level = self._get_degree_level(highest_degree)

        degree_score = 0.0
        degree_reason = ""
        field_score = 0.0
        field_reason = ""

        if required_education:
            required_level = self._parse_requirement_level(required_education)
            required_field_group = self._identify_field_group(required_education)

            if candidate_level >= required_level:
                degree_score = 1.0
                degree_reason = "Meets or exceeds education level requirement"
                if candidate_level > required_level:
                    degree_score = 1.0
                    degree_reason = "Exceeds education level requirement"
            elif candidate_level == required_level - 1:
                degree_score = 0.7
                degree_reason = "One level below requirement"
            else:
                diff = required_level - candidate_level
                degree_score = max(0.2, 1.0 - diff * 0.25)
                degree_reason = f"Below requirement by {diff} levels"

            if required_field_group:
                field_match = self._match_field(candidate_fields, required_field_group)
                field_score = field_match["score"]
                field_reason = field_match["reason"]
            else:
                field_score = 0.8
                field_reason = "No specific field requirement"
        else:
            degree_score = 0.8
            degree_reason = "No degree level required"
            field_score = 0.8
            field_reason = "No field requirement"

        preferred_bonus = 0.0
        if preferred_education:
            pref_level = self._parse_requirement_level(preferred_education)
            pref_field = self._identify_field_group(preferred_education)

            if candidate_level >= pref_level:
                preferred_bonus += 0.05
            if pref_field:
                pref_match = self._match_field(candidate_fields, pref_field)
                if pref_match["score"] > 0.7:
                    preferred_bonus += 0.05

        overall = 0.6 * degree_score + 0.4 * field_score + preferred_bonus
        overall = min(1.0, overall)

        return {
            "score": round(overall, 4),
            "degree_score": round(degree_score, 4),
            "field_score": round(field_score, 4),
            "degree_reason": degree_reason,
            "field_reason": field_reason,
            "candidate_degree": highest_degree,
            "candidate_fields": candidate_fields,
            "details": {
                "highest_degree": highest_degree,
                "degree_level": candidate_level,
                "fields": candidate_fields,
            },
        }

    def _get_highest_degree(self, education: List[Dict[str, Any]]) -> str:
        highest = ""
        highest_level = -1

        for edu in education:
            degree = edu.get("degree", "")
            level = self._get_degree_level(degree)
            if level > highest_level:
                highest_level = level
                highest = degree

        return highest

    def _get_degree_level(self, degree: str) -> int:
        if not degree:
            return 0

        degree_lower = degree.lower().strip()

        for key, level in sorted(self.DEGREE_HIERARCHY.items(), key=lambda x: -len(x[0])):
            if key in degree_lower:
                return level

        return 1

    def _parse_requirement_level(self, requirement: str) -> int:
        req_lower = requirement.lower().strip()

        for key, level in sorted(self.DEGREE_HIERARCHY.items(), key=lambda x: -len(x[0])):
            if key in req_lower:
                return level

        return 3

    def _extract_fields(self, education: List[Dict[str, Any]]) -> List[str]:
        fields = []
        for edu in education:
            if edu.get("field"):
                fields.append(edu["field"].lower())
            if edu.get("degree"):
                degree = edu["degree"].lower()
                in_match = re.search(r"(?:in|of)\s+(.+)", degree)
                if in_match:
                    fields.append(in_match.group(1).strip())
        return fields

    def _identify_field_group(self, text: str) -> Optional[str]:
        text_lower = text.lower()
        for group_name, terms in self.FIELD_GROUPS.items():
            for term in terms:
                if term in text_lower:
                    return group_name
        return None

    def _match_field(
        self, candidate_fields: List[str], required_group: str
    ) -> Dict[str, Any]:
        if not candidate_fields:
            return {"score": 0.5, "reason": "No field information found"}

        required_terms = self.FIELD_GROUPS.get(required_group, [])

        for field in candidate_fields:
            for term in required_terms:
                if term in field or field in term:
                    return {"score": 1.0, "reason": f"Field matches: {field}"}

        for field in candidate_fields:
            for group_name, terms in self.FIELD_GROUPS.items():
                if group_name == required_group:
                    continue
                for term in terms:
                    if term in field:
                        related_groups = self._get_related_groups(required_group)
                        if group_name in related_groups:
                            return {
                                "score": 0.7,
                                "reason": f"Related field: {field} (in {group_name})",
                            }

        return {"score": 0.4, "reason": "Field does not match requirement"}

    def _get_related_groups(self, group: str) -> set:
        relations = {
            "computer_science": {"engineering", "data_science"},
            "engineering": {"computer_science", "science"},
            "data_science": {"computer_science", "science"},
            "business": {"design"},
            "design": {"business", "computer_science"},
            "science": {"engineering", "data_science"},
        }
        return relations.get(group, set())
