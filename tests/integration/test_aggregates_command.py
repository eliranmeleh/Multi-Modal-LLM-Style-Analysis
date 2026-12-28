"""``experiment aggregates`` end to end (#85).

On the mini corpus under the fake provider the numbers mean nothing; what is checked there is that
the command reads a finished run without a call, gives the run's own result again in its ``mean``
row, writes its files, and never touches the baseline (R9).

On the two committed runs the numbers are the point: the command must give again what issue #85
published from scripts outside the repository, from the committed files alone.
"""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mmlsa.cli import app
from mmlsa.experiments import aggregates
from mmlsa.experiments.validation import CheckError
from mmlsa.pipeline.orchestrator import execute_run
from mmlsa.settings import build_config
from tests.conftest import CONFIGS_DIR, REPO_ROOT

CORPUS = {"mini_alpha", "mini_beta", "mini_gamma"}
NAMES = ["mean", "median", "q75", "q90", "share_above"]
RECORD = "20261216T1757-ff6f0132-s20260731-full"
TEN_RUNS = "20261223T2019-1b9c7c3b-s20260731-full"


def options(tmp_path: Path) -> list[str]:
    return [
        f"run.out_dir={(tmp_path / 'runs').as_posix()}",
        f"llm.cache_dir={(tmp_path / 'cache').as_posix()}",
    ]


@pytest.fixture
def config(tmp_path: Path):
    """The mini configuration, writing under ``tmp_path``."""
    return build_config(CONFIGS_DIR / "mini.yaml", set_options=options(tmp_path))


@pytest.fixture
def baseline(config) -> str:
    return execute_run(config, run_id="baseline", progress=False).run_id


@pytest.fixture
def baseline_dir(config, baseline) -> Path:
    return config.path(config.run.out_dir) / baseline


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def files(run_dir: Path) -> dict[str, bytes]:
    """Every file of a run directory but its log, which the logger of this process still holds."""
    return {
        path.relative_to(run_dir).as_posix(): path.read_bytes()
        for path in run_dir.rglob("*")
        if path.is_file() and "logs" not in path.relative_to(run_dir).parts
    }


def new_runs(config) -> list[Path]:
    return sorted(config.path(config.run.out_dir).glob("*-aggregates"))


# ---------------------------------------------------------------------------- on the mini corpus


def test_the_command_writes_its_files_and_leaves_the_baseline_alone(
    config, baseline, baseline_dir
) -> None:
    before = files(baseline_dir)

    run_dir = aggregates.run_aggregates(config, baseline)

    assert {path.name for path in run_dir.iterdir()} >= {
        "aggregates.csv",
        "scores.csv",
        "summary.md",
        "manifest.json",
        "config.snapshot.yaml",
        "code_version.json",
    }
    assert [row["aggregate"] for row in rows(run_dir / "aggregates.csv")] == NAMES
    assert files(baseline_dir) == before
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert (manifest["experiment"], manifest["baseline"]) == ("aggregates", baseline)
    assert manifest["calls"] == {}
    assert manifest["aggregates"] == NAMES


def test_the_mean_row_is_the_baselines_own_result(config, baseline, baseline_dir) -> None:
    threshold = json.loads((baseline_dir / "threshold.json").read_text(encoding="utf-8"))

    table = rows(aggregates.run_aggregates(config, baseline) / "aggregates.csv")

    assert float(table[0]["tau"]) == pytest.approx(threshold["tau"], abs=1e-6)
    assert sorted(table[0]["suspicious"].split()) == threshold["suspicious"]


def test_scores_have_a_score_and_a_rank_under_every_aggregate(config, baseline) -> None:
    table = rows(aggregates.run_aggregates(config, baseline) / "scores.csv")

    assert {row["creation_id"] for row in table} == CORPUS
    assert list(table[0]) == ["creation_id", *NAMES, *(f"rank_{name}" for name in NAMES)]
    assert sorted(int(row["rank_mean"]) for row in table) == [1, 2, 3]
    highest = max(table, key=lambda row: float(row["mean"]))
    assert highest["rank_mean"] == "1"


def test_a_play_the_corpus_does_not_hold_is_named_in_the_summary(config, baseline) -> None:
    """The shipped division names two plays of the full corpus; the mini corpus has neither."""
    run_dir = aggregates.run_aggregates(config, baseline)
    summary = (run_dir / "summary.md").read_text(encoding="utf-8")

    assert "`king_henry_viii` is not in this run's corpus" in summary
    assert not (run_dir / "scenes.csv").exists()
    assert not (run_dir / "scene_chunks.csv").exists()


