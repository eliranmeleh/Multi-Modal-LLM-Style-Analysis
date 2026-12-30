"""The score and the share of newer word forms (#112), held to the numbers of ``RESULTS.md`` F-29.

A rewrite toward the profile turns ``you`` into ``thou`` and ``has`` into ``hath``, so a text that
already uses the older forms leaves less to change. These tests recompute how far the score follows
that share, and what is left of the score once the share is taken out. Everything comes from files
committed with the runs and from the corpus: no archive, no provider.

The two groups are the ones defined on #112, not the ``apocryphal`` mark of
``data/corpus_sources.yaml``. They judge the answer only; the line is fitted without them.
"""

from __future__ import annotations

import csv
import statistics
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import mannwhitneyu, spearmanr, wilcoxon

from mmlsa.chunking import chunk_text
from mmlsa.config import load_config
from mmlsa.corpus.loader import directories_from_config, load_sources, load_text
from mmlsa.distance.tokenize import tokenize
from mmlsa.pipeline.classify import otsu_exact

ROOT = Path(__file__).resolve().parents[2]
RECORD = "20261216T1757-ff6f0132-s20260731-full"
TWENTY_RUNS = "20261224T0913-0686a34e-s20260731-full"
SETTINGS = {RECORD: (400, 1), TWENTY_RUNS: (800, 20)}

NEWER = ("you", "your", "yours", "yourself", "has", "does")
OLDER = ("thou", "thee", "thy", "thine", "thyself", "ye", "hath", "doth")

APOCRYPHAL = (
    "a_yorkshire_tragedy",
    "arden_of_feversham",
    "fair_em",
    "locrine_mucedorus",
    "sir_john_oldcastle",
    "the_life_and_death_of_lord_cromwell",
    "the_london_prodigal",
    "the_merry_devil_of_edmonton",
    "the_puritan_widow",
)
IN_NEITHER_GROUP = (
    "a_lovers_complaint",
    "king_edward_iii",
    "king_henry_vi_part_1",
    "king_henry_vi_part_2",
    "king_henry_vi_part_3",
    "king_henry_viii",
    "pericles",
    "sir_thomas_more",
    "the_life_of_timon_of_athens",
    "the_tragedy_of_titus_andronicus",
    "the_two_noble_kinsmen",
)


@dataclass(frozen=True)
class Run:
    """One finished run: its 49, the 29 undisputed, each text's share, and its score per run."""

    ids: list[str]
    undisputed: list[str]
    share: dict[str, float]
    every_chunk: list[dict[str, float]]
    long_chunks: list[dict[str, float]]


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@cache
def _load(run_id: str) -> Run:
    size, min_chunks = SETTINGS[run_id]
    config = load_config(ROOT / "configs" / "full.yaml")
    sources = load_sources(config.path(config.corpus.sources))
    directories = directories_from_config(config)
    run_dir = ROOT / "runs" / run_id
    ids = [row["creation_id"] for row in _rows(run_dir / "scores.csv")]

    share: dict[str, float] = {}
    long_enough: dict[str, set[int]] = {}
    every_chunk, long_chunks = [], []
    for index in range(1, len(list((run_dir / "deltas").glob("run_*.csv"))) + 1):
        deltas: dict[str, dict[int, float]] = {}
        for row in _rows(run_dir / "deltas" / f"run_{index}.csv"):
            if row["status"] == "ok":
                chunk = int(row["chunk_index"])
                deltas.setdefault(row["creation_id"], {})[chunk] = float(row["delta"])
        for name in deltas.keys() - share.keys():
            text = load_text(sources.by_id(name), config.root, directories)
            counts = Counter(tokenize(text))
            newer, older = (sum(counts[word] for word in forms) for forms in (NEWER, OLDER))
            share[name] = newer / (newer + older)
            chunks = chunk_text(text, size, creation_id=name, min_chunks=min_chunks)
            long_enough[name] = {i for i, c in enumerate(chunks) if c.n_words >= size / 2}
        every_chunk.append({n: statistics.fmean(d.values()) for n, d in deltas.items()})
        long_chunks.append(
            {
                n: statistics.fmean(v for i, v in d.items() if i in long_enough[n])
                for n, d in deltas.items()
            }
        )
    undisputed = [name for name in ids if name not in APOCRYPHAL + IN_NEITHER_GROUP]
    return Run(ids, undisputed, share, every_chunk, long_chunks)


def _mean(runs: list[dict[str, float]], names: Iterable[str]) -> dict[str, float]:
    return {name: statistics.fmean(run[name] for run in runs) for name in names}


def _correlation(run: Run, scores: dict[str, float], names: Iterable[str]) -> float:
    names = list(names)
    return float(spearmanr([run.share[n] for n in names], [scores[n] for n in names]).statistic)


