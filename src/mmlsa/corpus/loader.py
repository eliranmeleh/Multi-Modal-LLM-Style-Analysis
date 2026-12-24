"""Reading ``corpus_sources.yaml``, fetching what it names, and loading the normalized result.

The four text sets are kept as one declaration in one file so that the disjointness rules in
``docs/DATA.md`` section 1.1 can be checked mechanically. A text that is used both as injected noise
and as a held-out test subject turns a validation test into a self-fulfilling result, and that is
the kind of mistake that is invisible in the output.

A text comes from one of three places: a Project Gutenberg download, a **supplied file** committed
unchanged under ``data/supplied/`` and normalized exactly as a download is, or a text authored for
the repository and stored already in its final form (the development fixtures).
"""

from __future__ import annotations

import re
import time
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from mmlsa.corpus.gutenberg import (
    START_MARKER,
    GutenbergError,
    download,
    strip_boilerplate,
    strip_licence_notices,
)
from mmlsa.corpus.normalize import NormalizationReport, count_words, normalize

DEFAULT_SUPPLIED_DIR = "data/supplied"
"""Where supplied files are read from, unless ``corpus_sources.yaml`` names another folder."""

_YEAR_LINE = re.compile(r"^[ \t]*1\d{3}[ \t]*$")
"""A line holding only a year. The older complete-works file sets one above every work's title."""

SET_NAMES = ("texts", "noise_pool", "heldout", "mixture_sources")
SET_DIRECTORIES = {
    "texts": "corpus",
    "noise_pool": "noise_pool",
    "heldout": "heldout",
    "mixture_sources": "mixture_sources",
}


class CorpusError(Exception):
    """Raised for a malformed source declaration or a text that fails its integrity checks."""


@dataclass(frozen=True)
class TextSource:
    """One declared text: what it is, where it comes from, and what set it belongs to."""

    id: str
    title: str
    gutenberg_ids: tuple[int, ...]
    set_name: str
    author: str = ""
    paper_title: str = ""
    expected_words: int | None = None
    apocryphal: bool = False
    expected_label: str = ""
    supplied_file: str = ""
    """The supplied file this text is read from, relative to the repository root."""
    start_at: str = ""
    """A line of the source file at which the work itself begins; what precedes it is dropped."""
    cut_from: str = ""
    """A line of the source file at which the work has ended; the text stops before it."""
    notes_heading: str = ""
    """How an editor's notes block opens in the source file; every such block is dropped."""
    drop_lines: tuple[str, ...] = ()
    """Patterns for whole lines that are not the work's text, such as a by-line; each is dropped."""
    drop_blocks: tuple[tuple[str, str], ...] = ()
    """``(from, to)`` patterns for passages that are not the work's text; each block is dropped."""
    drop_markers: tuple[str, ...] = ()
    """Patterns for an editor's note markers inside a line, such as ``[12]``; the line stays."""
    added_later: bool = False
    """A noise text that joined the pool after runs were recorded; it is injected after the rest."""

    @property
    def is_supplied(self) -> bool:
        """Whether this text is read from a supplied file rather than downloaded."""
        return bool(self.supplied_file)

    @property
    def is_local(self) -> bool:
        """Whether this text was authored for the repository rather than fetched."""
        return not self.gutenberg_ids and not self.supplied_file

    @property
    def is_composite(self) -> bool:
        """Whether this creation is assembled from more than one Gutenberg file."""
        return len(self.gutenberg_ids) > 1

    @property
    def source_urls(self) -> tuple[str, ...]:
        """The canonical landing pages, recorded as provenance in the manifest."""
        return tuple(f"https://www.gutenberg.org/ebooks/{gid}" for gid in self.gutenberg_ids)


@dataclass
class CorpusSources:
    """Every declared text, grouped by set."""

    author_label: str
    sets: dict[str, list[TextSource]] = field(default_factory=dict)

    def all_texts(self) -> Iterator[TextSource]:
        """Every text in every set, in declaration order."""
        for name in SET_NAMES:
            yield from self.sets.get(name, [])

    def by_id(self, text_id: str) -> TextSource:
        """Look up one text by its identifier."""
        for source in self.all_texts():
            if source.id == text_id:
                return source
        raise CorpusError(f"no text declared with id '{text_id}'")


