"""Step 6 alternatives: the K-medoids and Isolation Forest thresholds compared with Otsu (M16).

See ``docs/designs/M16-distance-and-classifier-comparison.md`` section 5.
"""

from __future__ import annotations

import numpy as np
import pytest

from mmlsa.pipeline.classify import ThresholdError, isolation_forest, kmedoids_2

FIVE = [0.10, 0.11, 0.12, 0.50, 0.52]
LOW_OUTLIER = [0.0] + [0.5 + i / 1000 for i in range(20)]
HIGH_OUTLIER = [0.10, 0.11, 0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.90]


# -------------------------------------------------------------------------------------- K-medoids


def test_kmedoids_splits_at_the_middle_of_the_cheapest_gap() -> None:
    """Medians 0.11 and 0.51 cost 0.02 + 0.02; tau is the middle of the gap 0.12 to 0.50."""
    result = kmedoids_2(FIVE)

    assert result.tau == pytest.approx(0.31)
    assert result.method == "kmedoids"
    assert result.between_class_variance is None
    assert result.diagnostics["split_index"] == 3
    assert result.diagnostics["cost"] == pytest.approx(0.04)


def test_kmedoids_ignores_the_order_of_the_input() -> None:
    """The scores are sorted first, so their order cannot move tau."""
    assert kmedoids_2(list(reversed(FIVE))).tau == kmedoids_2(FIVE).tau


# ------------------------------------------------------------------------------- Isolation Forest


def test_isolation_forest_is_deterministic_for_one_seed() -> None:
    """The forest is random, so the seed is what makes tau reproducible (R8)."""
    assert isolation_forest(FIVE, seed=0).tau == isolation_forest(FIVE, seed=0).tau


def test_isolation_forest_never_marks_a_low_outlier_suspicious() -> None:
    """An unusually low score is predicted an outlier, yet only outliers above the median count."""
    result = isolation_forest(LOW_OUTLIER, seed=0)

    assert result.diagnostics["n_outliers_below_median"] >= 1
    assert result.tau >= min(LOW_OUTLIER)  # so the low score is not above tau
    assert result.method == "isolation_forest"


def test_isolation_forest_with_nothing_flagged_above_the_median_flags_nothing() -> None:
    """Only the low score is an outlier here, so tau is the highest score."""
    result = isolation_forest(LOW_OUTLIER, contamination=0.05, seed=0)

    assert result.diagnostics["n_flagged"] == 0
    assert result.tau == max(LOW_OUTLIER)


def test_isolation_forest_sets_tau_between_unflagged_and_flagged() -> None:
    """0.90 is flagged: tau is the middle of the highest unflagged score 0.17 and 0.90."""
    result = isolation_forest(HIGH_OUTLIER, contamination=0.05, seed=0)

    assert result.diagnostics["n_flagged"] == 1
    assert result.diagnostics["monotone"] is True
    assert result.tau == pytest.approx((0.17 + 0.90) / 2)
    assert result.between_class_variance is None


def test_isolation_forest_threshold_separates_its_two_groups(monkeypatch) -> None:
    """0.5 and 0.7 flagged, 0.6 not: tau falls below 0.5, so 0.6 is suspicious too."""
    from sklearn.ensemble import IsolationForest

    scores = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
    pattern = np.array([1, 1, 1, 1, -1, 1, -1])
    monkeypatch.setattr(IsolationForest, "fit_predict", lambda self, features: pattern)

    result = isolation_forest(scores)

    assert result.tau == pytest.approx(0.45)
    assert [s for s in scores if s > result.tau] == [0.5, 0.6, 0.7]
    assert result.diagnostics["n_flagged"] == 2
    assert result.diagnostics["monotone"] is False


# -------------------------------------------------------------------------------------- too few


@pytest.mark.parametrize("threshold", [kmedoids_2, isolation_forest])
@pytest.mark.parametrize("scores", [[], [0.3]])
def test_fewer_than_two_scores_is_an_error(threshold, scores: list[float]) -> None:
    """One score cannot be split into two groups."""
    with pytest.raises(ThresholdError, match="at least 2"):
        threshold(scores)