def _without_share(
    share: dict[str, float], scores: dict[str, float], fitted_on: list[str]
) -> dict[str, float]:
    """What is left of each score after the line score ~ share, fitted without any label."""
    slope, intercept = np.polyfit(
        [share[n] for n in fitted_on], [scores[n] for n in fitted_on], deg=1
    )
    return {n: float(score - intercept - slope * share[n]) for n, score in scores.items()}


def _pairs_won(values: dict[str, float], run: Run) -> float:
    """In how many of the 9 x 29 pairs the apocryphal play has the higher value."""
    first, second = [values[n] for n in APOCRYPHAL], [values[n] for n in run.undisputed]
    return float(mannwhitneyu(first, second, alternative="greater").statistic)


@pytest.mark.parametrize(
    ("run_id", "all_49", "undisputed", "apocryphal"),
    [(TWENTY_RUNS, 0.64, 0.71, 0.95), (RECORD, 0.59, 0.72, 0.92)],
)
def test_the_score_follows_the_share_of_newer_forms(
    run_id: str, all_49: float, undisputed: float, apocryphal: float
) -> None:
    """Spearman, over the works, without the chunks shorter than half of ``P``."""
    run = _load(run_id)
    scores = _mean(run.long_chunks, run.ids)

    assert len(run.ids) == 49
    assert len(run.undisputed) == 29
    assert _correlation(run, scores, run.ids) == pytest.approx(all_49, abs=5e-3)
    assert _correlation(run, scores, run.undisputed) == pytest.approx(undisputed, abs=5e-3)
    assert _correlation(run, scores, APOCRYPHAL) == pytest.approx(apocryphal, abs=5e-3)


def test_one_run_alone_follows_it_less() -> None:
    """Run 1 at 800 words, the only one with no foreign text in its profile."""
    run = _load(TWENTY_RUNS)
    assert _correlation(run, run.long_chunks[0], run.ids) == pytest.approx(0.46, abs=5e-3)


@pytest.mark.parametrize(
    ("run_id", "by_score", "without_share"), [(TWENTY_RUNS, 252, 256), (RECORD, 251, 255)]
)
def test_the_score_separates_the_two_groups_and_the_share_does_not(
    run_id: str, by_score: int, without_share: int
) -> None:
    """Of 261 pairs, an apocryphal play against an undisputed work, where 130.5 is chance."""
    run = _load(run_id)
    scores = _mean(run.every_chunk, run.ids)

    assert _pairs_won(run.share, run) / 261 == pytest.approx(0.55, abs=5e-3)
    assert _pairs_won(scores, run) == by_score
    assert _pairs_won(_without_share(run.share, scores, run.ids), run) == without_share

    for play in APOCRYPHAL:
        nearest = sorted(run.undisputed, key=lambda n: abs(run.share[n] - run.share[play]))[:5]
        assert all(scores[play] > scores[other] for other in nearest)
        assert 1.5 < scores[play] / statistics.fmean(scores[n] for n in nearest) < 2.65


def test_the_foreign_texts_agree() -> None:
    """Each of the 19 against the 29 undisputed works of its own run, with the share taken out."""
    run = _load(TWENTY_RUNS)
    percentiles: dict[str, float] = {}
    for scores in run.every_chunk:
        left = _without_share(run.share, scores, run.ids)
        for name in scores.keys() - set(run.ids):
            below = sum(left[name] > left[other] for other in run.undisputed)
            percentiles[name] = below / len(run.undisputed)

    assert len(percentiles) == 19
    assert statistics.median(percentiles.values()) == pytest.approx(0.97, abs=5e-3)
    centred = [value - 0.5 for value in percentiles.values()]
    assert wilcoxon(centred, alternative="greater").pvalue < 0.0005
    assert percentiles["noise_areopagitica"] == pytest.approx(0.21, abs=5e-3)
    assert min(percentiles, key=lambda name: percentiles[name]) == "noise_areopagitica"


def test_taking_the_share_out_is_no_clear_gain() -> None:
    """At 800 words all nine apocryphal plays are flagged, and five undisputed works, not two."""
    run = _load(TWENTY_RUNS)
    scores = _mean(run.every_chunk, run.ids)
    flagged = []
    for values in (scores, _without_share(run.share, scores, run.ids)):
        tau = otsu_exact([values[name] for name in run.ids]).tau
        flagged.append({name for name in run.ids if values[name] > tau})
    before, after = flagged

    assert (len(before), len(after)) == (12, 18)
    assert (len(before & set(APOCRYPHAL)), len(after & set(APOCRYPHAL))) == (7, 9)
    assert before & set(run.undisputed) == {"king_henry_v", "the_merry_wives_of_windsor"}
    assert after & set(run.undisputed) == {
        "king_henry_v",
        "the_merry_wives_of_windsor",
        "the_comedy_of_errors",
        "the_rape_of_lucrece",
        "venus_and_adonis",
    }
    assert "king_henry_viii" in before - after
    assert "king_henry_vi_part_1" in after - before
