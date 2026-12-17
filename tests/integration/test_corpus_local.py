"""``corpus fetch`` and ``corpus verify`` on texts supplied locally, in the folders a config selects.

The mini corpus is entirely local (``gutenberg_id: null``), so nothing here touches the network. Its
four sets are copied to temporary folders and the configuration is pointed at them, which is also
the check that both commands follow the configuration rather than the default folders under
``data/``: before, ``fetch`` refused local texts and wrote no manifest, so a corpus of one's own
texts could not be verified at all.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mmlsa.cli import app
from tests.conftest import CONFIGS_DIR, REPO_ROOT

FIXTURES = REPO_ROOT / "tests" / "fixtures"
FOLDERS = {
    "corpus.dir": "mini_corpus",
    "noise.pool_dir": "mini_noise",
    "experiment.heldout.dir": "mini_heldout",
    "experiment.mixture.dir": "mini_mixture",
}


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    for folder in FOLDERS.values():
        shutil.copytree(FIXTURES / folder, tmp_path / folder)
    return tmp_path


def invoke(command: str, workspace: Path, *extra: str):
    arguments = ["corpus", command, "--config", str(CONFIGS_DIR / "mini.yaml"), *extra]
    options = {key: (workspace / folder).as_posix() for key, folder in FOLDERS.items()}
    options["corpus.manifest"] = (workspace / "manifest.json").as_posix()
    for key, value in options.items():
        arguments += ["--set", f"{key}={value}"]
    return CliRunner().invoke(app, arguments)


def test_fetch_records_local_texts_in_the_manifest(workspace: Path) -> None:
    outcome = invoke("fetch", workspace)

    assert outcome.exit_code == 0, outcome.output
    manifest = json.loads((workspace / "manifest.json").read_text(encoding="utf-8"))
    recorded = {
        name: [entry["id"] for entry in entries] for name, entries in manifest["sets"].items()
    }
    assert recorded == {
        "texts": ["mini_alpha", "mini_beta", "mini_gamma"],
        "noise_pool": ["mini_noise_one"],
        "heldout": ["mini_heldout_kin", "mini_heldout_stranger"],
        "mixture_sources": ["mini_mixture_source"],
    }
    assert outcome.output.count("local ") == 7


def test_fetch_leaves_a_local_text_as_it_is(workspace: Path) -> None:
    before = (workspace / "mini_corpus" / "mini_alpha.txt").read_bytes()
    invoke("fetch", workspace)
    assert (workspace / "mini_corpus" / "mini_alpha.txt").read_bytes() == before


def test_verify_passes_on_the_configured_folders(workspace: Path) -> None:
    invoke("fetch", workspace)
    outcome = invoke("verify", workspace)

    assert outcome.exit_code == 0, outcome.output
    assert "checks passed" in outcome.output


def test_verify_catches_a_changed_local_text(workspace: Path) -> None:
    invoke("fetch", workspace)
    text = workspace / "mini_corpus" / "mini_beta.txt"
    text.write_text(text.read_text(encoding="utf-8") + "\nAn added line.\n", encoding="utf-8")

    outcome = invoke("verify", workspace)

    assert outcome.exit_code == 1
    assert "mini_beta: checksum drift" in outcome.output


def test_fetch_names_a_missing_local_text(workspace: Path) -> None:
    (workspace / "mini_heldout" / "mini_heldout_kin.txt").unlink()

    outcome = invoke("fetch", workspace)

    assert outcome.exit_code == 1
    assert "mini_heldout_kin: supplied locally, but no text at" in outcome.output
    assert not (workspace / "manifest.json").exists()


def test_fetch_refuses_to_re_record_an_edited_local_text(workspace: Path) -> None:
    """Fetching again must not make an edited text pass verify again (review of #45, point 1)."""
    invoke("fetch", workspace)
    recorded = (workspace / "manifest.json").read_bytes()
    text = workspace / "mini_corpus" / "mini_beta.txt"
    text.write_text(text.read_text(encoding="utf-8") + "\nAn added line.\n", encoding="utf-8")

    outcome = invoke("fetch", workspace)

    assert outcome.exit_code == 1
    assert "mini_beta: changed since the manifest recorded it" in outcome.output
    assert (workspace / "manifest.json").read_bytes() == recorded
    assert invoke("verify", workspace).exit_code == 1


def test_force_records_an_edited_local_text(workspace: Path) -> None:
    invoke("fetch", workspace)
    text = workspace / "mini_corpus" / "mini_beta.txt"
    text.write_text(text.read_text(encoding="utf-8") + "\nAn added line.\n", encoding="utf-8")

    outcome = invoke("fetch", workspace, "--force")

    assert outcome.exit_code == 0, outcome.output
    assert invoke("verify", workspace).exit_code == 0


def test_fetch_reports_a_local_text_that_is_not_utf8(workspace: Path) -> None:
    """Reported as verify reports it, not as a traceback (review of #45, point 2)."""
    (workspace / "mini_corpus" / "mini_gamma.txt").write_bytes(b"caf\xe9 au lait\n")

    outcome = invoke("fetch", workspace)

    assert outcome.exit_code == 1, outcome.output
    assert "mini_gamma: not valid UTF-8" in outcome.output
    assert not (workspace / "manifest.json").exists()


def test_fetching_one_set_keeps_the_others_in_the_manifest(workspace: Path) -> None:
    """#70: ``--only texts`` used to write the other three sets empty, and verify then failed."""
    invoke("fetch", workspace)
    before = json.loads((workspace / "manifest.json").read_text(encoding="utf-8"))

    outcome = invoke("fetch", workspace, "--only", "texts")

    assert outcome.exit_code == 0, outcome.output
    after = json.loads((workspace / "manifest.json").read_text(encoding="utf-8"))
    assert after["sets"] == before["sets"]
    assert after["totals"] == before["totals"]
    assert invoke("verify", workspace).exit_code == 0


def test_fetching_one_set_records_only_that_set_anew(workspace: Path) -> None:
    """The set asked for is read again; an edited text in it is refused as before."""
    invoke("fetch", workspace)
    text = workspace / "mini_noise" / "mini_noise_one.txt"
    text.write_text(text.read_text(encoding="utf-8") + "\nAn added line.\n", encoding="utf-8")

    outcome = invoke("fetch", workspace, "--only", "noise_pool", "--force")

    assert outcome.exit_code == 0, outcome.output
    assert outcome.output.count("local ") == 1
    assert invoke("verify", workspace).exit_code == 0
