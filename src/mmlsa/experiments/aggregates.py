"""Other aggregates of the chunk deltas, and the check by scene (issue #85).

Step 5 scores a creation by the mean of its chunk deltas. This experiment asks what the same deltas
say under other aggregates (the median, upper quantiles, the share of chunks above a chunk-level
threshold), and whether, inside a co-written play, the co-author's scenes score higher than the
rest. It reads only the files committed with a finished run and makes **no model call**.

Nothing here changes the method: the mean stays Step 5, and success metric 3 stays the one measured
on it. Choosing an aggregate because it gains a consensus case would use the labels the metric tests.

See ``docs/designs/aggregates-and-scenes.md``.
"""

from __future__ import annotations

import csv
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

from mmlsa.config import Config
from mmlsa.experiments.validation import Baseline, CheckError, label_for
from mmlsa.pipeline.classify import SUSPICIOUS, ThresholdError, otsu_exact
from mmlsa.pipeline.score import ChunkStatus
from mmlsa.reporting.report import consensus_agreement, prior_agreement

MEAN = "mean"
MEDIAN = "median"
SHARE_ABOVE = "share_above"

SCORE_TOLERANCE = 1e-6
"""How far a mean recomputed from ``deltas/`` may lie from ``scores.csv``.

A run saves each chunk's delta to six decimals, so a score recomputed from the saved deltas can
differ from the one the run computed in the seventh.
"""

RunDeltas = dict[str, dict[int, float]]
"""One run's scored chunks: creation id to chunk index to delta."""


# ------------------------------------------------------------------------------- one creation


def aggregate_names(quantiles: Sequence[float]) -> tuple[str, ...]:
    """The aggregates in the order they are reported; a quantile is ``q`` and its percent."""
    names = (MEAN, MEDIAN, *(f"q{round(level * 100)}" for level in quantiles), SHARE_ABOVE)
    if len(set(names)) != len(names):
        raise CheckError(
            f"experiment.aggregates.quantiles: two of {list(quantiles)} give the same name"
        )
    return names


def read_deltas(baseline_dir: Path, runs: int) -> list[RunDeltas]:
    """The scored chunks of every run of a finished run, from its ``deltas/`` files."""
    deltas: list[RunDeltas] = []
    for index in range(1, runs + 1):
        path = baseline_dir / "deltas" / f"run_{index}.csv"
        if not path.is_file():
            raise CheckError(f"baseline '{baseline_dir.name}' has no {path}")
        run: RunDeltas = {}
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row["status"] == ChunkStatus.OK.value:
                    chunks = run.setdefault(row["creation_id"], {})
                    chunks[int(row["chunk_index"])] = float(row["delta"])
        deltas.append(run)
    return deltas


def chunk_threshold(run: RunDeltas, corpus: Sequence[str]) -> float:
    """Exact Otsu on a run's chunk deltas of the corpus creations; a noise text is left out."""
    values = [delta for name in corpus for delta in run.get(name, {}).values()]
    try:
        return otsu_exact(values).tau
    except ThresholdError as exc:
        raise CheckError(f"a run's chunk deltas give no threshold: {exc}") from exc


def aggregate(
    values: Sequence[float], threshold: float, quantiles: Sequence[float]
) -> dict[str, float]:
    """Every aggregate of one creation's chunk deltas in one run.

    Quantiles are by linear interpolation. ``share_above`` is the share of chunks whose delta is
    strictly above ``threshold``, as a score is suspicious only strictly above ``tau``.
    """
    deltas = np.asarray(values, dtype=float)
    result = {MEAN: float(np.mean(deltas)), MEDIAN: float(np.median(deltas))}
    for name, level in zip(aggregate_names(quantiles)[2:-1], quantiles, strict=True):
        result[name] = float(np.quantile(deltas, level))
    result[SHARE_ABOVE] = float(np.mean(deltas > threshold))
    return result


def score(
    runs: Sequence[RunDeltas],
    names: Sequence[str],
    corpus: Sequence[str],
    quantiles: Sequence[float],
) -> tuple[dict[str, dict[str, list[float | None]]], list[float]]:
    """Each text's value under each aggregate in each run, and each run's chunk threshold.

    ``per_run[aggregate][name][r]`` is None when ``name`` has no scored chunk in run ``r``. The
    chunk thresholds use the creations of ``corpus`` only.
    """
    thresholds = [chunk_threshold(run, corpus) for run in runs]
    per_run: dict[str, dict[str, list[float | None]]] = {
        aggregate_name: {name: [] for name in names}
        for aggregate_name in aggregate_names(quantiles)
    }
    for run, threshold in zip(runs, thresholds, strict=True):
        for name in names:
            chunks = run.get(name)
            values = aggregate(list(chunks.values()), threshold, quantiles) if chunks else None
            for aggregate_name, by_name in per_run.items():
                by_name[name].append(values[aggregate_name] if values else None)
    return per_run, thresholds


