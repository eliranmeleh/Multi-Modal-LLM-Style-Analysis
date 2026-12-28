"""The labels under the length-weighted mean (Q3, #112), held to the numbers of ``RESULTS.md`` F-28.

Everything is recomputed from files committed with the runs and from the corpus: no archive, no
provider. The last chunk of a text is whatever is left of it (I6), and at ``P`` = 800 one play ends
in a chunk of 13 words that counts as much as a full one in the specified, unweighted mean.
"""

from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

import pytest

from mmlsa.chunking import chunk_text
from mmlsa.config import load_config
from mmlsa.corpus.loader import directories_from_config, load_sources, load_text
from mmlsa.pipeline.classify import otsu_exact

ROOT = Path(__file__).resolve().parents[2]
RECORD = "20261216T1757-ff6f0132-s20260731-full"
TEN_RUNS = "20261223T2019-1b9c7c3b-s20260731-full"
TWENTY_RUNS = "20261224T0913-0686a34e-s20260731-full"


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _above(scores: dict[str, float]) -> tuple[float, set[str]]:
    tau = otsu_exact(list(scores.values())).tau
    return tau, {name for name, score in scores.items() if score > tau}


def _labels(run_id: str, column: str) -> tuple[float, set[str]]:
    rows = _rows(ROOT / "runs" / run_id / "scores.csv")
    return _above({row["creation_id"]: float(row[column]) for row in rows})


def _weighted_by_run(run_id: str, size: int, min_chunks: int) -> dict[str, list[float]]:
    """Each creation's length-weighted mean in each run, from the saved deltas and the corpus."""
    config = load_config(ROOT / "configs" / "full.yaml")
    sources = load_sources(config.path(config.corpus.sources))
    directories = directories_from_config(config)
    run_dir = ROOT / "runs" / run_id
    names = [row["creation_id"] for row in _rows(run_dir / "scores.csv")]
    words = {
        name: [
            chunk.n_words
            for chunk in chunk_text(
                load_text(sources.by_id(name), config.root, directories),
                size,
                creation_id=name,
                min_chunks=min_chunks,
            )
        ]
        for name in names
    }
    by_run: dict[str, list[float]] = {name: [] for name in names}
    for index in range(1, len(list((run_dir / "deltas").glob("run_*.csv"))) + 1):
        total: dict[str, float] = defaultdict(float)
        length: dict[str, int] = defaultdict(int)
        for row in _rows(run_dir / "deltas" / f"run_{index}.csv"):
            name = row["creation_id"]
            if name in words and row["status"] == "ok":
                n_words = words[name][int(row["chunk_index"])]
                total[name] += n_words * float(row["delta"])
                length[name] += n_words
        for name in names:
            by_run[name].append(total[name] / length[name])
    return by_run


@pytest.mark.parametrize(
    ("run_id", "tau", "weighted_tau", "leaves", "joins"),
    [
        (RECORD, 0.0487, 0.0488, set(), set()),
        (
            TEN_RUNS,
            0.0484,
            0.0444,
            set(),
            {"king_henry_vi_part_1", "locrine_mucedorus", "sir_thomas_more"},
        ),
        (TWENTY_RUNS, 0.0533, 0.0539, {"king_henry_v"}, set()),
    ],
)
def test_the_labels_that_change_under_the_length_weighted_mean(
    run_id: str, tau: float, weighted_tau: float, leaves: set[str], joins: set[str]
) -> None:
    """None in the run of record; three join after ten runs at 800 words, one leaves after 20."""
    plain, suspicious = _labels(run_id, "score_mean")
    weighted, weighted_suspicious = _labels(run_id, "score_length_weighted")

    assert plain == pytest.approx(tau, abs=5e-5)
    assert weighted == pytest.approx(weighted_tau, abs=5e-5)
    assert suspicious - weighted_suspicious == leaves
    assert weighted_suspicious - suspicious == joins


def test_the_weighted_list_settles_later_than_the_unweighted_one() -> None:
    """Averaging the first 1 to 20 runs: the specified mean settles at run 7, the weighted at 18."""
    rows = _rows(ROOT / "runs" / TWENTY_RUNS / "scores.csv")
    plain = {row["creation_id"]: [float(row[f"s_{i}"]) for i in range(1, 21)] for row in rows}
    weighted = _weighted_by_run(TWENTY_RUNS, 800, 20)
    recorded = {row["creation_id"]: float(row["score_length_weighted"]) for row in rows}
    for name, values in weighted.items():
        assert statistics.fmean(values) == pytest.approx(recorded[name], abs=1e-6)

    settled, sizes = [], []
    for by_run in (plain, weighted):
        lists = [
            _above({name: statistics.fmean(values[:count]) for name, values in by_run.items()})[1]
            for count in range(1, 21)
        ]
        sizes.append([len(flagged) for flagged in lists])
        differing = [count for count, flagged in enumerate(lists, 1) if flagged != lists[-1]]
        settled.append(max(differing) + 1)

    assert settled == [7, 18]
    assert sizes[0] == [12, 13, 12, 14, 12, 13, *[12] * 14]
    assert sizes[1] == [
        11,
        12,
        9,
        14,
        12,
        16,
        11,
        16,
        15,
        15,
        11,
        13,
        11,
        12,
        12,
        12,
        12,
        11,
        11,
        11,
    ]