def _parse_entry(
    raw: dict[str, Any], set_name: str, supplied_dir: str = DEFAULT_SUPPLIED_DIR
) -> TextSource:
    """Build a ``TextSource`` from one YAML entry, failing loudly on a missing required field.

    ``gutenberg_id: null`` marks a **locally authored** text. The development fixtures under
    ``tests/fixtures/`` have no Gutenberg origin, and giving them invented identifiers would put
    numbers that look like provenance into the manifest. They are declared as having none, and the
    fetcher refuses them rather than trying to download something that does not exist.

    ``supplied_file`` names a file in ``supplied_dir`` instead. An entry may have a Gutenberg origin
    or a supplied file, never both, because the manifest must name exactly one source per text.

    The steps before normalization (``start_at``, ``cut_from``, ``notes_heading``, ``drop_blocks``,
    ``drop_lines``, ``drop_markers``) apply to a text read from exactly one file: a supplied file or
    a single Gutenberg download. A composite creation would leave unclear which of its parts a line
    belongs to, and a locally authored text is stored already in its final form.
    """
    for required in ("id", "title"):
        if required not in raw:
            raise CorpusError(f"{set_name} entry is missing '{required}': {raw}")

    identifiers = raw.get("gutenberg_id")
    if identifiers is None:
        identifiers = []
    elif not isinstance(identifiers, list):
        identifiers = [identifiers]

    supplied = str(raw.get("supplied_file") or "")
    start_at = str(raw.get("start_at") or "")
    cut_from = str(raw.get("cut_from") or "")
    notes_heading = str(raw.get("notes_heading") or "")
    label = f"{set_name} entry '{raw['id']}'"
    drop_lines = _parse_patterns(raw.get("drop_lines"), label, "drop_lines")
    drop_blocks = _parse_drop_blocks(raw.get("drop_blocks"), label)
    drop_markers = _parse_patterns(raw.get("drop_markers"), label, "drop_markers")
    added_later = raw.get("added_later", False)
    if not isinstance(added_later, bool):
        raise CorpusError(f"{label}: added_later must be true or false, got {added_later!r}")
    if added_later and set_name != "noise_pool":
        raise CorpusError(f"{label}: added_later orders the noise texts and applies only to them")
    if supplied and identifiers:
        raise CorpusError(
            f"{set_name} entry '{raw['id']}' names both a Gutenberg text and a supplied file; "
            "a text has one source"
        )
    for key, value in (
        ("start_at", start_at),
        ("cut_from", cut_from),
        ("notes_heading", notes_heading),
        ("drop_lines", drop_lines),
        ("drop_blocks", drop_blocks),
        ("drop_markers", drop_markers),
    ):
        if value and not (supplied or len(identifiers) == 1):
            raise CorpusError(
                f"{set_name} entry '{raw['id']}' sets {key}, which applies only to a text read "
                "from one file: a supplied file or a single Gutenberg text"
            )

    return TextSource(
        id=str(raw["id"]),
        title=str(raw["title"]),
        gutenberg_ids=tuple(int(g) for g in identifiers),
        set_name=set_name,
        author=str(raw.get("author", "")),
        paper_title=str(raw.get("paper_title", "")),
        expected_words=raw.get("expected_words"),
        apocryphal=bool(raw.get("apocryphal", False)),
        expected_label=str(raw.get("expected_label", "")),
        supplied_file=f"{supplied_dir.rstrip('/')}/{supplied}" if supplied else "",
        start_at=start_at,
        cut_from=cut_from,
        notes_heading=notes_heading,
        drop_lines=drop_lines,
        drop_blocks=drop_blocks,
        drop_markers=drop_markers,
        added_later=added_later,
    )


