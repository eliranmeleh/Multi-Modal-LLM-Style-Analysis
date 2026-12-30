"""The pure parts of the aggregates experiment: other aggregates of the chunk deltas (#85)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from mmlsa.experiments import aggregates
from mmlsa.experiments.validation import Baseline, CheckError
from mmlsa.settings import build_config
from tests.conftest import CONFIGS_DIR

QUANTILES = [0.75, 0.90]
CASES = {"expected_label": "suspicious", "cases": [{"id": "high1"}, {"id": "low1"}]}
PRIOR = {"complete": True, "flagged": ["high1", "low1"]}
CORPUS = ["high1", "high2", "low1", "low2"]


def default(*options: str):
    """The default configuration, with ``--set`` style options."""
    return build_config(CONFIGS_DIR / "default.yaml", set_options=list(options))


def two_chunks(**values: float) -> dict[str, dict[int, float]]:
    """A run in which each named text has two chunks of the same delta."""
    return {name: {0: value, 1: value} for name, value in values.items()}


def table(runs: list[dict[str, dict[int, float]]], noise: dict[int, str], *options: str, **kw: Any):
    """The rows by aggregate name, and the final scores, for runs of the four-text corpus."""
    names = CORPUS + sorted(set(noise.values()))
    per_run, _ = aggregates.score(runs, names, CORPUS, QUANTILES)
    rows, final = aggregates.aggregate_rows(
        per_run,
        CORPUS,
        noise,
        default(*options),
        kw.get("cases", CASES),
        kw.get("prior", PRIOR),
        {"high1", "high2"},
    )
    return {row["aggregate"]: row for row in rows}, final


RUN_1 = two_chunks(low1=0.02, low2=0.03, high1=0.20, high2=0.22, noise_a=0.30)
RUN_2 = two_chunks(low1=0.02, low2=0.03, high1=0.20, high2=0.22, noise_b=0.01)


# ------------------------------------------------------------------------------- one creation


def test_the_names_follow_the_quantile_levels() -> None:
    assert aggregates.aggregate_names([0.75, 0.90]) == (
        "mean",
        "median",
        "q75",
        "q90",
        "share_above",
    )
    assert aggregates.aggregate_names([0.5]) == ("mean", "median", "q50", "share_above")


def test_a_level_is_reported_twice_only_by_mistake() -> None:
    with pytest.raises(CheckError, match="twice"):
        aggregates.aggregate_names([0.75, 0.75])


@pytest.mark.parametrize("level", [0.751, 0.995])
def test_a_level_that_is_not_a_whole_percent_is_refused(level: float) -> None:
    """``q75`` must mean 0.75 and nothing near it."""
    with pytest.raises(CheckError, match="whole percent"):
        aggregates.aggregate_names([level])


def test_each_aggregate_of_five_evenly_spaced_deltas() -> None:
    """Quantiles by linear interpolation; a delta on the threshold is not above it."""
    got = aggregates.aggregate([0.0, 0.1, 0.2, 0.3, 0.4], threshold=0.2, quantiles=QUANTILES)

    assert got == pytest.approx(
        {"mean": 0.2, "median": 0.2, "q75": 0.3, "q90": 0.36, "share_above": 0.4}
    )


def test_the_chunk_threshold_leaves_the_noise_text_out() -> None:
    """With the noise text's chunks the split would fall at 0.5, between the corpus and it."""
    run = {"a": {0: 0.0, 1: 0.0}, "b": {0: 0.1, 1: 0.1}, "noise": {0: 0.9, 1: 0.9}}

    assert aggregates.chunk_threshold(run, ["a", "b"]) == pytest.approx(0.05)


def test_a_creation_with_no_chunk_in_a_run_is_unscored_in_it() -> None:
    runs = [{"a": {0: 0.1}, "b": {0: 0.3}}, {"a": {0: 0.1, 1: 0.1}}]

    per_run, thresholds = aggregates.score(runs, ["a", "b"], ["a", "b"], QUANTILES)

    assert per_run["mean"]["b"] == [pytest.approx(0.3), None]
    assert per_run["mean"]["a"] == [pytest.approx(0.1), pytest.approx(0.1)]
    assert thresholds == [pytest.approx(0.2), pytest.approx(0.1)]


# ---------------------------------------------------------------------------------- the table


def test_the_mean_row_of_a_two_cluster_corpus() -> None:
    rows, final = table([RUN_1, RUN_2], {1: "noise_a", 2: "noise_b"})
    mean = rows["mean"]

    assert list(rows) == ["mean", "median", "q75", "q90", "share_above"]
    assert final["mean"] == pytest.approx(
        {"low1": 0.02, "low2": 0.03, "high1": 0.20, "high2": 0.22}
    )
    assert mean["tau"] == pytest.approx(0.115)
    assert (mean["n_suspicious"], mean["suspicious"]) == (2, "high1 high2")
    assert mean["consensus"] == 1
    assert mean["kappa"] == pytest.approx(0.0)
    assert mean["apocryphal_auc"] == pytest.approx(1.0)
    assert (mean["label_changes"], mean["label_changes_judged"]) == (0, 0)
    assert mean["noise_above_tau"] == 1  # noise_a is above its run's threshold, noise_b below


