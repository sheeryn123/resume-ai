from typing import Any, Dict, List, Optional


class ExperienceMatcher:
    """Match candidate experience against job requirements."""

    LEVEL_RANGES = {
        "intern": (0, 1),
        "junior": (0, 2),
        "mid": (2, 5),
        "senior": (5, 10),
        "lead": (7, 15),
        "principal": (10, 20),
        "staff": (8, 20),
        "director": (10, 25),
        "vp": (12, 30),
    }

    LEVEL_HIERARCHY = {
        "intern": 0,
        "junior": 1,
        "mid": 2,
        "senior": 3,
        "lead": 4,
        "staff": 4,
        "principal": 5,
        "director": 6,
        "vp": 7,
    }

    def match(
        self,
        candidate_years: Optional[float],
        candidate_level: Optional[str],
        candidate_experience: Optional[List[Dict[str, Any]]],
        required_min_years: Optional[float],
        required_max_years: Optional[float],
        required_level: Optional[str],
    ) -> Dict[str, Any]:
        scores = {}
        details = {}

        years_score = self._match_years(
            candidate_years, required_min_years, required_max_years
        )
        scores["years"] = years_score["score"]
        details["years"] = years_score

        level_score = self._match_level(candidate_level, required_level)
        scores["level"] = level_score["score"]
        details["level"] = level_score

        relevance_score = self._assess_experience_relevance(candidate_experience)
        scores["relevance"] = relevance_score
        details["relevance"] = {"score": relevance_score}

        if required_min_years is not None or required_level is not None:
            overall = (
                0.45 * scores["years"]
                + 0.35 * scores["level"]
                + 0.20 * scores["relevance"]
            )
        else:
            overall = 0.5 * scores["relevance"] + 0.5 * min(1.0, (candidate_years or 0) / 5.0)

        return {
            "score": round(overall, 4),
            "component_scores": scores,
            "details": details,
            "candidate_years": candidate_years,
            "candidate_level": candidate_level,
        }

    def _match_years(
        self,
        candidate_years: Optional[float],
        min_years: Optional[float],
        max_years: Optional[float],
    ) -> Dict[str, Any]:
        if candidate_years is None:
            return {"score": 0.5, "reason": "No experience data available"}

        if min_years is None and max_years is None:
            normalized = min(1.0, candidate_years / 10.0)
            return {"score": normalized, "reason": "No requirements specified, scored on absolute experience"}

        if min_years is not None and max_years is not None:
            if min_years <= candidate_years <= max_years:
                return {"score": 1.0, "reason": "Within required range"}
            elif candidate_years < min_years:
                ratio = candidate_years / min_years if min_years > 0 else 0
                score = max(0.0, ratio * 0.8)
                gap = min_years - candidate_years
                return {
                    "score": round(score, 4),
                    "reason": f"Below minimum by {gap:.1f} years",
                    "gap_years": gap,
                }
            else:
                excess = candidate_years - max_years
                penalty = min(0.3, excess * 0.05)
                return {
                    "score": round(1.0 - penalty, 4),
                    "reason": f"Above maximum by {excess:.1f} years (slight overqualification penalty)",
                }
        elif min_years is not None:
            if candidate_years >= min_years:
                bonus = min(0.1, (candidate_years - min_years) * 0.02)
                return {"score": min(1.0, 1.0 + bonus), "reason": "Meets minimum requirement"}
            else:
                ratio = candidate_years / min_years if min_years > 0 else 0
                return {
                    "score": round(max(0.0, ratio * 0.8), 4),
                    "reason": f"Below minimum by {min_years - candidate_years:.1f} years",
                }
        else:
            if candidate_years <= max_years:
                return {"score": 1.0, "reason": "Within maximum range"}
            else:
                excess = candidate_years - max_years
                penalty = min(0.4, excess * 0.06)
                return {"score": round(1.0 - penalty, 4), "reason": "Exceeds maximum years"}

    def _match_level(
        self,
        candidate_level: Optional[str],
        required_level: Optional[str],
    ) -> Dict[str, Any]:
        if not required_level:
            return {"score": 0.8, "reason": "No level requirement specified"}

        if not candidate_level:
            return {"score": 0.5, "reason": "Candidate level not determined"}

        candidate_rank = self.LEVEL_HIERARCHY.get(candidate_level.lower(), -1)
        required_rank = self.LEVEL_HIERARCHY.get(required_level.lower(), -1)

        if candidate_rank == -1 or required_rank == -1:
            return {"score": 0.5, "reason": "Level not recognized"}

        diff = candidate_rank - required_rank

        if diff == 0:
            return {"score": 1.0, "reason": "Exact level match"}
        elif diff == 1:
            return {"score": 0.9, "reason": "One level above requirement"}
        elif diff == -1:
            return {"score": 0.7, "reason": "One level below requirement"}
        elif diff > 1:
            penalty = min(0.3, diff * 0.1)
            return {
                "score": round(0.85 - penalty, 4),
                "reason": f"Overqualified by {diff} levels",
            }
        else:
            penalty = min(0.5, abs(diff) * 0.2)
            return {
                "score": round(max(0.2, 0.7 - penalty), 4),
                "reason": f"Underqualified by {abs(diff)} levels",
            }

    def _assess_experience_relevance(
        self, experience: Optional[List[Dict[str, Any]]]
    ) -> float:
        if not experience:
            return 0.5

        relevance_indicators = 0
        total_positions = len(experience)

        for exp in experience:
            score = 0
            if exp.get("title"):
                score += 0.3
            if exp.get("company"):
                score += 0.2
            if exp.get("description") and len(exp["description"]) > 30:
                score += 0.3
            if exp.get("duration_months") and exp["duration_months"] > 6:
                score += 0.2
            relevance_indicators += score

        if total_positions == 0:
            return 0.5

        avg_quality = relevance_indicators / total_positions
        position_bonus = min(0.2, total_positions * 0.04)

        return min(1.0, avg_quality + position_bonus)