def _compile(pattern: str, label: str, key: str) -> re.Pattern[str]:
    """Compile one declared pattern, naming the entry and the key if it is not a valid regex.

    Patterns are compiled in multiline mode, so that ``^`` and ``$`` mark the start and end of a
    line, which is how a block's opening and closing are written.
    """
    try:
        return re.compile(pattern, re.MULTILINE)
    except re.error as exc:
        raise CorpusError(
            f"{label}: {key} pattern '{pattern}' is not a valid regex ({exc})"
        ) from exc


def _parse_patterns(value: Any, label: str, key: str) -> tuple[str, ...]:
    """Read ``drop_lines`` or ``drop_markers``: a list of regular expressions."""
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise CorpusError(f"{label}: {key} must be a list of non-empty patterns")
    for pattern in value:
        _compile(pattern, label, key)
    return tuple(value)


def _parse_drop_blocks(value: Any, label: str) -> tuple[tuple[str, str], ...]:
    """Read ``drop_blocks``: a list of ``{from, to}`` mappings of regular expressions.

    ``to`` may be left out, and the block then runs to the end of the text.
    """
    if value is None:
        return ()
    if not isinstance(value, list):
        raise CorpusError(f"{label}: drop_blocks must be a list of {{from, to}} mappings")
    blocks: list[tuple[str, str]] = []
    for item in value:
        if not isinstance(item, dict) or not item.get("from") or set(item) - {"from", "to"}:
            raise CorpusError(
                f"{label}: each drop_blocks entry needs a 'from' pattern and at most a 'to' "
                f"pattern, not {item}"
            )
        start, end = str(item["from"]), str(item.get("to") or "")
        _compile(start, label, "drop_blocks")
        if end:
            _compile(end, label, "drop_blocks")
        blocks.append((start, end))
    return tuple(blocks)


def load_sources(path: Path) -> CorpusSources:
    """Read and validate ``corpus_sources.yaml``.

    Validation here is structural: required fields, unique identifiers, and the hard disjointness
    rule that no text appears in two sets. Word counts are checked later, against the fetched text.
    """
    if not path.is_file():
        raise CorpusError(f"corpus sources file not found: {path}")

    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise CorpusError(f"{path} must contain a mapping at the top level")

    sources = CorpusSources(author_label=str(raw.get("author_label", "")))
    supplied_dir = str(raw.get("supplied_dir") or DEFAULT_SUPPLIED_DIR)
    for name in SET_NAMES:
        entries = raw.get(name) or []
        if not isinstance(entries, list):
            raise CorpusError(f"{path}: '{name}' must be a list")
        sources.sets[name] = [_parse_entry(entry, name, supplied_dir) for entry in entries]

    _check_disjointness(sources, path)
    return sources


def _check_disjointness(sources: CorpusSources, path: Path) -> None:
    """Enforce ``docs/DATA.md`` section 1.1: no identifier and no source text in two sets.

    A supplied file is held to the same rule as a Gutenberg text, and more strictly: no two entries
    may read the same file, in one set or in two, since the same words would then be counted twice.
    """
    seen_ids: dict[str, str] = {}
    seen_gutenberg: dict[int, str] = {}
    seen_files: dict[str, str] = {}

    for source in sources.all_texts():
        if source.id in seen_ids:
            raise CorpusError(
                f"{path}: id '{source.id}' is declared twice "
                f"(in '{seen_ids[source.id]}' and '{source.set_name}')"
            )
        seen_ids[source.id] = source.set_name

        if source.is_supplied:
            if source.supplied_file in seen_files:
                raise CorpusError(
                    f"{path}: the supplied file '{source.supplied_file}' is read by both "
                    f"'{seen_files[source.supplied_file]}' and '{source.id}'"
                )
            seen_files[source.supplied_file] = source.id

        for gutenberg_id in source.gutenberg_ids:
            if gutenberg_id in seen_gutenberg:
                raise CorpusError(
                    f"{path}: Gutenberg text {gutenberg_id} appears in both "
                    f"'{seen_gutenberg[gutenberg_id]}' and '{source.set_name}'. A text used as "
                    "noise must never also be a held-out subject or a mixture source."
                )
            seen_gutenberg[gutenberg_id] = source.set_name


