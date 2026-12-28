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
import json
import math
import statistics
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from mmlsa.chunking import chunk_text, copies_needed, split_words
from mmlsa.config import Config
from mmlsa.corpus.loader import CorpusSources, directories_from_config, load_sources, load_text
from mmlsa.experiments.scenes import (
    chunk_authors,
    compare_authors,
    load_attribution,
    scene_of_words,
)
from mmlsa.experiments.validation import (
    Baseline,
    CheckError,
    _open,
    _write_table,
    label_for,
    load_baseline,
    mean_by_chunk,
)
from mmlsa.pipeline.classify import SUSPICIOUS, ThresholdError, otsu_exact
from mmlsa.pipeline.orchestrator import _dump
from mmlsa.pipeline.score import ChunkStatus
from mmlsa.reporting.report import consensus_agreement, prior_agreement
from mmlsa.utils.logging import get_logger

logger = get_logger(__name__)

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
    """The aggregates in the order they are reported; a quantile is ``q`` and its percent.

    A level must be a whole percent, so that ``q75`` means 0.75 and nothing near it.
    """
    percents = [round(level * 100) for level in quantiles]
    for level, percent in zip(quantiles, percents, strict=True):
        if not 0 < percent < 100 or not math.isclose(level * 100, percent, abs_tol=1e-9):
            raise CheckError(
                f"experiment.aggregates.quantiles: {level} is not a whole percent from 1 to 99"
            )
    if len(set(percents)) != len(percents):
        raise CheckError(f"experiment.aggregates.quantiles: {list(quantiles)} names a level twice")
    return (MEAN, MEDIAN, *(f"q{percent}" for percent in percents), SHARE_ABOVE)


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


# ------------------------------------------------------------------------------ the check by scene


