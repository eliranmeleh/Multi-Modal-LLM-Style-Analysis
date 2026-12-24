"""The result artifacts, produced from synthetic scores.

M4's acceptance criterion asks that ``scores.csv``, ``threshold.json`` and the scatter figure are
produced end to end without any of the LLM machinery existing yet.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
from matplotlib.figure import Figure

from mmlsa.pipeline.classify import classify, compute_threshold
from mmlsa.pipeline.score import (
    ChunkDelta,
    ChunkStatus,
    aggregate_creation,
    aggregate_run,
    scorable_scores,
)
from mmlsa.reporting import plots
from mmlsa.reporting.plots import _prepared, draw_figures, run_figures
from mmlsa.reporting.tables import (
    scores_frame,
    suspicious_table,
    write_scores_csv,
    write_threshold_json,
)

SYNTHETIC = {
    "text_a": [0.041, 0.043, 0.042],
    "text_b": [0.048, 0.050, 0.049],
    "text_c": [0.052, 0.051, 0.053],
    "text_d": [0.191, 0.195, 0.193],
    "text_e": [0.205, 0.209, 0.207],
}


@pytest.fixture
def scored() -> list:
    """Five creations with three runs each: three low, two clearly high."""
    creations = []
    for creation_id, per_run in SYNTHETIC.items():
        runs = [
            aggregate_run(
                creation_id,
                run_index,
                [ChunkDelta(creation_id, i, value, 400, ChunkStatus.OK) for i in range(5)],
            )
            for run_index, value in enumerate(per_run, start=1)
        ]
        creations.append(aggregate_creation(creation_id, runs))
    return creations


def test_the_full_offline_chain_produces_every_artifact(scored: list, tmp_path: Path) -> None:
    """Aggregate, threshold, classify, write. No provider involved anywhere in this path."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    classification = classify(ids, scores, threshold)

    frame = scores_frame(scored, classification)
    csv_path = write_scores_csv(frame, tmp_path / "scores.csv")
    json_path = write_threshold_json(threshold, classification, tmp_path / "threshold.json")
    figures = draw_figures(frame, threshold, tmp_path / "figures", borderline_band=0.01)

    assert [path.name for path in figures.values()] == [
        "sorted_scatter.png",
        "histogram.png",
        "run_variance.png",
    ]
    for path in (csv_path, json_path, *figures.values()):
        assert path.is_file()
        assert path.stat().st_size > 0


def test_every_scored_creation_gets_a_named_row_highest_first(scored: list) -> None:
    """A reader must be able to say which dot is which creation: one row each, named, in order."""
    ids, scores = scorable_scores(scored)
    classification = classify(ids, scores, compute_threshold(scores))
    frame = scores_frame(scored, classification, titles={"text_d": "The Fourth Text"})

    rows = _prepared(frame)

    assert rows["creation_id"].tolist() == ["text_e", "text_d", "text_c", "text_b", "text_a"]
    assert rows["name"].tolist()[:2] == ["text_e", "The Fourth Text"]


def test_a_figure_does_not_name_the_library_that_drew_it(scored: list, tmp_path: Path) -> None:
    """The version in the ``Software`` text would make the same picture another file elsewhere."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    frame = scores_frame(scored, classify(ids, scores, threshold))

    for path in draw_figures(frame, threshold, tmp_path, borderline_band=0.01).values():
        assert b"Software" not in path.read_bytes()


@pytest.mark.parametrize(
    ("runs", "expected"),
    [
        (3, ["run 1", "run 2", "run 3"]),
        (8, [f"run {index}" for index in range(1, 9)]),
        (9, ["one of the 9 runs"]),
        (20, ["one of the 20 runs"]),
    ],
)
def test_a_marker_shape_never_stands_for_two_runs(
    runs: int, expected: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """There are eight shapes. From nine runs on, two runs would share one, so none is named."""
    drawn = []

    def keep(figure: Figure, path: Path) -> Path:
        drawn.append(figure)
        return path

    monkeypatch.setattr(plots, "_save", keep)
    frame = pd.DataFrame(
        {
            "creation_id": ["a", "b"],
            "title": ["A", "B"],
            "score_mean": [0.2, 0.1],
            "label": ["suspicious", "authentic"],
        }
        | {f"s_{index}": [0.2, 0.1] for index in range(1, runs + 1)}
    )
    plots.run_variance(frame, tmp_path / "run_variance.png")
    legend = [text.get_text() for text in drawn[0].axes[0].get_legend().get_texts()]
    assert legend == [*expected, "suspicious creation", "authentic creation"]


def test_unscored_creations_are_left_out_of_the_figures(scored: list, tmp_path: Path) -> None:
    """A creation with no score is in the table with its reason, but has no dot to draw."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    frame = scores_frame(scored, classify(ids, scores, threshold))
    frame.loc[len(frame)] = {"creation_id": "text_z", "score_mean": None, "label": ""}

    assert "text_z" not in _prepared(frame)["creation_id"].tolist()
    assert draw_figures(frame, threshold, tmp_path)["scores"].is_file()