def text_path(
    root: Path,
    source: TextSource,
    directories: Mapping[str, str] | None = None,
) -> Path:
    """Where the normalized text for one source is stored.

    ``directories`` overrides the default location per set, which is how ``configs/mini.yaml`` points
    the target corpus at ``tests/fixtures/mini_corpus`` and the noise pool at the matching fixture.
    Without it a development config would silently read the real 49 creations.
    """
    if directories and source.set_name in directories:
        return root / directories[source.set_name] / f"{source.id}.txt"
    return root / "data" / SET_DIRECTORIES[source.set_name] / f"{source.id}.txt"


def directories_from_config(config: Any) -> dict[str, str]:
    """The per-set directories a resolved configuration selects."""
    return {
        "texts": config.corpus.dir,
        "noise_pool": config.noise.pool_dir,
        "heldout": config.experiment.heldout.dir,
        "mixture_sources": config.experiment.mixture.dir,
    }


def raw_path(root: Path, gutenberg_id: int) -> Path:
    """Where the download is kept, before stripping and normalization. Committed."""
    return root / "data" / "_raw" / f"{gutenberg_id}.txt"


def fetch_text(
    source: TextSource,
    root: Path,
    *,
    force: bool = False,
    pause_seconds: float = 1.0,
) -> tuple[str, NormalizationReport]:
    """Download, strip boilerplate and normalize one declared text.

    The download is kept under ``data/_raw/`` and committed, so that a text can be rebuilt without
    the network, also after Project Gutenberg changes its file.

    The text is always built from the kept copy, never from the download in memory, and the copy is
    written with the same line ends on every system. A Gutenberg download ends its lines with
    ``\\r\\n``, which the copy stores as ``\\r\\r\\n`` and which reads back as a line end and a blank
    line. The committed texts were built that way, and the front-matter rules read blank lines, so
    a text built from the download itself would be a different text.

    A composite creation is assembled by concatenating its parts in declared order, each stripped
    and normalized independently, separated by a blank line.

    The steps declared for a single download (``start_at``, ``cut_from``, ``drop_blocks``,
    ``drop_lines``, ``drop_markers``) are applied between stripping and normalization, as for a
    supplied file: an edition's introduction, notes and glossary are the editor's words, not the
    author's.

    A supplied file is read from the repository instead, with no network access; see
    ``read_supplied``.
    """
    if source.is_local:
        raise CorpusError(
            f"'{source.id}' is a locally authored text with no Gutenberg origin; it is committed "
            "to the repository and must not be fetched."
        )
    if source.is_supplied:
        return read_supplied(source, root)

    parts: list[str] = []
    report = NormalizationReport()

    for gutenberg_id in source.gutenberg_ids:
        cached = raw_path(root, gutenberg_id)
        if force or not cached.is_file():
            downloaded = download(gutenberg_id, pause_seconds=pause_seconds)
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_text(downloaded, encoding="utf-8", newline="\r\n")
            time.sleep(pause_seconds)
        raw = cached.read_text(encoding="utf-8")

        try:
            body = strip_boilerplate(raw, source=f"{source.id} (Gutenberg {gutenberg_id})")
        except GutenbergError as exc:
            raise CorpusError(str(exc)) from exc

        body, declared = _apply_declared_cuts(body, source)
        normalized, part_report = normalize(body)
        part_report.notes = declared + part_report.notes
        parts.append(normalized)

        report.removed_transcriber_notes += part_report.removed_transcriber_notes
        report.removed_contents = report.removed_contents or part_report.removed_contents
        report.removed_persons = report.removed_persons or part_report.removed_persons
        report.removed_front_matter_words += part_report.removed_front_matter_words
        if part_report.front_matter_rule != "none":
            report.front_matter_rule = (
                part_report.front_matter_rule
                if report.front_matter_rule in ("none", part_report.front_matter_rule)
                else "mixed"
            )
        report.notes.extend(part_report.notes)

    return "\n\n".join(parts).strip() + "\n", report


