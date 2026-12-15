"""Texts read from supplied files: declaration, reading, the manifest record and verification.

A supplied file is committed unchanged and normalized when the corpus is built. The steps that run
before normalization (``start_at``, ``cut_from``, ``notes_heading``, licence notices, Gutenberg
markers) are each exercised on a small file laid out like the real ones: a year line over every
work, a cast list with no heading, a second work running on after the first, and an editor's notes
block after a scene.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from mmlsa.cli import app
from mmlsa.corpus.loader import CorpusError, fetch_text, load_sources, read_supplied
from mmlsa.corpus.manifest import build_manifest, verify
from tests.conftest import CONFIGS_DIR, REPO_ROOT

FUNCTION_WORDS = "data/function_words/en_core_v1.txt"

TWO_WORKS = """1601
THE FIRST WORK
    A DUKE
    A CLOWN, his servant

                    ACT I. SCENE 1

DUKE. If it be so, then let it be as it is.
CLOWN. And so it is, my lord, and so it was.

<<THIS ELECTRONIC VERSION IS PROVIDED BY PROJECT GUTENBERG ETEXT
WITH PERMISSION.>>

DUKE. Then go thy way, and come again no more.
                                                     Exeunt

  1602
THE SECOND WORK
  THE FIRST WORK, a name in this cast list
                    ACT I. SCENE 1
KING. This belongs to another work entirely.
"""

WITH_NOTES = """ACT I.

_Duke._ Proceed, and let it be as it is,
And so it was.                                                  5

    [_Exeunt._

  NOTES: I, 1.

  1: _Proceed_] F1. _Proceeds_ F2.
    See note (I).

_SCENE II. The Mart._

  _Enter Merchant._

_Mer._ Therefore give out you are of Epidamnum.
"""

WITH_MARKERS = """The Project Gutenberg eBook of Poems

*** START OF THE PROJECT GUTENBERG EBOOK POEMS ***

From the first line we desire the last.

*** END OF THE PROJECT GUTENBERG EBOOK POEMS ***

Some licence text after the end.
"""


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A repository root holding one supplied folder, with CRLF line endings as received."""
    folder = tmp_path / "supplied" / "folder"
    folder.mkdir(parents=True)
    (folder / "TWO WORKS.txt").write_bytes(TWO_WORKS.replace("\n", "\r\n").encode("utf-8"))
    (folder / "poems.txt").write_bytes(b"\xef\xbb\xbf" + WITH_MARKERS.encode("utf-8"))
    (folder / "notes.txt").write_text(WITH_NOTES, encoding="utf-8")
    (tmp_path / "data" / "function_words").mkdir(parents=True)
    (tmp_path / FUNCTION_WORDS).write_bytes((REPO_ROOT / FUNCTION_WORDS).read_bytes())
    return tmp_path


def _declare(
    root: Path,
    texts: list[dict],
    heldout: list[dict] | None = None,
    supplied_dir: str = "supplied/folder",
) -> Path:
    path = root / "sources.yaml"
    mapping = {
        "author_label": "Author",
        "supplied_dir": supplied_dir,
        "texts": texts,
        "heldout": heldout or [],
    }
    path.write_text(yaml.safe_dump(mapping, sort_keys=False), encoding="utf-8")
    return path


FIRST_WORK = {
    "id": "first",
    "title": "The First Work",
    "supplied_file": "TWO WORKS.txt",
    "start_at": "                    ACT I. SCENE 1",
    "cut_from": "THE SECOND WORK",
}


# ------------------------------------------------------------------------------- the declaration


def test_a_supplied_file_resolves_against_the_supplied_folder(root: Path) -> None:
    source = load_sources(_declare(root, [FIRST_WORK])).sets["texts"][0]

    assert source.is_supplied
    assert not source.is_local
    assert source.supplied_file == "supplied/folder/TWO WORKS.txt"
    assert source.source_urls == ()


def test_a_text_with_two_sources_is_rejected(root: Path) -> None:
    entry = {**FIRST_WORK, "gutenberg_id": 1}

    with pytest.raises(CorpusError, match="one source"):
        load_sources(_declare(root, [entry]))


@pytest.mark.parametrize("key", ["start_at", "cut_from", "notes_heading"])
def test_a_cut_without_a_supplied_file_is_rejected(root: Path, key: str) -> None:
    entry = {"id": "a", "title": "A", "gutenberg_id": 1, key: "ACT I"}

    with pytest.raises(CorpusError, match=f"sets {key}"):
        load_sources(_declare(root, [entry]))


def test_one_supplied_file_read_twice_is_rejected(root: Path) -> None:
    """In one set or across two, the same words would be counted twice."""
    again = {"id": "again", "title": "Again", "supplied_file": "TWO WORKS.txt"}

    with pytest.raises(CorpusError, match="read by both"):
        load_sources(_declare(root, [FIRST_WORK], heldout=[again]))


# ---------------------------------------------------------------------------------- the reading


