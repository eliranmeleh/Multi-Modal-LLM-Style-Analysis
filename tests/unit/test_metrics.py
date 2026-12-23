"""The pure parts of the distance and classifier comparison (M16, E7)."""

from __future__ import annotations

import pytest

from mmlsa.experiments import metrics
from mmlsa.experiments.validation import CheckError
from mmlsa.settings import build_config
from tests.conftest import CONFIGS_DIR


def default(*options: str):
    """The default configuration, with ``--set`` style options."""
    return build_config(CONFIGS_DIR / "default.yaml", set_options=list(options))


# ------------------------------------------------------------------------------------ combination


def test_combine_scales_over_the_corpus_only() -> None:
    """The noise text is mapped by the corpus's transform, so it may land above 1."""
    combined = metrics.combine({"d": {"a": 0.1, "b": 0.3, "n": 0.5}}, {"a", "b"})

    assert combined == pytest.approx({"a": 0.0, "b": 1.0, "n": 2.0})


def test_combine_averages_the_normalized_distances() -> None:
    combined = metrics.combine({"d": {"a": 0.1, "b": 0.3}, "e": {"a": 0.4, "b": 0.2}}, {"a", "b"})

    assert combined == pytest.approx({"a": 0.5, "b": 0.5})


def test_combine_maps_equal_scores_to_zero() -> None:
    """With max equal to min there is no scale, so every creation maps to 0."""
    assert metrics.combine({"d": {"a": 0.2, "b": 0.2, "n": 0.7}}, {"a", "b"}) == {
        "a": 0.0,
        "b": 0.0,
        "n": 0.0,
    }


def test_combine_treats_floating_error_as_equal() -> None:
    """A mean of equal deltas can differ from them in the last digit; that is still no scale."""
    combined = metrics.combine({"d": {"a": 0.4, "b": 0.4000000000000001}}, {"a", "b"})

    assert combined == {"a": 0.0, "b": 0.0}


def test_combine_leaves_an_unscored_creation_unscored() -> None:
    combined = metrics.combine({"d": {"a": 0.1, "b": 0.3, "c": None}}, {"a", "b", "c"})

    assert combined["c"] is None


# -------------------------------------------------------------------------------------- the rows


def _row(distance: str, consensus: int | None, separability: float | None, unstable: int | None):
    return {
        "distance": distance,
        "consensus": consensus,
        "separability": separability,
        "unstable": unstable,
    }


def test_rows_sort_by_consensus_then_separability_then_fewest_unstable() -> None:
    rows = [
        _row("low_consensus", 2, 0.9, 0),
        _row("more_unstable", 4, 0.8, 3),
        _row("winner", 4, 0.8, 1),
        _row("lower_separability", 4, 0.7, 0),
        _row("error", None, None, None),
    ]

    order = [row["distance"] for row in metrics.sort_rows(rows)]

    assert order == ["winner", "more_unstable", "lower_separability", "low_consensus", "error"]


def test_the_summary_says_separability_does_not_compare_classifiers() -> None:
    """Rows tied on consensus fall to separability, which is the same for a distance's classifiers."""
    summary = metrics.render_summary("run", "baseline", [], None, 5, [])

    assert "the same for every classifier of one distance" in summary
    assert "picks the distance first" in summary
    assert "`unstable` then picks the classifier" in summary


def test_the_fixed_forest_is_never_the_winner() -> None:
    """It is told in advance what share to flag, so it is a variant, not a candidate (section 5)."""
    rows = [
        {"distance": "fwed", "classifier": "isolation_forest_fixed", "error": ""},
        {"distance": "fwed", "classifier": "otsu", "error": ""},
    ]

    assert metrics.pick_winner(rows) == rows[1]
    assert metrics.pick_winner(rows[:1]) is None
    assert metrics.pick_winner([{**rows[1], "error": "no spread"}]) is None


def test_classify_with_the_fixed_forest_uses_the_configured_share() -> None:
    scores = [0.10, 0.11, 0.12, 0.13, 0.50]

    fixed = metrics.classify_with("isolation_forest_fixed", scores, default())
    free = metrics.classify_with("isolation_forest", scores, default())
    other = metrics.classify_with(
        "isolation_forest_fixed", scores, default("experiment.metrics.contamination=0.2")
    )

    assert fixed.diagnostics["contamination"] == 0.3
    assert free.diagnostics["contamination"] == "auto"
    assert other.diagnostics["contamination"] == 0.2


@pytest.mark.parametrize(
    ("name", "method"),
    [("otsu", "otsu_exact"), ("gmm", "gmm_2"), ("kmedoids", "kmedoids")],
)
def test_classify_with_maps_each_name_to_its_threshold(name: str, method: str) -> None:
    assert metrics.classify_with(name, [0.1, 0.11, 0.5, 0.52], default()).method == method


def test_unstable_leaves_an_unscored_run_out() -> None:
    """A creation with no usable chunk in run 1 is unscored there, not a label change."""
    per_run = {
        "a": [0.10, 0.10],
        "b": [0.11, 0.12],
        "c": [None, 0.50],
        "d": [0.52, 0.51],
    }

    assert metrics.unstable_count("otsu", per_run, ["a", "b", "c", "d"], set(), default()) == 0


def test_unstable_counts_a_label_change_outside_the_exempt_set() -> None:
    per_run = {"a": [0.10, 0.10], "b": [0.50, 0.11], "c": [0.52, 0.52]}

    assert metrics.unstable_count("otsu", per_run, ["a", "b", "c"], set(), default()) == 1
    assert metrics.unstable_count("otsu", per_run, ["a", "b", "c"], {"b"}, default()) == 0


# ------------------------------------------------------------------------------------- the names


@pytest.mark.parametrize(
    ("option", "message"),
    [
        ("experiment.metrics.distances=[fwed,bogus]", r"bogus.*Available: .*fw_freq_cosine"),
        ("experiment.metrics.classifiers=[otsu,bogus]", r"bogus.*Available: .*kmedoids"),
        ("experiment.metrics.distances=[combined]", "combined"),
    ],
)
def test_unknown_names_fail_before_the_baseline_is_read(option: str, message: str) -> None:
    """The baseline does not exist, so reaching it would raise a different error."""
    with pytest.raises(CheckError, match=message):
        metrics.run_metrics(default(option), "never-ran")
