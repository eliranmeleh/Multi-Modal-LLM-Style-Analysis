"""Stage 2 end to end on the mini corpus, with the fake provider (M11).

The fake provider gives the same answer in every run, so the numbers say nothing about stability.
What is checked: one ordinary run per ``P``, the tables and verdict written beside them, a sweep that
resumes without redoing a finished ``P``, and a finished sweep that is never overwritten (R9).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mmlsa.cli import app
from mmlsa.experiments.sensitivity import SensitivityError, member_run_id, plan_sweep, run_sweep
from mmlsa.pipeline.orchestrator import execute_run
from mmlsa.settings import build_config
from tests.conftest import CONFIGS_DIR

SWEEP = [
    "run.M=3",
    "noise.enabled=false",  # the mini noise pool holds one text, too few for three runs
    "experiment.sensitivity.P_values=[80,120]",
    "experiment.sensitivity.M_values=[2,3]",
]


def options(tmp_path: Path) -> list[str]:
    return [
        f"run.out_dir={(tmp_path / 'runs').as_posix()}",
        f"llm.cache_dir={(tmp_path / 'cache').as_posix()}",
        *SWEEP,
    ]


@pytest.fixture
def config(tmp_path: Path):
    return build_config(CONFIGS_DIR / "mini.yaml", set_options=options(tmp_path))


def code_at(monkeypatch: pytest.MonkeyPatch, commit: str) -> None:
    """Pin the code version every run records, so a resume does not depend on the working tree."""
    from mmlsa.pipeline import orchestrator

    monkeypatch.setattr(
        orchestrator, "_code_version", lambda root: {"git_commit": commit, "dirty": False}
    )
    monkeypatch.setattr(orchestrator, "_code_differs", lambda root, then, now: then != now)


@pytest.fixture(autouse=True)
def clean_code(monkeypatch: pytest.MonkeyPatch) -> None:
    code_at(monkeypatch, "a" * 40)


def test_the_sweep_runs_once_per_p_and_writes_its_tables(config, tmp_path: Path) -> None:
    result = run_sweep(config, "sweep", progress=False)

    runs = tmp_path / "runs"
    assert sorted(path.name for path in runs.iterdir()) == ["sweep", "sweep-P120", "sweep-P80"]
    for name in ("stability.csv", "m_check.csv", "p_sweep.csv", "chunk_cv.csv", "summary.md"):
        assert (result.sweep_dir / name).is_file(), name
    with (result.sweep_dir / "p_sweep.csv").open(encoding="utf-8") as handle:
        header = next(csv.reader(handle))
    assert {"label_P80", "label_P120"} <= set(header)
    saved = json.loads((result.sweep_dir / "sensitivity.json").read_text(encoding="utf-8"))
    assert saved["verdict"] == result.verdict
    assert saved["details"]["runs"] == {"80": "sweep-P80", "120": "sweep-P120"}


def test_same_answers_in_every_run_are_stable(config) -> None:
    result = run_sweep(config, "sweep", progress=False)
    assert result.stability.startswith("pass: 0 of")
    assert result.recommendation.startswith("M = 2")


def test_a_sweep_resumes_without_redoing_a_finished_p(config, tmp_path: Path) -> None:
    from mmlsa.experiments.sensitivity import member_config

    first = execute_run(
        member_config(config, 80), run_id=member_run_id("sweep", 80), progress=False
    )
    finished = (first.run_dir / "manifest.json").stat().st_mtime_ns

    run_sweep(config, "sweep", progress=False)

    assert (first.run_dir / "manifest.json").stat().st_mtime_ns == finished


def test_a_sweep_refuses_a_finished_p_run_under_another_setup(config, tmp_path: Path) -> None:
    """A change of setup between two invocations must not pass for an effect of P (#39, point 1)."""
    run_sweep_members(config, 80)
    changed = build_config(
        CONFIGS_DIR / "mini.yaml", set_options=[*options(tmp_path), "llm.temperature=0.7"]
    )

    with pytest.raises(SensitivityError, match=r"P = 80.*llm\.temperature"):
        run_sweep(changed, "sweep", progress=False)
    assert not (tmp_path / "runs" / "sweep-P120").exists()  # nothing was started


def test_a_sweep_refuses_another_number_of_runs(config, tmp_path: Path) -> None:
    """After a change of run.M the finished run cannot be read as the new M; say so, do not crash."""
    run_sweep_members(config, 80)
    changed = build_config(
        CONFIGS_DIR / "mini.yaml",
        set_options=[*options(tmp_path), "run.M=2", "experiment.sensitivity.M_values=[1,2]"],
    )

    with pytest.raises(SensitivityError, match=r"run\.M"):
        run_sweep(changed, "sweep", progress=False)


def test_the_plan_counts_the_shared_profile_calls_once(config) -> None:
    """Step 1 does not depend on P, so the second P reads the profiles the first one asked for."""
    plan = plan_sweep(config, "sweep")
    _, first = plan.members[0]

    assert plan.shared_profile_calls == first.profile_calls * (len(plan.members) - 1)
    assert plan.calls_to_issue == plan.total_calls - plan.shared_profile_calls


def test_the_second_p_asks_no_profile_call(config, tmp_path: Path) -> None:
    """What the plan assumes about Step 1 is what the sweep does."""
    from mmlsa.llm.ledger import read_ledger

    plan = plan_sweep(config, "sweep")
    run_sweep(config, "sweep", progress=False)

    second = read_ledger(tmp_path / "runs" / "sweep-P120" / "calls.jsonl")
    profile = [entry for entry in second if entry["tag"].startswith("profile")]
    assert profile and all(entry["cached"] for entry in profile)
    live = sum(
        not entry["cached"]
        for name in ("sweep-P80", "sweep-P120")
        for entry in read_ledger(tmp_path / "runs" / name / "calls.jsonl")
    )
    assert live <= plan.calls_to_issue  # a passage shorter than both P is the same chunk at both


def test_a_sweep_refuses_a_finished_p_made_under_other_code(
    config, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_sweep_members(config, 80)
    code_at(monkeypatch, "b" * 40)

    with pytest.raises(SensitivityError, match=r"P = 80.*different code"):
        run_sweep(config, "sweep", progress=False)
    result = run_sweep(config, "sweep", progress=False, allow_code_change=True)
    assert result.verdict in {"pass", "fail", "undefined"}


def run_sweep_members(config, *sizes: int) -> None:
    """Finish the sweep's runs at the given P, as an earlier invocation would have."""
    from mmlsa.experiments.sensitivity import member_config

    for size in sizes:
        execute_run(
            member_config(config, size), run_id=member_run_id("sweep", size), progress=False
        )


def test_a_finished_sweep_is_never_overwritten(config) -> None:
    run_sweep(config, "sweep", progress=False)
    with pytest.raises(SensitivityError, match="already complete"):
        run_sweep(config, "sweep", progress=False)


def test_the_plan_prices_each_p_and_sends_nothing(tmp_path: Path) -> None:
    arguments = ["experiment", "sensitivity", "--config", str(CONFIGS_DIR / "mini.yaml")]
    for option in options(tmp_path):
        arguments += ["--set", option]
    outcome = CliRunner().invoke(app, arguments)

    assert outcome.exit_code == 0, outcome.output
    assert "P = 80" in outcome.output and "P = 120" in outcome.output
    assert "Nothing was requested" in outcome.output
    assert not (tmp_path / "runs").exists()


def test_the_plan_counts_every_run(config) -> None:
    plan = plan_sweep(config, "sweep")
    assert [size for size, _ in plan.members] == [80, 120]
    assert all(member.n_runs == 3 for _, member in plan.members)
