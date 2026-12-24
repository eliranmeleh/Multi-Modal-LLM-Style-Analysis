"""The distance and classifier comparison (milestone M16, experiment E7).

A finished run, the baseline, already holds every chunk and every rewrite. This experiment rescores
those rewrites under each configured distance, applies Step 5 exactly as the run did, and classifies
each distance's scores with each configured classifier. It makes **no model call**.

* **Distances.** The registry's distances, plus ``combined``: each distance's per-creation scores
  min-max normalized over the corpus only, then averaged. The noise texts use the same transform.
* **Classifiers.** ``otsu``, ``gmm``, ``kmedoids``, ``isolation_forest`` and
  ``isolation_forest_fixed``, the last one told in advance what share to flag.
* **The table.** One row per pair, sorted by consensus, then separability, then fewest unstable
  creations. Choosing by consensus uses the known cases, so the winner's success metric 3 is not an
  independent test; metric 3 stays the one measured on ``fwed`` with ``otsu``.

See ``docs/designs/M16-distance-and-classifier-comparison.md``.
"""

from __future__ import annotations

import json
import math
import statistics
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from mmlsa.config import Config
from mmlsa.distance.base import StyleDistance
from mmlsa.distance.registry import available, build_distance
from mmlsa.experiments.validation import (
    CheckError,
    _open,
    _read_scores,
    _write_table,
    label_for,
    load_baseline,
)
from mmlsa.pipeline.classify import (
    SUSPICIOUS,
    ThresholdError,
    ThresholdResult,
    gmm_2,
    isolation_forest,
    kmedoids_2,
    otsu_exact,
)
from mmlsa.pipeline.orchestrator import _dump
from mmlsa.pipeline.score import (
    ChunkDelta,
    ChunkStatus,
    CreationScore,
    aggregate_creation,
    aggregate_run,
)
from mmlsa.reporting.report import consensus_agreement, prior_agreement
from mmlsa.utils.logging import get_logger

logger = get_logger(__name__)

COMBINED = "combined"
CLASSIFIERS = ("otsu", "gmm", "kmedoids", "isolation_forest", "isolation_forest_fixed")


# --------------------------------------------------------------------------------------- names


def check_names(config: Config) -> None:
    """Refuse an unknown distance or classifier before anything is read."""
    settings = config.experiment.metrics
    known = [*available(), COMBINED]
    for key, names, allowed in (
        ("distances", settings.distances, known),
        ("classifiers", settings.classifiers, list(CLASSIFIERS)),
    ):
        unknown = [name for name in names if name not in allowed]
        if unknown or not names:
            problem = f"unknown names {unknown}" if unknown else "nothing to compare"
            raise CheckError(
                f"experiment.metrics.{key}: {problem}. Available: {', '.join(allowed)}"
            )
    if all(name == COMBINED for name in settings.distances):
        raise CheckError(
            "experiment.metrics.distances: 'combined' needs at least one other distance"
        )


# ------------------------------------------------------------------------------------ rescoring


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _build(name: str, words_path: str, config: Config) -> StyleDistance:
    """A registered distance; ``signal`` gets the experiment's window and its rule for numbers."""
    if name == "signal":
        options = config.experiment.metrics
        return build_distance(
            name,
            words_path,
            window=options.signal_window,
            skip_numbers=options.signal_skip_numbers,
        )
    return build_distance(name, words_path)


def _run_dirs(baseline_dir: Path, runs: int) -> list[Path]:
    """``rewrites/run_<i>`` for every run, or a refusal naming the first one missing."""
    directories = [baseline_dir / "rewrites" / f"run_{i}" for i in range(1, runs + 1)]
    for directory in [baseline_dir / "chunks", *directories]:
        if not directory.is_dir():
            raise CheckError(f"baseline '{baseline_dir.name}' has no {directory}")
    return directories


def noise_ids(baseline_dir: Path, runs: int, corpus: set[str]) -> list[str]:
    """The texts with rewrites that are not in the corpus: the injected noise."""
    found = {path.stem for d in _run_dirs(baseline_dir, runs) for path in d.glob("*.jsonl")}
    return sorted(found - corpus)


def _delta(name: str, row: dict[str, Any], chunks: dict[int, str], distance: Any) -> ChunkDelta:
    """One saved rewrite measured as ``to_chunk_deltas`` measures it in the run."""
    index = int(row["chunk_index"])
    if row["status"] != ChunkStatus.OK.value:
        return ChunkDelta(name, index, 0.0, int(row["n_words_original"]), ChunkStatus.FAILED)
    if index not in chunks:
        raise CheckError(f"'{name}' has a rewrite of chunk {index} but no such chunk")
    result = distance(chunks[index], row["rewrite"])
    return ChunkDelta(
        name, index, result.value, int(row["n_words_original"]), degenerate=result.degenerate
    )