def test_the_text_runs_from_its_start_line_to_the_next_work(root: Path) -> None:
    source = load_sources(_declare(root, [FIRST_WORK])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert text.startswith("ACT I. SCENE 1")
    assert "A CLOWN, his servant" not in text
    assert text.rstrip().endswith("Exeunt")
    assert "another work" not in text
    assert "1602" not in text
    assert "\r" not in text
    assert report.notes[0] == (
        "supplied file cut before 'THE SECOND WORK': 24 words of another work removed"
    )
    assert report.notes[1] == (
        "supplied file starts at 'ACT I. SCENE 1': 10 words of front matter removed"
    )


def test_licence_notices_inside_the_text_are_removed(root: Path) -> None:
    source = load_sources(_declare(root, [FIRST_WORK])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert "PROJECT GUTENBERG" not in text
    assert "Then go thy way" in text
    assert "1 licence notices removed from inside the text" in report.notes


def test_fetch_reads_a_supplied_file_without_the_network(root: Path) -> None:
    """``fetch_text`` hands a supplied text to ``read_supplied``; no download is attempted."""
    source = load_sources(_declare(root, [FIRST_WORK])).sets["texts"][0]

    assert fetch_text(source, root) == read_supplied(source, root)


def test_a_file_with_gutenberg_markers_is_stripped_to_its_text(root: Path) -> None:
    entry = {"id": "poems", "title": "Poems", "supplied_file": "poems.txt"}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert text == "From the first line we desire the last.\n"
    assert "Project Gutenberg header and footer removed" in report.notes


def test_editors_notes_blocks_are_removed_and_the_scene_after_them_kept(root: Path) -> None:
    """A block ends at the next line flush left; the indented stage direction after it stays."""
    entry = {
        "id": "notes",
        "title": "Notes",
        "supplied_file": "notes.txt",
        "notes_heading": "  NOTES:",
    }
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert "NOTES" not in text
    assert "F1." not in text
    assert "See note" not in text
    assert "_SCENE II. The Mart._" in text
    assert "_Enter Merchant._" in text
    assert "[_Exeunt._" in text
    assert "1 editor's notes blocks opening 'NOTES:' removed: 11 words" in report.notes


def test_a_notes_heading_that_opens_no_block_is_refused(root: Path) -> None:
    entry = {
        "id": "notes",
        "title": "Notes",
        "supplied_file": "notes.txt",
        "notes_heading": "NOTES:",
    }
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match="opens no block"):
        read_supplied(source, root)


def test_a_cut_line_that_matches_twice_is_refused(root: Path) -> None:
    """The act heading opens both works, so a cut there could land in two places: a guess."""
    entry = {**FIRST_WORK, "cut_from": "                    ACT I. SCENE 1", "start_at": ""}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match="matches 2 lines"):
        read_supplied(source, root)


def test_a_cut_line_that_matches_nothing_is_refused(root: Path) -> None:
    entry = {**FIRST_WORK, "cut_from": "THE THIRD WORK"}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match="matches 0 lines"):
        read_supplied(source, root)


def test_a_missing_supplied_file_is_named(root: Path) -> None:
    entry = {"id": "gone", "title": "Gone", "supplied_file": "gone.txt"}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match="gone: supplied file not found"):
        read_supplied(source, root)


# ------------------------------------------------------------------------ manifest and verification


def _manifest(root: Path) -> tuple:
    sources = load_sources(_declare(root, [FIRST_WORK]))
    source = sources.sets["texts"][0]
    text, report = read_supplied(source, root)
    target = root / "data" / "corpus" / "first.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    manifest = build_manifest(
        sources, root, {"first": text}, {"first": report}, function_words_path=FUNCTION_WORDS
    )
    return sources, manifest


def test_the_manifest_records_the_file_its_checksum_and_the_cuts(root: Path) -> None:
    _, manifest = _manifest(root)

    entry = manifest["sets"]["texts"][0]

    assert entry["supplied_file"] == "supplied/folder/TWO WORKS.txt"
    assert len(entry["supplied_sha256"]) == 64
    assert entry["start_at"] == "                    ACT I. SCENE 1"
    assert entry["cut_from"] == "THE SECOND WORK"
    assert entry["gutenberg_ids"] == []


def test_verify_catches_a_replaced_supplied_file(root: Path) -> None:
    sources, manifest = _manifest(root)
    assert verify(sources, root, manifest, expected_count=1).ok

    supplied = root / "supplied" / "folder" / "TWO WORKS.txt"
    supplied.write_bytes(supplied.read_bytes() + b"An added line.\r\n")
    result = verify(sources, root, manifest, expected_count=1)

    assert not result.ok
    assert any("has changed since the manifest" in failure for failure in result.failures)


def test_verify_catches_a_missing_supplied_file(root: Path) -> None:
    sources, manifest = _manifest(root)

    (root / "supplied" / "folder" / "TWO WORKS.txt").unlink()
    result = verify(sources, root, manifest, expected_count=1)

    missing = "the supplied file supplied/folder/TWO WORKS.txt is missing"
    assert any(missing in failure for failure in result.failures)


# ------------------------------------------------------------------------------- the command line


def test_corpus_fetch_builds_a_supplied_corpus(root: Path) -> None:
    """End to end through the CLI, with every folder pointed at the temporary root."""
    folder = (root / "supplied" / "folder").as_posix()
    sources_path = _declare(root, [FIRST_WORK], supplied_dir=folder)
    settings = {
        "corpus.sources": sources_path.as_posix(),
        "corpus.manifest": (root / "manifest.json").as_posix(),
        "corpus.dir": (root / "corpus").as_posix(),
        "corpus.expected_count": "1",
        "distance.function_words": (root / FUNCTION_WORDS).as_posix(),
    }
    arguments = ["corpus", "fetch", "--config", str(CONFIGS_DIR / "mini.yaml")]
    for key, value in settings.items():
        arguments += ["--set", f"{key}={value}"]

    outcome = CliRunner().invoke(app, arguments)

    assert outcome.exit_code == 0, outcome.output
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["sets"]["texts"][0]["supplied_file"] == f"{folder}/TWO WORKS.txt"
    assert (root / "corpus" / "first.txt").read_text(encoding="utf-8").startswith("ACT I. SCENE 1")
