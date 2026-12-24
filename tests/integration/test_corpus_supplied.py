"""Texts read from supplied files: declaration, reading, the manifest record and verification.

A supplied file is committed unchanged and normalized when the corpus is built. The steps that run
before normalization (``start_at``, ``cut_from``, ``notes_heading``, ``drop_blocks``,
``drop_lines``, ``drop_markers``, licence notices, Gutenberg markers) are each exercised on a small
file laid out like the real ones: a year line over every work, a cast list with no heading, a second
work running on after the first, an editor's notes block after a scene, a poem with its author's
by-line and signature, a second cast list in the middle of a file, and a play whose lines carry the
markers of its editor's notes.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from mmlsa.cli import app
from mmlsa.corpus import loader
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

WITH_BYLINE = """1593

A POEM

by A. Author

Fair is the morning, and the day is long,
And sung by A. Author is the song.
ACT_1|SC_1
                                  Your servant in all duty,
                                         A. AUTHOR.

CAST.

Four persons may play it.

ONE, for one.
TWO, for one.

INDUCTION.

Here the second part begins, and so it goes.

I. i. 4. _Morning_; so A, B.
I. i. 9. A note on the song.

SCENE II

The second scene, and its last line.

II. i. 3. A last note, at the end of the file.
"""

WITH_NOTE_MARKERS = """ACT I.

KING. If it be [1] so, then let it be as it is. [2]
QUEEN. And so it was, [3] my lord.

    [Exit.]

NOTES

[1] so: the quarto reads sae.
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
    (folder / "poem.txt").write_text(WITH_BYLINE, encoding="utf-8")
    (folder / "marked.txt").write_text(WITH_NOTE_MARKERS, encoding="utf-8")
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


CUTS = [
    ("start_at", "ACT I"),
    ("cut_from", "NOTES"),
    ("notes_heading", "NOTES:"),
    ("drop_lines", ["A line"]),
    ("drop_blocks", [{"from": "NOTES", "to": "ACT"}]),
    ("drop_markers", [r" \[\d+\]"]),
]


@pytest.mark.parametrize(("key", "value"), CUTS)
@pytest.mark.parametrize("origin", [[1, 2], None], ids=["composite", "local"])
def test_a_cut_on_a_text_not_read_from_one_file_is_rejected(
    root: Path, key: str, value: object, origin: list | None
) -> None:
    """A composite creation has no one file for a line to belong to; a local text is final."""
    entry = {"id": "a", "title": "A", "gutenberg_id": origin, key: value}

    with pytest.raises(CorpusError, match=f"sets {key}"):
        load_sources(_declare(root, [entry]))


@pytest.mark.parametrize(("key", "value"), CUTS)
def test_a_cut_on_a_single_download_is_accepted(root: Path, key: str, value: object) -> None:
    entry = {"id": "a", "title": "A", "gutenberg_id": 1, key: value}

    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    assert getattr(source, key)


@pytest.mark.parametrize(
    ("key", "value", "message"),
    [
        ("drop_lines", ["(unclosed"], "not a valid regex"),
        ("drop_lines", "by A. Author", "must be a list"),
        ("drop_blocks", [{"from": "[unclosed"}], "not a valid regex"),
        ("drop_blocks", [{"to": "ACT"}], "needs a 'from' pattern"),
        ("drop_blocks", [{"from": "NOTES", "until": "ACT"}], "needs a 'from' pattern"),
        ("drop_markers", ["[unclosed"], "not a valid regex"),
        ("drop_markers", r" \[\d+\]", "must be a list"),
    ],
)
def test_a_malformed_drop_is_rejected_when_declared(
    root: Path, key: str, value: object, message: str
) -> None:
    """A bad pattern is refused when the file is read, before any text is touched."""
    entry = {"id": "poem", "title": "Poem", "supplied_file": "poem.txt", key: value}

    with pytest.raises(CorpusError, match=message):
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
    assert report.notes[0] == "cut before 'THE SECOND WORK': 24 words removed"
    assert report.notes[1] == "starts at 'ACT I. SCENE 1': 10 words before it removed"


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