def scene_rows(
    config: Config,
    baseline: Baseline,
    runs: Sequence[RunDeltas],
    n_chunks: dict[str, int],
    sources: CorpusSources,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    """One row per play of the scene division, one per chunk of each, and the plays left out.

    A play is left out, with a sentence that says why, when the baseline's corpus does not hold it,
    when the run wrote it out more than once, or when its text no longer gives the number of
    chunks the run recorded in ``n_chunks``.
    """
    settings = config.experiment.aggregates
    table: list[dict[str, Any]] = []
    chunk_table: list[dict[str, Any]] = []
    left_out: list[str] = []
    for play in load_attribution(config.path(settings.scene_attribution)):
        if play.id not in baseline.scores:
            left_out.append(f"`{play.id}` is not in this run's corpus.")
            continue
        text = load_text(sources.by_id(play.id), config.root, directories_from_config(config))
        size, minimum = config.chunking.P, config.chunking.min_chunks
        copies = copies_needed(len(split_words(text)), size, minimum)
        if copies > 1:
            left_out.append(
                f"`{play.id}` was written out {copies} times in this run, so a chunk at a seam "
                "has no single place in the play."
            )
            continue
        chunks = chunk_text(text, size, creation_id=play.id, min_chunks=minimum)
        if n_chunks.get(play.id, len(chunks)) != len(chunks):
            left_out.append(
                f"`{play.id}` gives {len(chunks)} chunks now and the run recorded "
                f"{n_chunks[play.id]}, so its text is not the one the run read."
            )
            continue

        authors = chunk_authors(
            scene_of_words(text),
            [(chunk.word_start, chunk.word_end) for chunk in chunks],
            play,
            settings.scene_min_share,
        )
        by_chunk = [[run.get(play.id, {}).get(chunk.index) for run in runs] for chunk in chunks]
        values = mean_by_chunk(by_chunk)
        deltas = [list(in_run) for in_run in zip(*by_chunk, strict=True)]

        table.append(
            {
                "creation_id": play.id,
                "co_author": play.co_author,
                "n_chunks": len(chunks),
                **compare_authors([label for label, _ in authors], values, deltas),
                "citation": play.citation,
            }
        )
        chunk_table.extend(
            {
                "creation_id": play.id,
                "chunk_index": chunk.index,
                "word_start": chunk.word_start,
                "word_end": chunk.word_end,
                "co_author_share": share,
                "author": label,
                "value": value,
            }
            for chunk, (label, share), value in zip(chunks, authors, values, strict=True)
        )
    return table, chunk_table, left_out


# ---------------------------------------------------------------------------------- the command


def _yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise CheckError(f"{path} is missing; every aggregate is judged against it")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _noise_by_run(baseline_dir: Path) -> dict[int, str]:
    """The noise text of each run that had one, by run number, from the run's manifest."""
    manifest = json.loads((baseline_dir / "manifest.json").read_text(encoding="utf-8"))
    by_run = (manifest.get("noise") or {}).get("by_run") or {}
    return {int(number): str(text) for number, text in by_run.items()}


def _chunk_counts(baseline_dir: Path) -> dict[str, int]:
    """Each creation's number of chunks as the run recorded it in ``scores.csv``."""
    with (baseline_dir / "scores.csv").open(encoding="utf-8", newline="") as handle:
        return {
            row["creation_id"]: int(row["n_chunks"])
            for row in csv.DictReader(handle)
            if row.get("n_chunks")
        }


def _figure(value: Any) -> str:
    if value is None or value == "":
        return ""
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def _markdown(rows: list[dict[str, Any]], columns: Sequence[str]) -> list[str]:
    return [
        "| " + " | ".join(columns) + " |",
        "|" + "---|" * len(columns),
        *("| " + " | ".join(_figure(row[c]) for c in columns) + " |" for row in rows),
    ]


def render_summary(
    run_id: str,
    baseline: str,
    rows: list[dict[str, Any]],
    scenes: list[dict[str, Any]],
    left_out: list[str],
    n_cases: int,
) -> str:
    """Both tables and how to read them, as markdown."""
    aggregate_columns = [
        "aggregate",
        "tau",
        "n_suspicious",
        "consensus",
        "kappa",
        "apocryphal_auc",
        "separability",
        "label_changes",
        "label_changes_judged",
        "noise_above_tau",
    ]
    scene_columns = [
        "creation_id",
        "n_main",
        "mean_main",
        "n_co_author",
        "mean_co_author",
        "n_neither",
        "p_value",
        "shift_share",
        "runs_co_author_higher",
    ]
    lines = [
        "# Other aggregates of the chunk deltas, and the check by scene",
        "",
        f"Run `{run_id}`, against baseline `{baseline}`. Computed from the baseline's saved chunk "
        "deltas; no model is called. `docs/designs/aggregates-and-scenes.md`.",
        "",
        "**The mean is the method.** The other rows show what the same deltas say under another "
        "aggregate. None of them is used to choose one: choosing an aggregate because it gains a "
        f"consensus case would use the labels that success metric 3 tests. `consensus` is out of "
        f"{n_cases}.",
        "",
        "Each aggregate is taken over a creation's chunks in one run, averaged over the runs as "
        "Step 5 does, and thresholded by exact Otsu. `share_above` is the share of a creation's "
        "chunks above that run's chunk-level threshold. `label_changes` counts the creations whose "
        "label differs between runs when each run is thresholded on its own values, and "
        "`label_changes_judged` the same outside the exempt set of Stage 2.",
        "",
        *_markdown(rows, aggregate_columns),
        "",
        "## The check by scene",
        "",
    ]
    if scenes:
        lines += [
            "Inside a co-written play, the chunks of the scenes given to the co-author against the "
            "chunks of the other scenes. A chunk counts for an author when enough of its words "
            "stand in his scenes; `n_neither` counts the rest. `p_value` is the two-sided "
            "Mann-Whitney test, which treats chunks as independent and is therefore too small. "
            "`shift_share` is the share of positions, when the author labels are moved along the "
            "play, at which the difference of the two means is at least the observed one: a large "
            "share means a difference of this size is common for labels in this pattern. "
            "`runs_co_author_higher` counts the runs in which, alone, the co-author's mean is "
            "the higher.",
            "",
            *_markdown(scenes, scene_columns),
            "",
        ]
    else:
        lines += ["No play of the scene division could be compared in this run.", ""]
    if left_out:
        lines += ["Left out:", "", *(f"- {sentence}" for sentence in left_out), ""]
    return "\n".join(lines)


def run_aggregates(config: Config, baseline_id: str) -> Path:
    """Score a finished run under every aggregate and compare the scenes; return the new directory.

    Everything is computed, and the baseline is checked against its own scores, before the run
    directory is created, so a refusal writes nothing.
    """
    settings = config.experiment.aggregates
    names = aggregate_names(settings.quantiles)
    baseline = load_baseline(config, baseline_id)
    corpus = sorted(baseline.scores)
    runs = read_deltas(baseline.run_dir, config.run.M)
    noise_by_run = _noise_by_run(baseline.run_dir)
    texts = corpus + sorted(set(noise_by_run.values()) - set(corpus))
    per_run, thresholds = score(runs, texts, corpus, settings.quantiles)

    cases = _yaml(config.path(config.report.consensus_cases))
    prior = _yaml(config.path(config.report.compare_to_prior))
    sources = load_sources(config.path(config.corpus.sources))
    apocryphal = {source.id for source in sources.all_texts() if source.apocryphal}
    rows, final = aggregate_rows(per_run, corpus, noise_by_run, config, cases, prior, apocryphal)
    check_mean(final[MEAN], rows[0]["suspicious"].split(), baseline)
    scenes, scene_chunks, left_out = scene_rows(
        config, baseline, runs, _chunk_counts(baseline.run_dir), sources
    )

    ranks: dict[str, dict[str, int]] = {}
    for name in names:
        scored = [text for text in corpus if final[name][text] is not None]
        # Equal scores are ranked in the order of their ids.
        ordered = sorted(scored, key=lambda text: (-float(final[name][text] or 0.0), text))
        ranks[name] = {text: position for position, text in enumerate(ordered, start=1)}

    session = _open(config, "aggregates", calls=False)
    _write_table(session.run_dir / "aggregates.csv", rows)
    _write_table(
        session.run_dir / "scores.csv",
        [
            {"creation_id": text}
            | {name: final[name][text] for name in names}
            | {f"rank_{name}": ranks[name].get(text) for name in names}
            for text in corpus
        ],
    )
    if scenes:
        _write_table(session.run_dir / "scenes.csv", scenes)
        _write_table(session.run_dir / "scene_chunks.csv", scene_chunks)
    summary = render_summary(
        session.run_id, baseline_id, rows, scenes, left_out, len(cases.get("cases", []))
    )
    (session.run_dir / "summary.md").write_text(summary, encoding="utf-8", newline="\n")
    _dump(
        session.run_dir / "manifest.json",
        {
            "run_id": session.run_id,
            "experiment": "aggregates",
            "baseline": baseline_id,
            "started_utc": session.started.isoformat(),
            "ended_utc": datetime.now(UTC).isoformat(),
            "config_hash": config.config_hash(),
            "seed": config.run.seed,
            **session.code,
            "aggregates": list(names),
            "chunk_thresholds": thresholds,
            "plays_compared": [row["creation_id"] for row in scenes],
            "plays_left_out": left_out,
            "calls": {},
        },
    )
    logger.info("aggregates.complete", run_id=session.run_id, baseline=baseline_id)
    return session.run_dir