# ---------------------------------------------------------------------------------- the table


def _threshold(values: Sequence[float]) -> Any:
    try:
        return otsu_exact(values)
    except ThresholdError as exc:
        raise CheckError(f"the scores give no threshold: {exc}") from exc


def _auc(scored: dict[str, float], apocryphal: set[str]) -> float | None:
    """The probability that an apocryphal creation scores above another one; ties count a half."""
    from scipy.stats import mannwhitneyu

    inside = [value for name, value in scored.items() if name in apocryphal]
    outside = [value for name, value in scored.items() if name not in apocryphal]
    if not inside or not outside:
        return None
    statistic = mannwhitneyu(inside, outside, alternative="greater").statistic
    return float(statistic) / (len(inside) * len(outside))


def aggregate_rows(
    per_run: dict[str, dict[str, list[float | None]]],
    corpus: Sequence[str],
    noise_by_run: dict[int, str],
    config: Config,
    cases: dict[str, Any],
    prior: dict[str, Any],
    apocryphal: set[str],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, float | None]]]:
    """One row per aggregate, and every corpus creation's score under each.

    A creation's score is the mean of its values over the runs, as Step 5 does, and None when it
    is unscored in some run. ``noise_by_run`` maps a run's number, from 1, to its noise text.
    """
    exempt = set(config.experiment.sensitivity.exempt)
    rows: list[dict[str, Any]] = []
    final: dict[str, dict[str, float | None]] = {}
    for name, by_text in per_run.items():
        scores: dict[str, float | None] = {}
        for text in corpus:
            values = [value for value in by_text[text] if value is not None]
            complete = len(values) == len(by_text[text])
            scores[text] = statistics.fmean(values) if values and complete else None
        final[name] = scores
        scored = {text: value for text, value in scores.items() if value is not None}
        threshold = _threshold(list(scored.values()))
        tau = threshold.tau
        labels = {text: label_for(value, tau, 0.0)[0] for text, value in scores.items()}
        suspicious = sorted(text for text, label in labels.items() if label == SUSPICIOUS)

        n_runs = len(next(iter(by_text.values()), []))
        run_taus: list[float] = []
        seen: dict[str, set[str]] = {text: set() for text in corpus}
        for r in range(n_runs):
            in_run = {text: v for text in corpus if (v := by_text[text][r]) is not None}
            run_taus.append(_threshold(list(in_run.values())).tau)
            for text, value in in_run.items():
                seen[text].add(label_for(value, run_taus[r], 0.0)[0])
        changed = [text for text in corpus if len(seen[text]) > 1]

        noise_above: int | None = None
        if noise_by_run:
            noise_above = 0
            for run_number, noise_text in noise_by_run.items():
                noise_value = by_text.get(noise_text, [None] * n_runs)[run_number - 1]
                if noise_value is not None and noise_value > run_taus[run_number - 1]:
                    noise_above += 1

        rows.append(
            {
                "aggregate": name,
                "tau": tau,
                "n_suspicious": len(suspicious),
                "suspicious": " ".join(suspicious),
                "consensus": consensus_agreement(labels, scores, cases).n_correct,
                "kappa": prior_agreement(labels, prior).kappa,
                "apocryphal_auc": _auc(scored, apocryphal),
                "separability": float(threshold.diagnostics["separability"]),
                "label_changes": len(changed),
                "label_changes_judged": sum(1 for text in changed if text not in exempt),
                "noise_above_tau": noise_above,
                "unscored": " ".join(sorted(set(corpus) - set(scored))),
            }
        )
    return rows, final


def check_mean(
    final_mean: dict[str, float | None], suspicious: Sequence[str], baseline: Baseline
) -> None:
    """Refuse a baseline whose saved deltas do not give its own scores and labels again.

    The ``mean`` row is the method itself. If it differs from what the run recorded, the saved
    deltas are not that run's, and the other aggregates would describe something else.
    """
    problems: list[str] = []
    for name, recorded in sorted(baseline.scores.items()):
        again = final_mean.get(name)
        if (recorded is None) != (again is None):
            problems.append(f"{name} is scored in one and not in the other")
        elif recorded is not None and again is not None and abs(recorded - again) > SCORE_TOLERANCE:
            problems.append(f"{name} {again:.6f} against {recorded:.6f}")
    recorded_suspicious = sorted(n for n, label in baseline.labels.items() if label == SUSPICIOUS)
    if sorted(suspicious) != recorded_suspicious:
        problems.append(
            f"{len(suspicious)} suspicious creations against {len(recorded_suspicious)} recorded, "
            "or not the same ones"
        )
    if problems:
        raise CheckError(
            f"the mean of the saved deltas does not reproduce baseline '{baseline.run_id}': "
            + "; ".join(problems[:5])
            + ". The other aggregates would not describe that run, so nothing is written."
        )
