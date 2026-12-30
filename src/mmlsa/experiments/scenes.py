"""The check by scene: which author's scenes a chunk stands in, and the two authors compared.

Inside a co-written play the author changes from scene to scene while the edition, the genre and the
period stay the same. If the method reads an author's hand, the chunks of the co-author's scenes
should score higher than the rest. Everything here is a pure function of a play's text, a division
of its scenes and its chunk deltas; the division is data and names no author in this module (R1).

See ``docs/designs/aggregates-and-scenes.md`` section 4.
"""

from __future__ import annotations

import re
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from mmlsa.chunking import split_words
from mmlsa.experiments.validation import CheckError

Scene = tuple[int, int]
"""An act and a scene in it, both counted from 1."""

MAIN = "main"
CO_AUTHOR = "co_author"
NEITHER = "neither"

_NUMBER = r"[IVXLC]+|\d+"
_HEADING = re.compile(
    rf"^(?:ACT[ \t]+(?P<act>{_NUMBER})\b\.?[ \t]*)?(?:SCENE[ \t]+(?P<scene>{_NUMBER})\b)?",
    re.MULTILINE,
)
_ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
_WRITTEN_SCENE = re.compile(r"(\d+)\.(\d+)")


@dataclass(frozen=True)
class PlayAttribution:
    """One play's division: the co-author's scenes, and the scenes left out as shared."""

    id: str
    co_author: str
    co_author_scenes: frozenset[Scene]
    left_out: frozenset[Scene]
    citation: str


def _number(written: str) -> int:
    """A heading's number, printed in Arabic or in Roman numerals."""
    if written.isdigit():
        return int(written)
    values = [_ROMAN[letter] for letter in written]
    return sum(-v if v < later else v for v, later in zip(values, [*values[1:], 0], strict=True))


def _scenes(play: str, written: Any) -> frozenset[Scene]:
    """Scenes written as ``"<act>.<scene>"``, or a refusal naming the first that is not."""
    scenes: set[Scene] = set()
    for item in written or []:
        if not isinstance(item, str):
            # Unquoted, YAML reads 3.10 as the number 3.1, which is another scene.
            raise CheckError(f"'{play}': scene {item!r} must be written in quotes, like \"3.2\"")
        match = _WRITTEN_SCENE.fullmatch(item)
        if match is None:
            raise CheckError(f"'{play}': scene '{item}' is not written as <act>.<scene>, like 3.2")
        scenes.add((int(match.group(1)), int(match.group(2))))
    return frozenset(scenes)


def load_attribution(path: Path) -> list[PlayAttribution]:
    """The plays of a scene-division file, in its order."""
    if not path.is_file():
        raise CheckError(f"{path} is missing; the check by scene reads its division from it")
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return [
        PlayAttribution(
            id=str(play["id"]),
            co_author=str(play.get("co_author", "")),
            co_author_scenes=_scenes(str(play["id"]), play.get("co_author_scenes")),
            left_out=_scenes(str(play["id"]), play.get("left_out")),
            citation=str(play.get("citation", "")),
        )
        for play in raw.get("plays") or []
    ]


def scene_of_words(text: str) -> list[Scene | None]:
    """For every word of ``text``, the scene it stands in; None before the first heading.

    A scene starts at a line that begins with ``SCENE <number>``, alone or after ``ACT <number>.``,
    and the act carries over from the last line that named one. A heading's own words belong to
    its scene. Words are counted as the chunker counts them.
    """
    starts: list[tuple[int, Scene]] = []
    act = 0
    for match in _HEADING.finditer(text):
        if match.group("act"):
            act = _number(match.group("act"))
        if match.group("scene"):
            position = len(split_words(text[: match.start()]))
            starts.append((position, (act, _number(match.group("scene")))))

    total = len(split_words(text))
    scenes: list[Scene | None] = [None] * total
    if not starts:
        return scenes
    ends = [position for position, _ in starts[1:]] + [total]
    for (start, scene), end in zip(starts, ends, strict=True):
        scenes[start:end] = [scene] * (end - start)
    return scenes