def test_a_label_that_differs_between_runs_is_counted() -> None:
    """``low2`` is authentic in run 1 and above run 2's own threshold."""
    run_2 = two_chunks(low1=0.02, low2=0.25, high1=0.20, high2=0.22)

    rows, _ = table([RUN_1, run_2], {})
    judged, _ = table([RUN_1, run_2], {}, "experiment.sensitivity.exempt=[low2]")

    assert (rows["mean"]["label_changes"], rows["mean"]["label_changes_judged"]) == (1, 1)
    assert (judged["mean"]["label_changes"], judged["mean"]["label_changes_judged"]) == (1, 0)


def test_an_unscored_creation_is_left_out_of_the_threshold() -> None:
    run_2 = two_chunks(low1=0.02, high1=0.20, high2=0.22)

    rows, final = table([RUN_1, run_2], {})

    assert final["mean"]["low2"] is None
    assert rows["mean"]["n_suspicious"] == 2
    assert rows["mean"]["unscored"] == "low2"


def test_equal_scores_give_a_row_with_nothing_suspicious() -> None:
    """No chunk is above the chunk threshold, so every ``share_above`` score is 0."""
    flat = two_chunks(low1=0.1, low2=0.1, high1=0.1, high2=0.1)

    rows, _ = table([flat, flat], {})
    share = rows["share_above"]

    assert share["tau"] == pytest.approx(0.0)
    assert (share["n_suspicious"], share["suspicious"]) == (0, "")
    assert share["apocryphal_auc"] == pytest.approx(0.5)


def test_a_run_with_no_noise_text_has_no_noise_count() -> None:
    rows, _ = table([RUN_1, RUN_2], {})

    assert rows["mean"]["noise_above_tau"] is None


def test_an_incomplete_prior_list_gives_no_kappa() -> None:
    rows, _ = table([RUN_1, RUN_2], {}, prior={"complete": False, "flagged": ["high1"]})

    assert rows["mean"]["kappa"] is None


# --------------------------------------------------------------------------- the baseline's files


def write_deltas(run_dir: Path, run: int, lines: list[str]) -> None:
    (run_dir / "deltas").mkdir(exist_ok=True)
    header = "creation_id,chunk_index,delta,n_fw_orig,n_fw_rew,status,degenerate"
    (run_dir / "deltas" / f"run_{run}.csv").write_text(
        "\n".join([header, *lines]) + "\n", encoding="utf-8"
    )


def test_read_deltas_keeps_only_the_chunks_that_were_scored(tmp_path: Path) -> None:
    write_deltas(tmp_path, 1, ["a,0,0.125,10,10,ok,0", "a,1,0.0,10,0,failed,0", "b,0,0.5,8,9,ok,0"])

    assert aggregates.read_deltas(tmp_path, 1) == [{"a": {0: 0.125}, "b": {0: 0.5}}]


def test_read_deltas_names_the_run_whose_file_is_missing(tmp_path: Path) -> None:
    write_deltas(tmp_path, 1, ["a,0,0.125,10,10,ok,0"])

    with pytest.raises(CheckError, match="run_2"):
        aggregates.read_deltas(tmp_path, 2)


def baseline_with(scores: dict[str, float | None], labels: dict[str, str]) -> Baseline:
    return Baseline(
        run_id="base",
        run_dir=Path("runs/base"),
        M=2,
        tau=0.0,
        profiles={},
        scores=scores,
        labels=labels,
        borderline=frozenset(),
    )


def test_a_mean_within_the_rounding_of_the_saved_deltas_is_accepted() -> None:
    baseline = baseline_with({"a": 0.10, "b": 0.30}, {"a": "authentic", "b": "suspicious"})

    aggregates.check_mean({"a": 0.1000004, "b": 0.30}, ["b"], baseline)


def test_a_mean_that_does_not_reproduce_the_baseline_is_refused() -> None:
    baseline = baseline_with({"a": 0.10, "b": 0.31}, {"a": "authentic", "b": "suspicious"})

    with pytest.raises(CheckError, match="does not reproduce"):
        aggregates.check_mean({"a": 0.10, "b": 0.30}, ["b"], baseline)


def test_a_different_suspicious_set_is_refused() -> None:
    baseline = baseline_with({"a": 0.10, "b": 0.30}, {"a": "suspicious", "b": "suspicious"})

    with pytest.raises(CheckError, match="does not reproduce"):
        aggregates.check_mean({"a": 0.10, "b": 0.30}, ["b"], baseline)
