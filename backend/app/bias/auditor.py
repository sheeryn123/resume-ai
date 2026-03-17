import random
from typing import Any, Dict, List, Optional

from app.bias.anonymizer import Anonymizer
from app.bias.fairness_metrics import FairnessMetrics


class BiasAuditor:
    """Orchestrate bias detection and auditing for recruitment processes."""

    GENDER_NAME_HEURISTICS = {
        "male": [
            "james", "john", "robert", "michael", "william", "david", "richard",
            "joseph", "thomas", "charles", "daniel", "matthew", "anthony",
            "mark", "donald", "steven", "paul", "andrew", "joshua", "kenneth",
        ],
        "female": [
            "mary", "patricia", "jennifer", "linda", "barbara", "elizabeth",
            "susan", "jessica", "sarah", "karen", "nancy", "lisa", "betty",
            "margaret", "sandra", "ashley", "dorothy", "kimberly", "emily", "donna",
        ],
    }

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        self.anonymizer = Anonymizer(spacy_model)
        self.fairness = FairnessMetrics()

    def run_audit(
        self,
        match_results: List[Dict[str, Any]],
        protected_attribute: str,
        threshold: float = 0.8,
        score_threshold: float = 70.0,
    ) -> Dict[str, Any]:
        if not match_results:
            return {
                "audit_type": "recruitment_bias",
                "protected_attribute": protected_attribute,
                "total_candidates": 0,
                "demographic_parity": 1.0,
                "equalized_odds": 1.0,
                "disparate_impact_ratio": 1.0,
                "group_metrics": [],
                "flagged_issues": [],
                "recommendations": ["Insufficient data for audit."],
            }

        groups = self._assign_groups(match_results, protected_attribute)
        scores = [r.get("overall_score", 0) for r in match_results]

        audit_result = self.fairness.comprehensive_audit(
            scores=scores,
            groups=groups,
            threshold=score_threshold,
        )

        selection_rates = {}
        for g, m in audit_result["group_metrics"].items():
            selection_rates[g] = m["selection_rate"]

        di_ratio = 1.0
        if len(selection_rates) >= 2:
            rates = list(selection_rates.values())
            max_rate = max(rates)
            min_rate = min(rates)
            di_ratio = min_rate / max_rate if max_rate > 0 else 1.0

        group_metrics_list = []
        for group_name, metrics in audit_result["group_metrics"].items():
            group_metrics_list.append({
                "group_name": group_name,
                "total_count": metrics["total_count"],
                "selected_count": metrics["selected_count"],
                "selection_rate": metrics["selection_rate"],
                "average_score": metrics["average_score"],
                "score_std": metrics["score_std"],
            })

        return {
            "audit_type": "recruitment_bias",
            "protected_attribute": protected_attribute,
            "total_candidates": len(match_results),
            "demographic_parity": audit_result["demographic_parity"],
            "equalized_odds": audit_result.get("equalized_odds", 1.0),
            "disparate_impact_ratio": round(di_ratio, 4),
            "group_metrics": group_metrics_list,
            "flagged_issues": audit_result["flagged_issues"],
            "recommendations": audit_result["recommendations"],
        }

    def _assign_groups(
        self,
        match_results: List[Dict[str, Any]],
        attribute: str,
    ) -> List[str]:
        groups = []

        for result in match_results:
            candidate_name = result.get("candidate_name", "") or ""

            if attribute == "gender":
                group = self._infer_gender(candidate_name)
            elif attribute == "ethnicity":
                group = self._infer_ethnicity_placeholder()
            elif attribute == "age_group":
                years_exp = result.get("years_of_experience", 0) or 0
                group = self._infer_age_group(years_exp)
            else:
                group = "unknown"

            groups.append(group)

        return groups

    def _infer_gender(self, name: str) -> str:
        if not name:
            return "unknown"

        first_name = name.strip().split()[0].lower() if name.strip() else ""

        for gender, names in self.GENDER_NAME_HEURISTICS.items():
            if first_name in names:
                return gender

        return "unknown"

    def _infer_ethnicity_placeholder(self) -> str:
        groups = ["group_a", "group_b", "group_c"]
        return random.choice(groups)

    def _infer_age_group(self, years_experience: float) -> str:
        if years_experience < 3:
            return "early_career"
        elif years_experience < 8:
            return "mid_career"
        elif years_experience < 15:
            return "experienced"
        else:
            return "veteran"

    def anonymize_for_review(
        self,
        candidates: List[Dict[str, Any]],
        remove_name: bool = True,
        remove_email: bool = True,
        remove_phone: bool = True,
    ) -> List[Dict[str, Any]]:
        anonymized = []
        for i, candidate in enumerate(candidates):
            anon = dict(candidate)

            if remove_name:
                anon["candidate_name"] = f"Candidate {i + 1}"

            if remove_email:
                anon.pop("candidate_email", None)

            if remove_phone:
                anon.pop("candidate_phone", None)

            anon.pop("links", None)

            if "raw_text" in anon:
                result = self.anonymizer.anonymize_text(
                    anon["raw_text"],
                    remove_name=remove_name,
                    remove_email=remove_email,
                    remove_phone=remove_phone,
                )
                anon["raw_text"] = result["anonymized_text"]

            anonymized.append(anon)

        return anonymized

    def compare_scored_vs_anonymized(
        self,
        original_scores: List[Dict[str, Any]],
        anonymized_scores: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        if len(original_scores) != len(anonymized_scores):
            return {"error": "Score lists must be the same length"}

        score_diffs = []
        rank_changes = []

        for orig, anon in zip(original_scores, anonymized_scores):
            orig_score = orig.get("overall_score", 0)
            anon_score = anon.get("overall_score", 0)
            score_diffs.append(abs(orig_score - anon_score))

            orig_rank = orig.get("rank", 0)
            anon_rank = anon.get("rank", 0)
            rank_changes.append(abs(orig_rank - anon_rank))

        import numpy as np
        diffs = np.array(score_diffs)
        ranks = np.array(rank_changes)

        return {
            "avg_score_change": round(float(np.mean(diffs)), 2),
            "max_score_change": round(float(np.max(diffs)), 2),
            "avg_rank_change": round(float(np.mean(ranks)), 2),
            "max_rank_change": int(np.max(ranks)),
            "candidates_with_rank_change": int(np.sum(ranks > 0)),
            "significant_changes": int(np.sum(diffs > 5)),
            "bias_indicator": "potential_bias" if float(np.mean(diffs)) > 3 else "minimal_bias",
        }
