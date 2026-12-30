"""One profile moves a whole run: the numbers of ``RESULTS.md`` F-31, from committed files alone.

Every rewrite of a run is made under that run's profile, so the scores of a run rise and fall
together. A test that takes the texts as independent then finds "changes" between runs that differ in
nothing but the profile the same prompts returned. These tests count how often, show that a test
with the run as its unit does not, and repeat success metric 2 under the profiles of runs 2 and 3.
No archive, no provider, and nothing about who wrote what.
"""

from __future__ import annotations

import csv
import itertools
from functools import cache
from pathlib import Path

import numpy as np
import numpy.typing as npt
import pytest
from scipy.stats import ttest_rel, wilcoxon

from mmlsa.pipeline.classify import otsu_exact

RUNS = Path(__file__).resolve().parents[2] / "runs"
TWENTY_RUNS = RUNS / "20261224T0913-0686a34e-s20260731-full"
RECORD = RUNS / "20261216T1757-ff6f0132-s20260731-full"
CONTROL = RUNS / "20261216T1839-ff6f0132-s20260731-full"

Array = npt.NDArray[np.float64]


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@cache
def _scores() -> Array:
    """The 49 scores of each of the twenty runs, one column per run."""
    rows = _rows(TWENTY_RUNS / "scores.csv")
    return np.array([[float(row[f"s_{run}"]) for run in range(1, 21)] for row in rows])


def _tau(scores: Array) -> float:
    return float(otsu_exact([float(score) for score in scores]).tau)


def _above(first: Array, second: Array) -> float:
    """How often a value of ``first`` is above one of ``second``; a tie counts as half."""
    a, b = first[:, None], second[None, :]
    return float(((a > b) + 0.5 * (a == b)).mean())


def test_the_scores_of_a_run_move_together() -> None:
    scores = _scores()
    means = scores.mean(axis=0)
    taus = [_tau(scores[:, run]) for run in range(20)]

    assert (round(means.min(), 3), round(means.max(), 3)) == (0.025, 0.058)
    assert int(means.argmin()) == 0, "run 1, the one with no foreign text in its profile"
    assert (round(min(taus), 3), round(max(taus), 3)) == (0.031, 0.076)


def test_texts_as_the_unit_see_a_change_where_no_prompt_changed() -> None:
    """Every ordered pair of runs, one-sided at 0.05, each score relative to its own run's tau."""
    scores = _scores()
    relative = np.log(scores / np.array([_tau(scores[:, run]) for run in range(20)]))
    alarms = sum(
        bool(wilcoxon(relative[:, a] - relative[:, b], alternative="greater").pvalue < 0.05)
        for a, b in itertools.permutations(range(20), 2)
    )

    assert alarms == 123, "of 380 pairs; at 0.05 about 19 are expected"


def test_runs_as_the_unit_keep_the_stated_error() -> None:
    """Four runs against four, by the exact permutation test of the design.

    The measure is how often a high-scoring text is above another one. The high-scoring texts are the
    twelve highest in the other nineteen runs, so no knowledge of authorship enters.
    """
    scores = _scores()
    per_run = []
    for run in range(1, 20):
        others = np.delete(scores, run, axis=1).mean(axis=1)
        high = others >= np.sort(others)[-12]
        per_run.append(_above(scores[high, run], scores[~high, run]))
    values = np.array(per_run)
    splits = [list(split) for split in itertools.combinations(range(8), 4)]

    rng = np.random.default_rng(20260731)
    draws, alarms = 2000, 0
    for _ in range(draws):
        drawn = values[rng.permutation(len(values))[:8]]
        means = np.array([drawn[split].mean() for split in splits])
        alarms += bool((means >= means[0] - 1e-12).mean() <= 0.05)

    assert alarms / draws <= 0.05


@pytest.mark.parametrize(
    ("run", "mean_a", "difference", "effect", "p_below"),
    [
        (1, 0.0292, -0.0458, -0.47, 1e-14),
        (2, 0.0512, -0.0238, -0.27, 1e-5),
        (3, 0.0282, -0.0468, -0.56, 1e-18),
    ],
)
def test_success_metric_2_holds_under_each_profile_of_the_run_of_record(
    run: int, mean_a: float, difference: float, effect: float, p_below: float
) -> None:
    """The 300 chunks of F-06 under each profile, against the same generic rewrites."""
    deltas = {
        (row["creation_id"], row["chunk_index"]): float(row["delta"])
        for row in _rows(RECORD / "deltas" / f"run_{run}.csv")
        if row["status"] == "ok"
    }
    pairs = _rows(CONTROL / "pairs.csv")
    profile = np.array([deltas[row["creation_id"], row["chunk_index"]] for row in pairs])
    generic = np.array([float(row["delta_b"]) for row in pairs])
    gap = profile - generic

    assert len(pairs) == 300
    assert round(float(profile.mean()), 4) == mean_a
    assert round(float(gap.mean()), 4) == difference
    assert round(float(gap.mean() / gap.std(ddof=1)), 2) == effect
    assert ttest_rel(profile, generic).pvalue < p_below