def rescore(baseline_dir: Path, config: Config) -> dict[str, dict[str, CreationScore]]:
    """Every scorable text's Step 5 score under every configured distance but ``combined``.

    A noise text whose chunk file is missing is skipped; a corpus creation's is an error.
    """
    runs = config.run.M
    corpus = set(_read_scores(baseline_dir)[0])
    directories = _run_dirs(baseline_dir, runs)
    words = str(config.path(config.distance.function_words))
    distances = {
        name: _build(name, words, config)
        for name in config.experiment.metrics.distances
        if name != COMBINED
    }

    result: dict[str, dict[str, CreationScore]] = {name: {} for name in distances}
    for name in sorted(corpus) + noise_ids(baseline_dir, runs, corpus):
        chunk_file = baseline_dir / "chunks" / f"{name}.jsonl"
        if not chunk_file.is_file():
            if name in corpus:
                raise CheckError(f"baseline '{baseline_dir.name}' has no {chunk_file}")
            logger.warning("metrics.noise_skipped", creation_id=name, missing=str(chunk_file))
            continue
        chunks = {int(c["chunk_index"]): c["text"] for c in _read_jsonl(chunk_file)}
        per_run: dict[str, list[Any]] = {d: [] for d in distances}
        for run_index, directory in enumerate(directories, start=1):
            path = directory / f"{name}.jsonl"
            if not path.is_file():
                if name in corpus:
                    raise CheckError(f"baseline '{baseline_dir.name}' has no {path}")
                continue  # a noise text is injected into one run only
            saved = _read_jsonl(path)
            for d, distance in distances.items():
                deltas = [_delta(name, row, chunks, distance) for row in saved]
                per_run[d].append(aggregate_run(name, run_index, deltas))
        for d in distances:
            result[d][name] = aggregate_creation(
                name,
                per_run[d],
                std_ddof=config.aggregate.std_ddof,
                max_failed_fraction=config.rewrite.max_failed_fraction,
            )
    return result


def combine(
    scores: dict[str, dict[str, float | None]], corpus: set[str]
) -> dict[str, float | None]:
    """The mean of each distance's scores, min-max normalized over ``corpus`` only.

    Other texts are mapped by the same transform, so they may fall outside ``[0, 1]``. A distance
    whose corpus scores are all equal maps everything to 0; "equal" allows for floating error, since
    a mean of equal deltas can differ from them in the last digit. A text unscored under any
    distance stays unscored.
    """
    normalized: list[dict[str, float | None]] = []
    for values in scores.values():
        base = [v for name, v in values.items() if name in corpus and v is not None]
        low, high = (min(base), max(base)) if base else (0.0, 0.0)
        flat = math.isclose(low, high, rel_tol=1e-9, abs_tol=1e-12)
        normalized.append(
            {
                name: None if v is None else (0.0 if flat else (v - low) / (high - low))
                for name, v in values.items()
            }
        )
    names = {name for values in normalized for name in values}
    combined: dict[str, float | None] = {}
    for name in names:
        parts = [values.get(name) for values in normalized]
        present = [p for p in parts if p is not None]
        combined[name] = statistics.fmean(present) if len(present) == len(parts) else None
    return combined


# ---------------------------------------------------------------------------------- classifying


def classify_with(name: str, scores: list[float], config: Config) -> ThresholdResult:
    """``tau`` for one set of scores by a comparison classifier's name."""
    seed = config.run.seed
    if name == "otsu":
        return otsu_exact(scores)
    if name == "gmm":
        return gmm_2(scores, seed=seed)
    if name == "kmedoids":
        return kmedoids_2(scores)
    if name == "isolation_forest":
        return isolation_forest(scores, seed=seed)
    if name == "isolation_forest_fixed":
        contamination = config.experiment.metrics.contamination
        return isolation_forest(scores, contamination=contamination, seed=seed)
    raise CheckError(f"unknown classifier '{name}'. Available: {', '.join(CLASSIFIERS)}")


def _labels(
    scores: dict[str, float | None], tau: float, band: float
) -> tuple[dict[str, str], set[str]]:
    """Each text's label against ``tau``, and the borderline ones, by ``label_for``."""
    labels: dict[str, str] = {}
    borderline: set[str] = set()
    for name, value in scores.items():
        labels[name], near = label_for(value, tau, band)
        if near:
            borderline.add(name)
    return labels, borderline