def _find_line(lines: list[str], marker: str, label: str, key: str) -> int:
    """The index of the one line that reads ``marker``, for ``start_at`` and ``cut_from``.

    The marker must match exactly one whole line as written, apart from trailing spaces. Leading
    spaces count, because they are what tell a work's title from the same name in a cast list. Zero
    matches means the declaration no longer fits the file, and two would leave the cut point a
    guess; both are refused.
    """
    hits = [index for index, line in enumerate(lines) if line.rstrip() == marker]
    if len(hits) != 1:
        raise CorpusError(
            f"{label}: {key} '{marker.strip()}' matches {len(hits)} lines of the source file, "
            "expected exactly one"
        )
    return hits[0]


def _start_at(text: str, marker: str, label: str) -> tuple[str, int]:
    """Drop what precedes the line ``marker``, and say how many words that was."""
    lines = text.split("\n")
    start = _find_line(lines, marker, label, "start_at")
    return "\n".join(lines[start:]), len("\n".join(lines[:start]).split())


def _cut_before(text: str, marker: str, label: str) -> tuple[str, int]:
    """Drop everything from the line ``marker`` on, and the year line set above it, if any.

    In a supplied file the line is where another work begins; in a download, where an edition's
    notes or glossary begin after the work has ended.
    """
    lines = text.split("\n")
    cut = _find_line(lines, marker, label, "cut_from")
    above = cut - 1
    while above >= 0 and not lines[above].strip():
        above -= 1
    if above >= 0 and _YEAR_LINE.match(lines[above]):
        cut = above
    kept = "\n".join(lines[:cut])
    return kept, len("\n".join(lines[cut:]).split())


def _drop_notes(text: str, heading: str, label: str) -> tuple[str, int, int]:
    """Remove every editor's notes block, and say how many blocks and words that was.

    A block opens with a line that begins with ``heading``, written as the file writes it, and runs
    to the next line that starts in the first column, where the text of the work resumes. Its
    entries are all indented, and so are the work's stage directions, which is why a block ends
    only at a line flush left. A declaration that matches no block no longer fits the file and is
    refused.
    """
    lines = text.split("\n")
    kept: list[str] = []
    blocks = 0
    dropped: list[str] = []
    inside = False
    for line in lines:
        if line.startswith(heading):
            inside = True
            blocks += 1
        elif inside and line[:1].strip():
            inside = False
        if inside:
            dropped.append(line)
        else:
            kept.append(line)
    if blocks == 0:
        raise CorpusError(
            f"{label}: notes_heading '{heading.strip()}' opens no block in the source file"
        )
    return "\n".join(kept), blocks, len("\n".join(dropped).split())


def _drop_lines(text: str, pattern: str, label: str) -> tuple[str, int, int]:
    """Remove every line that ``pattern`` matches in full, and say how many lines and words.

    The pattern is matched against the whole line, apart from trailing spaces, so that it cannot
    take a line of the work that merely contains the same words. A pattern that matches no line no
    longer fits the file and is refused.
    """
    compiled = _compile(pattern, label, "drop_lines")
    kept: list[str] = []
    dropped: list[str] = []
    for line in text.split("\n"):
        (dropped if compiled.fullmatch(line.rstrip()) else kept).append(line)
    if not dropped:
        raise CorpusError(f"{label}: drop_lines '{pattern}' matches no line of the source file")
    return "\n".join(kept), len(dropped), len("\n".join(dropped).split())