def chunk_authors(
    scenes: Sequence[Scene | None],
    ranges: Sequence[tuple[int, int]],
    play: PlayAttribution,
    min_share: float,
) -> list[tuple[str, float]]:
    """Each chunk's author, and the share of its words in the co-author's scenes.

    A chunk counts for an author when at least ``min_share`` of its words stand in his scenes.
    The scenes of the corpus's author are those that are neither the co-author's nor left out, so a
    word in a left-out scene, or before the first heading, counts for neither.
    """
    missing = sorted((play.co_author_scenes | play.left_out) - set(scenes))
    if missing:
        named = ", ".join(f"{act}.{scene}" for act, scene in missing)
        raise CheckError(f"'{play.id}': the division names scenes its text does not hold: {named}")

    authors: list[tuple[str, float]] = []
    for start, end in ranges:
        part = scenes[start:end]
        if not part:
            authors.append((NEITHER, 0.0))
            continue
        co_author = sum(scene in play.co_author_scenes for scene in part) / len(part)
        main = sum(
            scene is not None and scene not in play.co_author_scenes and scene not in play.left_out
            for scene in part
        ) / len(part)
        label = CO_AUTHOR if co_author >= min_share else MAIN if main >= min_share else NEITHER
        authors.append((label, co_author))
    return authors


# ----------------------------------------------------------------------- the two authors compared


def _difference(labels: Sequence[str], values: Sequence[float]) -> float | None:
    """The absolute difference between the two authors' mean values; None if either has none."""
    main = [value for label, value in zip(labels, values, strict=True) if label == MAIN]
    co_author = [value for label, value in zip(labels, values, strict=True) if label == CO_AUTHOR]
    if not main or not co_author:
        return None
    return abs(statistics.fmean(co_author) - statistics.fmean(main))


def shift_share(labels: Sequence[str], values: Sequence[float]) -> float | None:
    """How common a difference as large as the observed one is when the labels are moved along.

    Neighbouring chunks are not independent, so a test that treats them as independent gives a
    p-value that is too small. Here the whole sequence of labels is moved by ``k = 0 .. n-1``
    chunks, wrapping round, which keeps the pattern of the labels and breaks only its place in the
    play. The result is the share of the ``n`` positions, the observed one included, where the
    absolute difference of the two group means is at least the observed difference. None when
    either author has no chunk.
    """
    observed = _difference(labels, values)
    if observed is None:
        return None
    n = len(labels)
    as_large = 0
    for k in range(n):
        moved = [labels[(j - k) % n] for j in range(n)]
        difference = _difference(moved, values)
        as_large += difference is not None and difference >= observed
    return as_large / n


def compare_authors(
    labels: Sequence[str],
    values: Sequence[float | None],
    per_run: Sequence[Sequence[float | None]],
) -> dict[str, Any]:
    """The two authors' chunks of one play: counts, means, a rank test and the shift check.

    ``values[k]`` is chunk ``k``'s value over the runs and ``per_run[r][k]`` its delta in run
    ``r``; a chunk with no value is left out of everything. ``p_value`` is the two-sided
    Mann-Whitney test between the two groups. ``runs_co_author_higher`` counts the runs in which,
    taken alone, the co-author's mean is the higher.
    """
    from scipy.stats import mannwhitneyu

    kept = [(k, value) for k, value in enumerate(values) if value is not None]
    kept_labels = [labels[k] for k, _ in kept]
    kept_values = [value for _, value in kept]
    main = [v for label, v in zip(kept_labels, kept_values, strict=True) if label == MAIN]
    co_author = [v for label, v in zip(kept_labels, kept_values, strict=True) if label == CO_AUTHOR]
    both = bool(main) and bool(co_author)

    higher: int | None = None
    if both:
        higher = 0
        for run in per_run:
            in_run = [(labels[k], delta) for k, _ in kept if (delta := run[k]) is not None]
            run_main = [delta for label, delta in in_run if label == MAIN]
            run_co = [delta for label, delta in in_run if label == CO_AUTHOR]
            if run_main and run_co and statistics.fmean(run_co) > statistics.fmean(run_main):
                higher += 1

    return {
        "n_main": len(main),
        "mean_main": statistics.fmean(main) if main else None,
        "n_co_author": len(co_author),
        "mean_co_author": statistics.fmean(co_author) if co_author else None,
        "n_neither": sum(label == NEITHER for label in kept_labels),
        "p_value": (
            float(mannwhitneyu(main, co_author, alternative="two-sided").pvalue) if both else None
        ),
        "shift_share": shift_share(kept_labels, kept_values),
        "runs_co_author_higher": higher,
    }
