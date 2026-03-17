import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


class FairnessMetrics:
    """Calculate fairness metrics for bias detection in recruitment."""

    @staticmethod
    def demographic_parity(
        group_selection_rates: Dict[str, float],
    ) -> float:
        if not group_selection_rates or len(group_selection_rates) < 2:
            return 1.0

        rates = list(group_selection_rates.values())
        max_rate = max(rates)
        min_rate = min(rates)

        if max_rate == 0:
            return 1.0

        return min_rate / max_rate

    @staticmethod
    def disparate_impact_ratio(
        protected_selection_rate: float,
        reference_selection_rate: float,
    ) -> float:
        if reference_selection_rate == 0:
            return 1.0 if protected_selection_rate == 0 else float("inf")
        return protected_selection_rate / reference_selection_rate

    @staticmethod
    def four_fifths_rule(
        group_selection_rates: Dict[str, float],
    ) -> Dict[str, Any]:
        if not group_selection_rates or len(group_selection_rates) < 2:
            return {"passes": True, "violations": [], "ratios": {}}

        max_rate_group = max(group_selection_rates, key=group_selection_rates.get)
        max_rate = group_selection_rates[max_rate_group]

        if max_rate == 0:
            return {"passes": True, "violations": [], "ratios": {}}

        violations = []
        ratios = {}

        for group, rate in group_selection_rates.items():
            ratio = rate / max_rate
            ratios[group] = round(ratio, 4)
            if ratio < 0.8 and group != max_rate_group:
                violations.append({
                    "group": group,
                    "selection_rate": round(rate, 4),
                    "reference_rate": round(max_rate, 4),
                    "ratio": round(ratio, 4),
                    "shortfall": round(0.8 - ratio, 4),
                })

        return {
            "passes": len(violations) == 0,
            "reference_group": max_rate_group,
            "violations": violations,
            "ratios": ratios,
        }

    @staticmethod
    def equalized_odds(
        group_true_positive_rates: Dict[str, float],
        group_false_positive_rates: Dict[str, float],
    ) -> float:
        if len(group_true_positive_rates) < 2:
            return 1.0

        tpr_values = list(group_true_positive_rates.values())
        fpr_values = list(group_false_positive_rates.values())

        tpr_diff = max(tpr_values) - min(tpr_values) if tpr_values else 0
        fpr_diff = max(fpr_values) - min(fpr_values) if fpr_values else 0

        return 1.0 - max(tpr_diff, fpr_diff)

    @staticmethod
    def statistical_parity_difference(
        group_selection_rates: Dict[str, float],
    ) -> float:
        if not group_selection_rates or len(group_selection_rates) < 2:
            return 0.0

        rates = list(group_selection_rates.values())
        return max(rates) - min(rates)

    @staticmethod
    def compute_group_metrics(
        scores: List[float],
        groups: List[str],
        threshold: float = 70.0,
    ) -> Dict[str, Dict[str, Any]]:
        if not scores or not groups or len(scores) != len(groups):
            return {}

        group_data: Dict[str, List[float]] = {}
        for score, group in zip(scores, groups):
            if group not in group_data:
                group_data[group] = []
            group_data[group].append(score)

        metrics = {}
        for group, group_scores in group_data.items():
            total = len(group_scores)
            selected = sum(1 for s in group_scores if s >= threshold)
            scores_arr = np.array(group_scores)

            metrics[group] = {
                "group_name": group,
                "total_count": total,
                "selected_count": selected,
                "selection_rate": round(selected / total, 4) if total > 0 else 0.0,
                "average_score": round(float(np.mean(scores_arr)), 2),
                "median_score": round(float(np.median(scores_arr)), 2),
                "score_std": round(float(np.std(scores_arr)), 2),
                "min_score": round(float(np.min(scores_arr)), 2),
                "max_score": round(float(np.max(scores_arr)), 2),
            }

        return metrics

    @staticmethod
    def cohens_d(group_a_scores: List[float], group_b_scores: List[float]) -> float:
        if not group_a_scores or not group_b_scores:
            return 0.0

        a = np.array(group_a_scores)
        b = np.array(group_b_scores)

        mean_diff = np.mean(a) - np.mean(b)

        n_a = len(a)
        n_b = len(b)
        pooled_std = math.sqrt(
            ((n_a - 1) * np.var(a, ddof=1) + (n_b - 1) * np.var(b, ddof=1))
            / (n_a + n_b - 2)
        )

        if pooled_std == 0:
            return 0.0

        return float(mean_diff / pooled_std)

    @staticmethod
    def interpret_effect_size(d: float) -> str:
        abs_d = abs(d)
        if abs_d < 0.2:
            return "negligible"
        elif abs_d < 0.5:
            return "small"
        elif abs_d < 0.8:
            return "medium"
        else:
            return "large"

    @classmethod
    def comprehensive_audit(
        cls,
        scores: List[float],
        groups: List[str],
        threshold: float = 70.0,
    ) -> Dict[str, Any]:
        group_metrics = cls.compute_group_metrics(scores, groups, threshold)

        selection_rates = {g: m["selection_rate"] for g, m in group_metrics.items()}

        dp = cls.demographic_parity(selection_rates)
        four_fifths = cls.four_fifths_rule(selection_rates)
        spd = cls.statistical_parity_difference(selection_rates)

        group_names = list(group_metrics.keys())
        effect_sizes = {}
        if len(group_names) >= 2:
            group_data: Dict[str, List[float]] = {}
            for score, group in zip(scores, groups):
                if group not in group_data:
                    group_data[group] = []
                group_data[group].append(score)

            for i in range(len(group_names)):
                for j in range(i + 1, len(group_names)):
                    g1, g2 = group_names[i], group_names[j]
                    d = cls.cohens_d(group_data[g1], group_data[g2])
                    effect_sizes[f"{g1}_vs_{g2}"] = {
                        "cohens_d": round(d, 4),
                        "interpretation": cls.interpret_effect_size(d),
                    }

        flagged_issues = []

        if dp < 0.8:
            flagged_issues.append({
                "issue_type": "demographic_parity",
                "severity": "high" if dp < 0.6 else "medium",
                "description": f"Demographic parity ratio is {dp:.3f}, below the 0.8 threshold",
                "metric_value": dp,
                "threshold": 0.8,
            })

        if not four_fifths["passes"]:
            for violation in four_fifths["violations"]:
                flagged_issues.append({
                    "issue_type": "four_fifths_rule",
                    "severity": "high" if violation["ratio"] < 0.6 else "medium",
                    "description": (
                        f"Group '{violation['group']}' has selection rate ratio of "
                        f"{violation['ratio']:.3f} compared to reference group"
                    ),
                    "affected_groups": [violation["group"]],
                    "metric_value": violation["ratio"],
                    "threshold": 0.8,
                })

        for pair, es in effect_sizes.items():
            if es["interpretation"] in ("medium", "large"):
                flagged_issues.append({
                    "issue_type": "effect_size",
                    "severity": "medium" if es["interpretation"] == "medium" else "high",
                    "description": (
                        f"Score difference between {pair} shows {es['interpretation']} "
                        f"effect size (Cohen's d = {es['cohens_d']:.3f})"
                    ),
                    "metric_value": es["cohens_d"],
                    "threshold": 0.5,
                })

        recommendations = cls._generate_recommendations(flagged_issues, group_metrics)

        return {
            "demographic_parity": round(dp, 4),
            "statistical_parity_difference": round(spd, 4),
            "four_fifths_rule": four_fifths,
            "effect_sizes": effect_sizes,
            "group_metrics": group_metrics,
            "flagged_issues": flagged_issues,
            "recommendations": recommendations,
            "overall_fairness": "fair" if not flagged_issues else "review_needed",
        }

    @staticmethod
    def _generate_recommendations(
        issues: List[Dict], group_metrics: Dict
    ) -> List[str]:
        recommendations = []

        if any(i["issue_type"] == "demographic_parity" for i in issues):
            recommendations.append(
                "Review scoring criteria to ensure they do not inadvertently favor specific demographic groups."
            )

        if any(i["issue_type"] == "four_fifths_rule" for i in issues):
            recommendations.append(
                "The four-fifths rule is violated. Consider reviewing job requirements "
                "for unnecessary barriers that may disproportionately affect certain groups."
            )

        if any(i.get("severity") == "high" for i in issues):
            recommendations.append(
                "High severity bias detected. Recommend immediate review of the scoring rubric "
                "and consider using anonymized candidate data for initial screening."
            )

        effect_issues = [i for i in issues if i["issue_type"] == "effect_size"]
        if effect_issues:
            recommendations.append(
                "Significant score differences detected between groups. "
                "Review whether skill requirements are job-relevant and necessary."
            )

        if not issues:
            recommendations.append(
                "No significant bias indicators detected. Continue monitoring with regular audits."
            )

        return recommendations
