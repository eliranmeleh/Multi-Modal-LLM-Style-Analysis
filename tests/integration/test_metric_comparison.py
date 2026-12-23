"""The distance and classifier comparison end to end on the mini corpus, fake provider (M16, E7).

The numbers mean nothing here, as everywhere the fake provider answers. What is checked is that the
comparison rescores a finished run without a call, reproduces the run's own threshold for the
specified method, writes one row per pair, never overwrites itself (R9), and survives the gaps a
real run can leave: a failed creation, a constant distance, a classifier that cannot split, a
missing run directory and a noise text without its chunks.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from mmlsa.distance.base import DistanceResult
from mmlsa.experiments import metrics, validation
from mmlsa.experiments.validation import CheckError
from mmlsa.pipeline.classify import ThresholdError
from mmlsa.pipeline.orchestrator import execute_run
from mmlsa.settings import build_config
from tests.conftest import CONFIGS_DIR

DISTANCES = ["fwed", "fw_freq_cosine", "fw_freq_manhattan", "signal", "combined"]
CORPUS = {"mini_alpha", "mini_beta", "mini_gamma"}
LIGHT = "experiment.metrics.classifiers=[otsu,gmm,kmedoids]"
"""Each Isolation Forest fit takes a fraction of a second; only the full-table test needs them."""


def mini(tmp_path: Path, *extra: str):
    """The mini configuration, writing under ``tmp_path``."""
    return build_config(
        CONFIGS_DIR / "mini.yaml",
        set_options=[
            f"run.out_dir={(tmp_path / 'runs').as_posix()}",
            f"llm.cache_dir={(tmp_path / 'cache').as_posix()}",
            *extra,
        ],
    )


@pytest.fixture
def config(tmp_path: Path):
    return mini(tmp_path)


@pytest.fixture
def light(tmp_path: Path):
    """The same run settings with three classifiers; ``experiment.*`` keys are free (I39)."""
    return mini(tmp_path, LIGHT)


@pytest.fixture
def baseline(config) -> str:
    return execute_run(config, run_id="baseline", progress=False).run_id


@pytest.fixture
def baseline_dir(config, baseline) -> Path:
    return config.path(config.run.out_dir) / baseline


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def noise_ids(baseline_dir: Path) -> set[str]:
    return {path.stem for path in (baseline_dir / "rewrites").rglob("*.jsonl")} - CORPUS


# -------------------------------------------------------------------------------------- the table


def test_the_table_has_a_row_for_every_pair(config, baseline) -> None:
    table = rows(metrics.run_metrics(config, baseline) / "comparison.csv")

    assert len(table) == 25
    assert {(row["distance"], row["classifier"]) for row in table} == {
        (d, c) for d in DISTANCES for c in config.experiment.metrics.classifiers
    }
    assert all(row["error"] == "" for row in table)
    for row in table:
        if not row["classifier"].startswith("isolation_forest"):
            assert row["monotone"] == "" and row["n_flagged"] == ""
        else:
            # What the forest flagged is never more than what lies above tau, and equal when monotone.
            flagged, suspicious = int(row["n_flagged"]), int(row["n_suspicious"])
            assert flagged <= suspicious
            assert row["monotone"] == str(flagged == suspicious)


def test_fwed_with_otsu_reproduces_the_baseline(light, baseline, baseline_dir) -> None:
    threshold = json.loads((baseline_dir / "threshold.json").read_text(encoding="utf-8"))
    assert threshold["method"] == "otsu_exact"

    table = rows(metrics.run_metrics(light, baseline) / "comparison.csv")
    (row,) = [r for r in table if (r["distance"], r["classifier"]) == ("fwed", "otsu")]

    assert float(row["tau"]) == pytest.approx(threshold["tau"], abs=1e-12)
    assert sorted(row["suspicious"].split()) == threshold["suspicious"]


def test_scores_have_a_row_per_creation_and_a_column_per_distance(
    light, baseline, baseline_dir
) -> None:
    table = rows(metrics.run_metrics(light, baseline) / "scores.csv")

    assert {row["creation_id"] for row in table} == CORPUS | noise_ids(baseline_dir)
    assert [c for c in table[0] if c not in {"creation_id", "role"}] == DISTANCES
    assert all(row["fwed"] != "" for row in table)


def test_the_summary_names_the_winner_and_qualifies_metric_three(light, baseline) -> None:
    run_dir = metrics.run_metrics(light, baseline)
    summary = (run_dir / "summary.md").read_text(encoding="utf-8")
    first = rows(run_dir / "comparison.csv")[0]

    assert f"**Winner: `{first['distance']}` with `{first['classifier']}`**" in summary
    assert "success metric 3 is not an independent test" in summary
    assert "remains the one measured on `fwed` with `otsu`" in summary
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["ended_utc"] and manifest["baseline"] == baseline


def test_a_second_call_never_overwrites_the_first(
    light, monkeypatch: pytest.MonkeyPatch, baseline
) -> None:
    """The run id is pinned, so the test does not depend on both calls falling in one minute."""
    monkeypatch.setattr(validation, "build_run_id", lambda config, **_: "pinned-metrics")
    run_dir = metrics.run_metrics(light, baseline)
    before = {path: path.read_bytes() for path in run_dir.rglob("*") if path.is_file()}

    with pytest.raises(CheckError, match="immutable"):
        metrics.run_metrics(light, baseline)

    assert {path: path.read_bytes() for path in run_dir.rglob("*") if path.is_file()} == before


# --------------------------------------------------------------------------------- the edge cases


def test_a_creation_failed_in_one_run_is_scored_from_the_other(
    light, baseline, baseline_dir
) -> None:
    """Review focus 1: no usable chunk in run 1 leaves the creation out of run 1 only."""
    path = baseline_dir / "rewrites" / "run_1" / "mini_alpha.jsonl"
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    path.write_text(
        "".join(json.dumps({**line, "status": "failed"}) + "\n" for line in lines),
        encoding="utf-8",
    )

    run_dir = metrics.run_metrics(light, baseline)

    scores = {row["creation_id"]: row for row in rows(run_dir / "scores.csv")}
    assert all(scores["mini_alpha"][d] != "" for d in DISTANCES)
    assert all(row["error"] == "" for row in rows(run_dir / "comparison.csv"))


class _Constant:
    """A distance that gives every chunk the same value."""

    name = "signal"

    def __call__(self, original: str, rewrite: str) -> DistanceResult:
        return DistanceResult(value=0.4, n_units_original=1, n_units_rewrite=1)


def test_a_constant_distance_and_a_failing_classifier_give_rows_not_crashes(
    light, monkeypatch: pytest.MonkeyPatch, baseline
) -> None:
    """Review focus 2: equal scores normalize to 0; a ThresholdError becomes the row's error."""
    real = metrics.build_distance
    monkeypatch.setattr(
        metrics,
        "build_distance",
        lambda name, path, **options: _Constant() if name == "signal" else real(name, path),
    )

    def cannot_split(scores):
        raise ThresholdError("no split")

    monkeypatch.setattr(metrics, "kmedoids_2", cannot_split)

    run_dir = metrics.run_metrics(light, baseline)

    assert all(float(row["signal"]) == pytest.approx(0.4) for row in rows(run_dir / "scores.csv"))
    table = rows(run_dir / "comparison.csv")
    failed = [row for row in table if row["classifier"] == "kmedoids"]
    assert len(failed) == 5
    assert all(row["error"] == "no split" and row["tau"] == "" for row in failed)
    assert table[-5:] == failed
    assert all(row["error"] == "" for row in table if row["classifier"] != "kmedoids")


@pytest.mark.parametrize("missing", ["rewrites/run_2", "chunks"])
def test_a_missing_run_directory_is_named(light, baseline, baseline_dir, missing: str) -> None:
    """Review focus 3."""
    target = baseline_dir / missing
    for path in sorted(target.rglob("*"), reverse=True):
        path.unlink() if path.is_file() else path.rmdir()
    target.rmdir()

    with pytest.raises(CheckError, match=missing.replace("/", r"[\\/]")):
        metrics.run_metrics(light, baseline)


def test_a_noise_text_without_chunks_is_skipped(light, baseline, baseline_dir) -> None:
    """Review focus 4: it has rewrites but no chunk file, so it is neither scored nor counted."""
    (noise,) = noise_ids(baseline_dir)
    (baseline_dir / "chunks" / f"{noise}.jsonl").unlink()

    run_dir = metrics.run_metrics(light, baseline)

    assert {row["creation_id"] for row in rows(run_dir / "scores.csv")} == CORPUS
    assert {row["noise_above_tau"] for row in rows(run_dir / "comparison.csv")} == {"0"}
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["noise_skipped"] == [noise]