def _drop_blocks(text: str, start: str, end: str, label: str) -> tuple[str, int, int]:
    """Remove every block from a ``start`` match to the next ``end`` match, and say how much.

    Both patterns are matched from the start of a line and may span several lines (``\\n``). A
    block runs up to the line where ``end`` matches, which is kept, since it is where the work
    resumes; with no ``end`` pattern, or none after the block opens, it runs to the end of the
    text. A ``start`` pattern that opens no block no longer fits the file and is refused.
    """
    opens = _compile(rf"^(?:{start})", label, "drop_blocks")
    closes = _compile(rf"^(?:{end})", label, "drop_blocks") if end else None
    kept: list[str] = []
    dropped: list[str] = []
    position = 0
    while (opening := opens.search(text, position)) is not None:
        if opening.end() == opening.start():
            raise CorpusError(f"{label}: drop_blocks 'from' pattern '{start}' matches empty text")
        closing = closes.search(text, opening.end()) if closes else None
        stop = closing.start() if closing else len(text)
        kept.append(text[position : opening.start()])
        dropped.append(text[opening.start() : stop])
        position = stop
    if not dropped:
        raise CorpusError(f"{label}: drop_blocks '{start}' opens no block in the source file")
    kept.append(text[position:])
    return "".join(kept), len(dropped), len("\n".join(dropped).split())


def _drop_markers(text: str, pattern: str, label: str) -> tuple[str, int]:
    """Remove every match of ``pattern`` and keep the line it sat in, and say how many matches.

    A marker of an editor's note, such as ``[12]``, sits inside a line of the work, so neither the
    line nor a block can be dropped for it. A pattern that matches nothing no longer fits the file,
    an empty match would count a marker that is not there, and a match that holds a line break
    would join two lines of the work; all three are refused.
    """
    compiled = _compile(pattern, label, "drop_markers")
    matches = [match.group() for match in compiled.finditer(text)]
    if not matches:
        raise CorpusError(f"{label}: drop_markers '{pattern}' matches nothing in the source file")
    if not all(matches):
        raise CorpusError(f"{label}: drop_markers '{pattern}' matches empty text")
    if any("\n" in match for match in matches):
        raise CorpusError(f"{label}: drop_markers '{pattern}' has a match that holds a line break")
    return compiled.sub("", text), len(matches)


def _apply_declared_cuts(text: str, source: TextSource) -> tuple[str, list[str]]:
    """Apply the steps declared for a text before normalization, and describe each one.

    In order: ``cut_from``, ``start_at``, ``notes_heading``, ``drop_blocks``, ``drop_lines``,
    ``drop_markers``. Each is applied only where declared, and each refuses a declaration that no
    longer fits the file. The markers go last, so that their count is of the work's own lines and
    not of the notes that were cut before them.
    """
    notes: list[str] = []

    if source.cut_from:
        text, removed_words = _cut_before(text, source.cut_from, source.id)
        notes.append(f"cut before '{source.cut_from.strip()}': {removed_words} words removed")

    if source.start_at:
        text, dropped_words = _start_at(text, source.start_at, source.id)
        notes.append(
            f"starts at '{source.start_at.strip()}': {dropped_words} words before it removed"
        )

    if source.notes_heading:
        text, blocks, note_words = _drop_notes(text, source.notes_heading, source.id)
        notes.append(
            f"{blocks} editor's notes blocks opening '{source.notes_heading.strip()}' removed: "
            f"{note_words} words"
        )

    for start, end in source.drop_blocks:
        text, blocks, block_words = _drop_blocks(text, start, end, source.id)
        notes.append(f"{blocks} blocks opening '{start}' removed: {block_words} words")

    for pattern in source.drop_lines:
        text, lines, line_words = _drop_lines(text, pattern, source.id)
        notes.append(f"{lines} lines matching '{pattern}' removed: {line_words} words")

    for pattern in source.drop_markers:
        text, markers = _drop_markers(text, pattern, source.id)
        notes.append(f"{markers} markers matching '{pattern}' removed")

    return text, notes