def with_division(tmp_path: Path, scene: str, *extra: str):
    """The mini configuration with a division that gives one scene of ``mini_alpha`` away."""
    division = tmp_path / "scenes.yaml"
    division.write_text(
        f'plays:\n  - id: mini_alpha\n    co_author: "X"\n    co_author_scenes: ["{scene}"]\n',
        encoding="utf-8",
    )
    return build_config(
        CONFIGS_DIR / "mini.yaml",
        set_options=[
            *options(tmp_path),
            f"experiment.aggregates.scene_attribution={division.as_posix()}",
            *extra,
        ],
    )


def test_a_play_written_out_more_than_once_is_left_out(tmp_path: Path) -> None:
    """With a minimum of five chunks the run writes ``mini_alpha``, three chunks long, out twice."""
    config = with_division(tmp_path, "1.1", "chunking.min_chunks=5")
    baseline = execute_run(config, run_id="repeated", progress=False).run_id

    run_dir = aggregates.run_aggregates(config, baseline)

    assert "`mini_alpha` was written out 2 times in this run" in (run_dir / "summary.md").read_text(
        encoding="utf-8"
    )
    assert not (run_dir / "scenes.csv").exists()
    assert len(rows(run_dir / "aggregates.csv")) == len(NAMES)


def test_a_play_whose_text_no_longer_gives_the_runs_chunks_is_left_out(
    tmp_path: Path, baseline, baseline_dir
) -> None:
    """The run recorded nine chunks for a text that gives three: it is not the text the run read."""
    table = rows(baseline_dir / "scores.csv")
    for row in table:
        if row["creation_id"] == "mini_alpha":
            row["n_chunks"] = "9"
    with (baseline_dir / "scores.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    run_dir = aggregates.run_aggregates(with_division(tmp_path, "1.1"), baseline)

    assert "`mini_alpha` gives 3 chunks now and the run recorded 9" in (
        run_dir / "summary.md"
    ).read_text(encoding="utf-8")
    assert not (run_dir / "scenes.csv").exists()


def test_a_play_whose_every_chunk_is_one_authors_is_written_without_a_test(
    tmp_path: Path, baseline
) -> None:
    """``mini_alpha`` is one scene, so with it given away the other author has no chunk."""
    run_dir = aggregates.run_aggregates(with_division(tmp_path, "1.1"), baseline)
    (row,) = rows(run_dir / "scenes.csv")
    chunks = rows(run_dir / "scene_chunks.csv")

    assert (row["creation_id"], row["n_main"], row["n_co_author"]) == ("mini_alpha", "0", "3")
    assert (row["p_value"], row["shift_share"], row["runs_co_author_higher"]) == ("", "", "")
    assert [(c["chunk_index"], c["author"]) for c in chunks] == [
        ("0", "co_author"),
        ("1", "co_author"),
        ("2", "co_author"),
    ]
    assert float(chunks[0]["co_author_share"]) == pytest.approx(118 / 120)  # "ACT I" precedes it


def test_a_division_that_names_a_scene_the_text_lacks_stops_the_command(
    tmp_path: Path, baseline
) -> None:
    config = with_division(tmp_path, "9.9")

    with pytest.raises(CheckError, match=r"9\.9"):
        aggregates.run_aggregates(config, baseline)
    assert new_runs(config) == []


def test_a_changed_scores_file_stops_the_command_and_writes_nothing(
    config, baseline, baseline_dir
) -> None:
    table = rows(baseline_dir / "scores.csv")
    table[0]["score_mean"] = str(float(table[0]["score_mean"]) + 0.01)
    with (baseline_dir / "scores.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    with pytest.raises(CheckError, match="does not reproduce"):
        aggregates.run_aggregates(config, baseline)
    assert new_runs(config) == []


def test_the_command_line_prints_a_line_for_every_aggregate(tmp_path: Path, baseline) -> None:
    arguments = ["experiment", "aggregates", "--config", str(CONFIGS_DIR / "mini.yaml")]
    for option in options(tmp_path):
        arguments += ["--set", option]

    result = CliRunner().invoke(app, [*arguments, "--baseline", baseline])
    missing = CliRunner().invoke(app, [*arguments, "--baseline", "no-such-run"])

    assert result.exit_code == 0, result.output
    assert all(name in result.output for name in NAMES)
    assert missing.exit_code == 2


# --------------------------------------------------------------- the published numbers of #85


def aggregates_of(run_id: str, tmp_path: Path, *extra: str) -> Path:
    """Run the command on the committed files of ``run_id``, copied so that nothing is written here."""
    source = REPO_ROOT / "runs" / run_id
    target = tmp_path / "runs" / run_id
    target.mkdir(parents=True)
    for name in ("scores.csv", "threshold.json", "manifest.json", "config.snapshot.yaml"):
        shutil.copy(source / name, target / name)
    for name in ("deltas", "profiles"):
        shutil.copytree(source / name, target / name)
    config = build_config(CONFIGS_DIR / "full.yaml", set_options=[*options(tmp_path), *extra])
    return aggregates.run_aggregates(config, run_id)


def by(path: Path, key: str) -> dict[str, dict[str, str]]:
    return {row[key]: row for row in rows(path)}


def test_the_run_of_record_gives_the_published_table_of_aggregates(tmp_path: Path) -> None:
    run_dir = aggregates_of(RECORD, tmp_path)
    table = by(run_dir / "aggregates.csv", "aggregate")
    published = {  # tau, suspicious, consensus, kappa, AUC, separability, label changes
        "mean": (0.0487, 9, 1, 0.135, 0.903, 0.741, 5),
        "median": (0.0379, 10, 1, 0.099, 0.939, 0.745, 5),
        "q75": (0.0666, 10, 2, 0.205, 0.921, 0.735, 9),
        "q90": (0.0994, 9, 1, 0.135, 0.876, 0.694, 14),
        "share_above": (0.2569, 10, 2, 0.205, 0.901, 0.741, 3),
    }

    assert list(table) == NAMES
    for name, (tau, n, consensus, kappa, auc, separability, changes) in published.items():
        row = table[name]
        assert float(row["tau"]) == pytest.approx(tau, abs=5e-5), name
        assert (int(row["n_suspicious"]), int(row["consensus"])) == (n, consensus), name
        assert float(row["kappa"]) == pytest.approx(kappa, abs=5e-4), name
        assert float(row["apocryphal_auc"]) == pytest.approx(auc, abs=5e-4), name
        assert float(row["separability"]) == pytest.approx(separability, abs=5e-4), name
        assert int(row["label_changes"]) == changes, name
        assert int(row["noise_above_tau"]) == 2, name

    ranks = by(run_dir / "scores.csv", "creation_id")
    published_ranks = {
        "king_henry_viii": [9, 9, 10, 9, 10],
        "king_henry_vi_part_1": [12, 13, 9, 12, 9],
        "the_life_of_timon_of_athens": [22, 20, 24, 31, 27],
        "king_henry_vi_part_2": [37, 42, 38, 38, 40],
        "king_henry_vi_part_3": [42, 36, 37, 43, 38],
    }
    for creation, expected in published_ranks.items():
        assert [int(ranks[creation][f"rank_{name}"]) for name in NAMES] == expected, creation


def test_the_run_of_record_gives_the_published_check_by_scene(tmp_path: Path) -> None:
    scenes = by(aggregates_of(RECORD, tmp_path) / "scenes.csv", "creation_id")
    first, second = scenes["king_henry_viii"], scenes["the_life_of_timon_of_athens"]

    assert (int(first["n_main"]), int(first["n_co_author"])) == (21, 32)
    assert float(first["mean_main"]) == pytest.approx(0.0534, abs=5e-5)
    assert float(first["mean_co_author"]) == pytest.approx(0.0476, abs=5e-5)
    # Published as 0.56. scipy's default gives 0.5545 and its exact method 0.5577; the default is
    # the one that gives the other three published p-values, so it is the one pinned here.
    assert float(first["p_value"]) == pytest.approx(0.5545, abs=5e-5)
    assert (int(second["n_main"]), int(second["n_co_author"])) == (31, 16)
    assert float(second["mean_main"]) == pytest.approx(0.0306, abs=5e-5)
    assert float(second["mean_co_author"]) == pytest.approx(0.0389, abs=5e-5)
    assert float(second["p_value"]) == pytest.approx(0.007, abs=5e-4)
    assert float(second["shift_share"]) == pytest.approx(37 / 49)  # published as 76 percent


def test_ten_runs_at_800_words_give_the_published_check_by_scene(tmp_path: Path) -> None:
    run_dir = aggregates_of(
        TEN_RUNS, tmp_path, "chunking.P=800", "chunking.min_chunks=20", "run.M=10"
    )
    scenes = by(run_dir / "scenes.csv", "creation_id")
    first, second = scenes["king_henry_viii"], scenes["the_life_of_timon_of_athens"]

    assert (int(first["n_main"]), int(first["n_co_author"])) == (10, 14)
    assert float(first["mean_main"]) == pytest.approx(0.0524, abs=5e-5)
    assert float(first["mean_co_author"]) == pytest.approx(0.0456, abs=5e-5)
    assert float(first["p_value"]) == pytest.approx(0.46, abs=5e-3)
    assert (int(second["n_main"]), int(second["n_co_author"])) == (16, 7)
    assert float(second["mean_main"]) == pytest.approx(0.0264, abs=5e-5)
    assert float(second["mean_co_author"]) == pytest.approx(0.0477, abs=5e-5)
    assert float(second["p_value"]) == pytest.approx(0.022, abs=5e-4)
    assert float(second["shift_share"]) == pytest.approx(5 / 25)  # published as 20 percent
    assert int(second["runs_co_author_higher"]) == 9  # "in 9 of the 10 runs taken alone"