def unstable_count(
    classifier: str,
    per_run: dict[str, list[float | None]],
    corpus: Sequence[str],
    exempt: set[str],
    config: Config,
) -> int | None:
    """Creations outside ``exempt`` whose label changes when each run is classified on its own.

    A creation unscored in a run is left out of that run's threshold and is no label change, as in
    Stage 2 (``stability_rows``). None when some run cannot be thresholded.
    """
    runs = len(next(iter(per_run.values()), []))
    by_run: list[dict[str, str]] = []
    for r in range(runs):
        scores = {name: per_run[name][r] for name in corpus}
        scored = [v for v in scores.values() if v is not None]
        try:
            tau = classify_with(classifier, scored, config).tau
        except ThresholdError:
            return None
        by_run.append(_labels(scores, tau, 0.0)[0])
    return sum(
        1
        for name in corpus
        if name not in exempt and len({labels[name] for labels in by_run} - {"unscored"}) > 1
    )


VARIANTS = ("isolation_forest_fixed",)
"""Classifiers reported beside the others but never named the winner: told in advance what share
to flag, their counts cannot be compared with the rest (design section 5)."""


def pick_winner(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The first sorted row that has a threshold and is not a variant, or None."""
    return next(
        (row for row in rows if not row["error"] and row["classifier"] not in VARIANTS), None
    )


def sort_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Consensus (highest first), then separability (highest first), then unstable (fewest first).

    A missing value sorts last, so a row with an error ends the table. Kappa is never used to sort.
    """

    def key(row: dict[str, Any]) -> tuple[Any, ...]:
        consensus, separability, unstable = row["consensus"], row["separability"], row["unstable"]
        return (
            consensus is None,
            -(consensus or 0),
            separability is None,
            -(separability or 0.0),
            unstable is None,
            unstable or 0,
        )

    return sorted(rows, key=key)


def comparison_rows(
    final: dict[str, dict[str, float | None]],
    per_run: dict[str, dict[str, list[float | None]]],
    corpus: Sequence[str],
    config: Config,
    cases: dict[str, Any],
    prior: dict[str, Any],
) -> list[dict[str, Any]]:
    """One row per distance and classifier, sorted as ``sort_rows`` sorts."""
    exempt = set(config.experiment.sensitivity.exempt)
    band = config.classify.borderline_band
    rows: list[dict[str, Any]] = []
    for distance, scores in final.items():
        corpus_scores = {name: scores.get(name) for name in corpus}
        values = [v for v in corpus_scores.values() if v is not None]
        try:
            separability = float(otsu_exact(values).diagnostics["separability"])
        except ThresholdError:
            separability = None
        noise = {name: v for name, v in scores.items() if name not in corpus and v is not None}
        for classifier in config.experiment.metrics.classifiers:
            row: dict[str, Any] = {
                "distance": distance,
                "classifier": classifier,
                "tau": None,
                "n_suspicious": None,
                "suspicious": "",
                "borderline": "",
                "consensus": None,
                "kappa": None,
                "separability": separability,
                "unstable": None,
                "noise_above_tau": None,
                "n_flagged": None,
                "monotone": None,
                "error": "",
            }
            try:
                threshold = classify_with(classifier, values, config)
            except ThresholdError as exc:
                row["error"] = str(exc)
                rows.append(row)
                continue
            tau = threshold.tau
            labels, near = _labels(corpus_scores, tau, band)
            suspicious = sorted(name for name, label in labels.items() if label == SUSPICIOUS)
            row.update(
                tau=tau,
                n_suspicious=len(suspicious),
                suspicious=" ".join(suspicious),
                borderline=" ".join(sorted(near)),
                consensus=consensus_agreement(labels, corpus_scores, cases).n_correct,
                kappa=prior_agreement(labels, prior).kappa,
                unstable=unstable_count(classifier, per_run[distance], corpus, exempt, config),
                noise_above_tau=sum(1 for v in noise.values() if v > tau),
                n_flagged=threshold.diagnostics.get("n_flagged"),
                monotone=threshold.diagnostics.get("monotone"),
            )
            rows.append(row)
    return sort_rows(rows)


# ---------------------------------------------------------------------------------- the command


def _yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise CheckError(f"{path} is missing; the comparison judges every pair against it")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _figure(value: Any) -> str:
    if value is None or value == "":
        return ""
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def render_summary(
    run_id: str,
    baseline: str,
    rows: list[dict[str, Any]],
    winner: dict[str, Any] | None,
    n_cases: int,
    skipped: list[str],
) -> str:
    """The sorted table and how to read it, as markdown."""
    specified = next(
        (r for r in rows if (r["distance"], r["classifier"]) == ("fwed", "otsu")), None
    )
    if winner is None:
        headline = "**No pair produced a threshold.**"
    else:
        headline = (
            f"**Winner: `{winner['distance']}` with `{winner['classifier']}`**: consensus "
            f"{winner['consensus']} of {n_cases}, separability {_figure(winner['separability'])}, "
            f"unstable {_figure(winner['unstable'])}."
        )
    metric_3 = (
        f"{specified['consensus']} of {n_cases}"
        if specified and specified["consensus"] is not None
        else "not in this table"
    )
    columns = [
        "distance",
        "classifier",
        "tau",
        "n_suspicious",
        "consensus",
        "kappa",
        "separability",
        "unstable",
        "noise_above_tau",
        "n_flagged",
        "monotone",
        "error",
    ]
    lines = [
        "# Distance and classifier comparison (M16, E7)",
        "",
        f"Run `{run_id}`, against baseline `{baseline}`. The baseline's saved rewrites are "
        "rescored; no model is called. `docs/designs/M16-distance-and-classifier-comparison.md`.",
        "",
        headline,
        "",
        "The winner is chosen by consensus, which uses the known consensus cases, so the winner's "
        "success metric 3 is not an independent test. Success metric 3 remains the one measured on "
        f"`fwed` with `otsu`: {metric_3}.",
        "",
        "Sorted by consensus (highest first), then separability (highest first), then unstable "
        "(fewest first). Kappa is reported but never used to sort. Separability is Otsu's ratio on "
        "a distance's scores, so it is the same for every classifier of one distance and does not "
        "compare classifiers: among rows with the same consensus the rule picks the distance "
        "first, and `unstable` then picks the classifier.",
        "",
        "`isolation_forest_fixed` is told in advance what share to flag, so its `n_suspicious` "
        "cannot be compared with the others', and it is never named the winner. `n_flagged` is how "
        "many scores above the median the Isolation Forest itself flagged. `monotone` is False "
        "where it left a score above `tau` unflagged, and `n_suspicious` is then larger than "
        "`n_flagged`.",
        "",
        "| " + " | ".join(columns) + " |",
        "|" + "---|" * len(columns),
        *("| " + " | ".join(_figure(row[c]) for c in columns) + " |" for row in rows),
        "",
    ]
    if skipped:
        lines += [f"Noise texts skipped for want of their chunks: {', '.join(skipped)}.", ""]
    return "\n".join(lines)


def run_metrics(config: Config, baseline_id: str) -> Path:
    """Rescore a finished run under every distance and classifier; return the new run directory."""
    check_names(config)
    baseline = load_baseline(config, baseline_id)
    corpus = sorted(baseline.scores)
    runs = config.run.M
    scored = rescore(baseline.run_dir, config)

    final = {d: {n: s.score for n, s in by_name.items()} for d, by_name in scored.items()}
    per_run = {d: {n: by_name[n].per_run for n in corpus} for d, by_name in scored.items()}
    if COMBINED in config.experiment.metrics.distances:
        final[COMBINED] = combine(dict(final), set(corpus))
        each_run = [
            combine(
                {d: {n: values[n][r] for n in corpus} for d, values in per_run.items()}, set(corpus)
            )
            for r in range(runs)
        ]
        per_run[COMBINED] = {n: [each_run[r][n] for r in range(runs)] for n in corpus}
    order = config.experiment.metrics.distances
    final = {d: final[d] for d in order}

    cases = _yaml(config.path(config.report.consensus_cases))
    rows = comparison_rows(
        final, per_run, corpus, config, cases, _yaml(config.path(config.report.compare_to_prior))
    )
    noise_all = noise_ids(baseline.run_dir, runs, set(corpus))
    noise = [n for n in noise_all if n in final[order[0]]]
    skipped = [n for n in noise_all if n not in noise]

    session = _open(config, "metrics", calls=False)
    _write_table(session.run_dir / "comparison.csv", rows)
    _write_table(
        session.run_dir / "scores.csv",
        [
            {"creation_id": n, "role": "noise" if n in noise else "corpus"}
            | {d: final[d].get(n) for d in order}
            for n in corpus + noise
        ],
    )
    winner = pick_winner(rows)
    summary = render_summary(
        session.run_id, baseline_id, rows, winner, len(cases.get("cases", [])), skipped
    )
    (session.run_dir / "summary.md").write_text(summary, encoding="utf-8", newline="\n")
    _dump(
        session.run_dir / "manifest.json",
        {
            "run_id": session.run_id,
            "experiment": "metrics",
            "baseline": baseline_id,
            "started_utc": session.started.isoformat(),
            "ended_utc": datetime.now(UTC).isoformat(),
            "config_hash": config.config_hash(),
            "seed": config.run.seed,
            **session.code,
            "distances": order,
            "classifiers": config.experiment.metrics.classifiers,
            "winner": [winner["distance"], winner["classifier"]] if winner else None,
            "noise_scored": noise,
            "noise_skipped": skipped,
            "calls": {},
        },
    )
    logger.info("metrics.complete", run_id=session.run_id, baseline=baseline_id)
    return session.run_dir