def test_the_score_figure_grows_with_the_number_of_creations(tmp_path: Path) -> None:
    """Each creation keeps a row of the same height, so names cannot overlap in a large corpus."""
    import matplotlib.image as mpimg
    import pandas as pd

    def drawn(count: int) -> int:
        values = [0.02 + 0.001 * i for i in range(count)]
        frame = pd.DataFrame(
            {
                "creation_id": [f"text_{i}" for i in range(count)],
                "title": [f"Text number {i}" for i in range(count)],
                "score_mean": values,
                "s_1": values,
                "s_2": values,
                "label": ["authentic"] * (count - 2) + ["suspicious"] * 2,
            }
        )
        threshold = compute_threshold(values)
        path = draw_figures(frame, threshold, tmp_path / str(count))["scores"]
        return int(mpimg.imread(path).shape[0])

    small, large = drawn(6), drawn(48)
    assert large > small * 3


def test_a_finished_run_is_redrawn_without_touching_it(scored: list, tmp_path: Path) -> None:
    """The report redraws a run's figures from its tables; the run directory stays as it was (R9)."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    classification = classify(ids, scores, threshold)
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    write_scores_csv(scores_frame(scored, classification), run_dir / "scores.csv")
    write_threshold_json(threshold, classification, run_dir / "threshold.json")
    (run_dir / "config.snapshot.yaml").write_text("classify:\n  borderline_band: 0.01\n")
    before = sorted((path.name, path.stat().st_mtime_ns) for path in run_dir.iterdir())

    figures = run_figures(run_dir, tmp_path / "out", highlight=["text_d"])

    assert all(path.is_file() and path.parent == tmp_path / "out" for path in figures.values())
    assert sorted((path.name, path.stat().st_mtime_ns) for path in run_dir.iterdir()) == before


def test_the_synthetic_case_separates_as_intended(scored: list) -> None:
    """The fixture has a known answer; if this fails the fixture is wrong, not the code."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    classification = classify(ids, scores, threshold)

    assert classification.suspicious == ["text_d", "text_e"]
    assert classification.authentic == ["text_a", "text_b", "text_c"]
    assert not threshold.flagged


def test_scores_csv_has_one_column_per_run_and_the_summary_columns(scored: list) -> None:
    """The layout named in docs/ARCHITECTURE.md section 6."""
    frame = scores_frame(scored)

    for column in ("creation_id", "n_chunks", "score_mean", "score_std", "s_1", "s_2", "s_3"):
        assert column in frame.columns
    assert len(frame) == len(SYNTHETIC)
    assert list(frame["creation_id"]) == sorted(SYNTHETIC)


def test_unscorable_creations_appear_in_the_table_with_their_reason() -> None:
    """A creation that produced no score must be visible in the output, not silently absent."""
    dead = aggregate_creation(
        "text_z",
        [aggregate_run("text_z", 1, [ChunkDelta("text_z", 0, 0.0, 400, ChunkStatus.FAILED)])],
    )
    frame = scores_frame([dead])

    assert list(frame["creation_id"]) == ["text_z"]
    assert (
        frame.loc[0, "score_mean"] is None
        or frame.loc[0, "score_mean"] != frame.loc[0, "score_mean"]
    )
    assert frame.loc[0, "unreliable"]
    assert frame.loc[0, "unreliable_reason"]


def test_threshold_json_records_the_flags_even_when_empty(scored: list, tmp_path: Path) -> None:
    """The absence of a warning is recorded as a fact, not inferred from a missing key."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    classification = classify(ids, scores, threshold)

    path = write_threshold_json(threshold, classification, tmp_path / "threshold.json")
    payload = json.loads(path.read_text(encoding="utf-8"))

    assert payload["method"] == "otsu_exact"
    assert payload["flagged"] is False
    assert payload["diagnostics"]["flags"] == []
    assert payload["suspicious"] == ["text_d", "text_e"]
    assert payload["n_suspicious"] == 2


def test_threshold_json_is_serializable_with_numpy_values(scored: list, tmp_path: Path) -> None:
    """The diagnostics carry numpy scalars; the writer must not choke on them."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    classification = classify(ids, scores, threshold)

    path = write_threshold_json(threshold, classification, tmp_path / "threshold.json")
    payload = json.loads(path.read_text(encoding="utf-8"))

    assert isinstance(payload["diagnostics"]["separability"], float)
    assert isinstance(payload["diagnostics"]["n_candidate_splits"], int)


def test_suspicious_table_is_sorted_by_score_descending(scored: list) -> None:
    """The report lists the strongest cases first."""
    ids, scores = scorable_scores(scored)
    threshold = compute_threshold(scores)
    classification = classify(ids, scores, threshold)

    table = suspicious_table(scores_frame(scored, classification))

    assert list(table["creation_id"]) == ["text_e", "text_d"]