POEM = {
    "id": "poem",
    "title": "Poem",
    "supplied_file": "poem.txt",
    "drop_lines": ["1593", "by A. Author", r"\s*A\. AUTHOR\.", r"ACT_\d+\|SC_\d+"],
    "drop_blocks": [
        {"from": r"CAST\.\n\nFour persons may play it\.", "to": r"INDUCTION\."},
        {"from": r"[IVX]+\. [ivx]+\. \d+\.", "to": r"SCENE [IVX]+[ \t]*$"},
    ],
}


def test_declared_lines_are_dropped_and_a_line_that_only_contains_them_kept(root: Path) -> None:
    """A pattern must match the whole line: the verse line that names the author stays."""
    source = load_sources(_declare(root, [POEM])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert "1593" not in text
    assert "A. AUTHOR." not in text
    assert "ACT_1" not in text
    assert "\nby A. Author\n" not in f"\n{text}"
    assert "And sung by A. Author is the song." in text
    assert "Your servant in all duty," in text
    assert "1 lines matching 'by A. Author' removed: 3 words" in report.notes
    assert "1 lines matching 'ACT_\\d+\\|SC_\\d+' removed: 1 words" in report.notes


def test_declared_blocks_are_dropped_and_the_line_that_closes_them_kept(root: Path) -> None:
    """A block runs to its closing line, which is kept; with no closing line, to the end."""
    source = load_sources(_declare(root, [POEM])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert "Four persons" not in text
    assert "for one" not in text
    assert "INDUCTION." in text
    assert "_Morning_" not in text
    assert "A last note" not in text
    assert "SCENE II" in text
    assert text.rstrip().endswith("The second scene, and its last line.")
    assert report.notes[1] == ("2 blocks opening '[IVX]+\\. [ivx]+\\. \\d+\\.' removed: 27 words")


def test_a_block_opening_that_matches_nothing_is_refused(root: Path) -> None:
    """An opening may span lines, and every one of them must match for a block to open."""
    entry = {**POEM, "drop_blocks": [{"from": r"CAST\.\n\nThree persons", "to": "INDUCTION"}]}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match="opens no block"):
        read_supplied(source, root)


def test_a_drop_line_that_matches_nothing_is_refused(root: Path) -> None:
    entry = {**POEM, "drop_lines": ["by Another Author"]}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match="matches no line"):
        read_supplied(source, root)


MARKED = {
    "id": "marked",
    "title": "Marked",
    "supplied_file": "marked.txt",
    "cut_from": "NOTES",
    "drop_markers": [r" \[\d+\]"],
}


def test_declared_markers_are_dropped_and_the_lines_they_sat_in_kept(root: Path) -> None:
    """Only the marker goes. The notes are cut first, so the count is of the work's own markers."""
    source = load_sources(_declare(root, [MARKED])).sets["texts"][0]

    text, report = read_supplied(source, root)

    assert "KING. If it be so, then let it be as it is.\n" in text
    assert "QUEEN. And so it was, my lord.\n" in text
    assert "[Exit.]" in text
    assert report.notes[:2] == [
        "cut before 'NOTES': 7 words removed",
        "3 markers matching ' \\[\\d+\\]' removed",
    ]


@pytest.mark.parametrize(
    ("pattern", "message"),
    [
        (r"\{\d+\}", "matches nothing"),
        (r"\[\d+\]\s", "holds a line break"),
        (r"(?: \[\d+\])?", "matches empty text"),
    ],
)
def test_a_marker_pattern_that_does_not_fit_the_file_is_refused(
    root: Path, pattern: str, message: str
) -> None:
    """No match means the declaration is stale; a match across lines would join two of them."""
    entry = {**MARKED, "drop_markers": [pattern]}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    with pytest.raises(CorpusError, match=message):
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