def read_supplied(source: TextSource, root: Path) -> tuple[str, NormalizationReport]:
    """Read one supplied file and normalize it as a downloaded text would be.

    The file itself is never modified: it is the record of what the project was given. Eight steps
    come before normalization, each only where the file needs it, and each is written into the
    report and so into the manifest:

    * ``cut_from``: the file runs on into another work, which the corpus already holds in a file of
      its own; the text stops before that work's title line (and its year line, if one is set above).
    * ``start_at``: the opening apparatus is laid out in a way the front-matter rules of
      ``normalize`` do not recognise, such as a cast list with no heading or a Latin act heading,
      so the line where the work begins is declared instead of guessed.
    * ``notes_heading``: an edition sets its editor's textual notes inside the text, after each
      scene; those blocks are the editor's words, not the author's, and are dropped.
    * ``drop_blocks``: other passages that are not the work's text, such as an editor's notes laid
      out differently or a second cast list in the middle of the file, from a declared opening to
      a declared closing line.
    * ``drop_lines``: single lines that are not the work's text, such as the author's by-line, a
      signature or a year line under the title, or a scene marker of the transcription.
    * ``drop_markers``: the markers of an editor's notes inside a line of the work, such as
      ``[12]``; the marker is dropped and the line stays.
    * licence notices set inside the text by an older Gutenberg edition are removed.
    * a file that still carries Gutenberg's start and end markers is stripped to the text between
      them, exactly as a download is.
    """
    path = root / source.supplied_file
    if not path.is_file():
        raise CorpusError(f"{source.id}: supplied file not found at {path}")
    try:
        raw = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CorpusError(f"{source.id}: supplied file is not valid UTF-8 ({exc})") from exc

    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text, notes = _apply_declared_cuts(text, source)

    text, notices = strip_licence_notices(text)
    if notices:
        notes.append(f"{notices} licence notices removed from inside the text")

    if START_MARKER.search(text):
        try:
            text = strip_boilerplate(text, source=f"{source.id} ({source.supplied_file})")
        except GutenbergError as exc:
            raise CorpusError(str(exc)) from exc
        notes.append("Project Gutenberg header and footer removed")

    normalized, report = normalize(text)
    report.notes = notes + report.notes
    return normalized.strip() + "\n", report


def write_text(
    source: TextSource,
    root: Path,
    text: str,
    directories: Mapping[str, str] | None = None,
) -> Path:
    """Store a normalized text and return where it was written."""
    destination = text_path(root, source, directories)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8", newline="\n")
    return destination


def load_text(
    source: TextSource,
    root: Path,
    directories: Mapping[str, str] | None = None,
) -> str:
    """Read one normalized text from disk."""
    path = text_path(root, source, directories)
    if not path.is_file():
        raise CorpusError(f"text '{source.id}' has not been fetched yet (expected at {path})")
    return path.read_text(encoding="utf-8")


def load_corpus(
    sources: CorpusSources,
    root: Path,
    *,
    include_ids: list[str] | None = None,
    exclude_ids: list[str] | None = None,
    directories: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Load the target corpus as ``{creation_id: normalized text}``, honouring the config subset.

    Returned in declaration order, which is stable across machines and filesystems. An
    ``include_ids`` entry that matches nothing is an error rather than a silently smaller run.
    """
    excluded = set(exclude_ids or [])
    selected = sources.sets["texts"]

    if include_ids is not None:
        declared = {source.id for source in selected}
        unknown = [text_id for text_id in include_ids if text_id not in declared]
        if unknown:
            raise CorpusError(
                f"corpus.include_ids names texts that are not in the corpus: {', '.join(unknown)}"
            )
        wanted = set(include_ids)
        selected = [source for source in selected if source.id in wanted]

    return {
        source.id: load_text(source, root, directories)
        for source in selected
        if source.id not in excluded
    }


def word_count_within_band(actual: int, expected: int | None, tolerance: float) -> bool:
    """Whether a measured word count sits inside its declared sanity band."""
    if expected is None:
        return True
    return abs(actual - expected) <= tolerance * expected


__all__ = [
    "CorpusError",
    "CorpusSources",
    "TextSource",
    "count_words",
    "directories_from_config",
    "fetch_text",
    "load_corpus",
    "load_sources",
    "load_text",
    "raw_path",
    "read_supplied",
    "text_path",
    "word_count_within_band",
    "write_text",
]
