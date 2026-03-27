import pytest
from app.bias.fairness_metrics import FairnessMetrics


class TestFairnessMetrics:
    def test_demographic_parity_equal(self):
        rates = {"group_a": 0.5, "group_b": 0.5}
        dp = FairnessMetrics.demographic_parity(rates)
        assert dp == 1.0

    def test_demographic_parity_unequal(self):
        rates = {"group_a": 0.8, "group_b": 0.4}
        dp = FairnessMetrics.demographic_parity(rates)
        assert dp == 0.5

    def test_demographic_parity_single_group(self):
        rates = {"group_a": 0.7}
        dp = FairnessMetrics.demographic_parity(rates)
        assert dp == 1.0

    def test_disparate_impact_ratio(self):
        ratio = FairnessMetrics.disparate_impact_ratio(0.4, 0.8)
        assert ratio == 0.5

    def test_disparate_impact_zero_reference(self):
        ratio = FairnessMetrics.disparate_impact_ratio(0.0, 0.0)
        assert ratio == 1.0

    def test_four_fifths_rule_passes(self):
        rates = {"group_a": 0.8, "group_b": 0.7}
        result = FairnessMetrics.four_fifths_rule(rates)
        assert result["passes"] is True
        assert len(result["violations"]) == 0

    def test_four_fifths_rule_fails(self):
        rates = {"group_a": 0.8, "group_b": 0.3}
        result = FairnessMetrics.four_fifths_rule(rates)
        assert result["passes"] is False
        assert len(result["violations"]) > 0

    def test_equalized_odds_equal(self):
        tpr = {"group_a": 0.8, "group_b": 0.8}
        fpr = {"group_a": 0.1, "group_b": 0.1}
        eo = FairnessMetrics.equalized_odds(tpr, fpr)
        assert eo == 1.0

    def test_equalized_odds_unequal(self):
        tpr = {"group_a": 0.9, "group_b": 0.5}
        fpr = {"group_a": 0.1, "group_b": 0.1}
        eo = FairnessMetrics.equalized_odds(tpr, fpr)
        assert eo < 1.0

    def test_statistical_parity_difference(self):
        rates = {"group_a": 0.8, "group_b": 0.4}
        spd = FairnessMetrics.statistical_parity_difference(rates)
        assert spd == pytest.approx(0.4)

    def test_compute_group_metrics(self):
        scores = [80, 90, 60, 70, 50, 85, 75, 65]
        groups = ["a", "a", "b", "b", "a", "a", "b", "b"]
        metrics = FairnessMetrics.compute_group_metrics(scores, groups, threshold=70)
        assert "a" in metrics
        assert "b" in metrics
        assert metrics["a"]["total_count"] == 4
        assert metrics["b"]["total_count"] == 4

    def test_cohens_d_no_difference(self):
        group_a = [70, 75, 80, 72, 78]
        group_b = [71, 74, 79, 73, 77]
        d = FairnessMetrics.cohens_d(group_a, group_b)
        assert abs(d) < 0.5

    def test_cohens_d_large_difference(self):
        group_a = [90, 95, 92, 88, 91]
        group_b = [50, 55, 52, 48, 51]
        d = FairnessMetrics.cohens_d(group_a, group_b)
        assert abs(d) > 2.0

    def test_interpret_effect_size(self):
        assert FairnessMetrics.interpret_effect_size(0.1) == "negligible"
        assert FairnessMetrics.interpret_effect_size(0.3) == "small"
        assert FairnessMetrics.interpret_effect_size(0.6) == "medium"
        assert FairnessMetrics.interpret_effect_size(1.0) == "large"

    def test_comprehensive_audit_fair(self):
        scores = [80, 82, 79, 81, 78, 83, 80, 77]
        groups = ["a", "a", "b", "b", "a", "a", "b", "b"]
        result = FairnessMetrics.comprehensive_audit(scores, groups, threshold=70)
        assert result["overall_fairness"] in ["fair", "review_needed"]
        assert "group_metrics" in result

    def test_comprehensive_audit_biased(self):
        scores = [90, 95, 92, 88, 40, 45, 42, 38]
        groups = ["a", "a", "a", "a", "b", "b", "b", "b"]
        result = FairnessMetrics.comprehensive_audit(scores, groups, threshold=70)
        assert len(result["flagged_issues"]) > 0
        assert result["overall_fairness"] == "review_needed"

    def test_comprehensive_audit_empty(self):
        result = FairnessMetrics.comprehensive_audit([], [], threshold=70)
        assert result["group_metrics"] == {}

    def test_recommendations_generated(self):
        scores = [90, 95, 40, 45]
        groups = ["a", "a", "b", "b"]
        result = FairnessMetrics.comprehensive_audit(scores, groups, threshold=70)
        assert len(result["recommendations"]) > 0