# ----------------------------------------------------------------------- a single download


EDITION = """The Project Gutenberg eBook of A Play

*** START OF THE PROJECT GUTENBERG EBOOK A PLAY ***

INTRODUCTION

The editor writes about the play and about the other author at length.

ACT I.

KING. If it be so, then let it be as it is.
QUEEN. And so it was, my lord, and so it is.

FINIS.

NOTES

I. i. 1. _so_: the quarto reads _sae_.

*** END OF THE PROJECT GUTENBERG EBOOK A PLAY ***
"""


def test_a_download_is_cut_to_the_work_between_its_stripping_and_normalization(
    root: Path,
) -> None:
    """An edition's introduction and notes are dropped from a cached download, with no network."""
    (root / "data" / "_raw").mkdir(parents=True)
    (root / "data" / "_raw" / "7.txt").write_text(EDITION, encoding="utf-8")
    entry = {"id": "play", "title": "A Play", "gutenberg_id": 7, "start_at": "ACT I."}
    entry["cut_from"] = "NOTES"
    source = load_sources(_declare(root, [entry])).sets["texts"][0]

    text, report = fetch_text(source, root)

    assert text.startswith("ACT I.")
    assert text.rstrip().endswith("FINIS.")
    assert "editor" not in text
    assert "quarto" not in text
    assert report.notes[:2] == [
        "cut before 'NOTES': 9 words removed",
        "starts at 'ACT I.': 14 words before it removed",
    ]


def test_the_first_build_equals_every_later_one(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A download ends its lines with ``\\r\\n``; the text must not depend on who built it when.

    The kept copy is compared as bytes, because it has to be the same file on every system: the
    text is built from it.
    """
    served = EDITION.replace("\n", "\r\n")
    monkeypatch.setattr(loader, "download", lambda *_args, **_kwargs: served)
    entry = {"id": "play", "title": "A Play", "gutenberg_id": 7}
    source = load_sources(_declare(root, [entry])).sets["texts"][0]
    kept = root / "data" / "_raw" / "7.txt"

    first, _ = fetch_text(source, root, pause_seconds=0)
    assert kept.read_bytes() == served.replace("\n", "\r\n").encode("utf-8")

    monkeypatch.setattr(loader, "download", _no_download)
    second, _ = fetch_text(source, root, pause_seconds=0)

    assert first == second
    assert "KING. If it be so, then let it be as it is.\n\nQUEEN." in first


def _no_download(gutenberg_id: int, **_kwargs: object) -> str:
    raise AssertionError(f"text {gutenberg_id} was downloaded although a copy is kept")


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


def test_the_manifest_records_the_dropped_lines_and_blocks(root: Path) -> None:
    sources = load_sources(_declare(root, [POEM]))
    text, report = read_supplied(sources.sets["texts"][0], root)
    manifest = build_manifest(
        sources, root, {"poem": text}, {"poem": report}, function_words_path=FUNCTION_WORDS
    )

    entry = manifest["sets"]["texts"][0]

    assert entry["drop_lines"] == POEM["drop_lines"]
    assert entry["drop_blocks"] == POEM["drop_blocks"]
    assert any("blocks opening" in note for note in entry["normalization"]["notes"])


def test_the_manifest_records_the_dropped_markers(root: Path) -> None:
    sources = load_sources(_declare(root, [MARKED]))
    text, report = read_supplied(sources.sets["texts"][0], root)
    manifest = build_manifest(
        sources, root, {"marked": text}, {"marked": report}, function_words_path=FUNCTION_WORDS
    )

    entry = manifest["sets"]["texts"][0]

    assert entry["drop_markers"] == MARKED["drop_markers"]
    assert "3 markers matching ' \\[\\d+\\]' removed" in entry["normalization"]["notes"]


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
