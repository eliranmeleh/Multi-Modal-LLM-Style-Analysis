"""The check by scene: headings to scenes, chunks to authors, and the two authors compared (#85)."""

from __future__ import annotations

from pathlib import Path

import pytest

from mmlsa.experiments.scenes import (
    CO_AUTHOR,
    MAIN,
    NEITHER,
    PlayAttribution,
    chunk_authors,
    compare_authors,
    load_attribution,
    scene_of_words,
    shift_share,
)
from mmlsa.experiments.validation import CheckError
from tests.conftest import REPO_ROOT

TEXT = "ACT I. SCENE 1.\none two three\nSCENE II.\nfour five\nACT II. SCENE I.\nsix\n"
PLAY = PlayAttribution("p", "X", frozenset({(1, 2)}), frozenset({(2, 1)}), "c")


# -------------------------------------------------------------------------------------- scenes


def test_headings_in_both_printed_forms_carry_the_act_over() -> None:
    """A heading counts among its scene's words; ``SCENE II.`` alone keeps the act before it."""
    assert scene_of_words(TEXT) == [(1, 1)] * 7 + [(1, 2)] * 4 + [(2, 1)] * 5


def test_words_before_the_first_heading_belong_to_no_scene() -> None:
    assert scene_of_words("A preface.\n" + TEXT)[:3] == [None, None, (1, 1)]


def test_a_scene_word_inside_a_line_is_not_a_heading() -> None:
    """Only a line that begins with the heading starts a scene."""
    assert scene_of_words("ACT I. SCENE 1.\nthe last SCENE II. of it\n") == [(1, 1)] * 10


# ------------------------------------------------------------------------------ chunk authors


def test_three_quarters_of_a_chunk_decide_its_author() -> None:
    """Exactly three quarters is enough; a half is not."""
    scenes = [(1, 1)] * 4 + [(1, 2)] * 3 + [(1, 1)] + [(1, 2)] * 2 + [(1, 1)] * 2 + [(2, 1)]

    got = chunk_authors(scenes, [(0, 4), (4, 8), (8, 12)], PLAY, 0.75)

    assert got == [(MAIN, 0.0), (CO_AUTHOR, 0.75), (NEITHER, 0.5)]


def test_a_left_out_scene_counts_for_neither_author() -> None:
    scenes = [(1, 2)] * 4 + [(2, 1)] * 4

    assert chunk_authors(scenes, [(4, 8)], PLAY, 0.75) == [(NEITHER, 0.0)]


def test_words_in_no_scene_count_for_neither_author() -> None:
    scenes = [None, None, (1, 1), (1, 1), (1, 2), (2, 1)]

    assert chunk_authors(scenes, [(0, 4)], PLAY, 0.75) == [(NEITHER, 0.0)]


def test_a_scene_missing_from_the_text_is_refused() -> None:
    """A division that names a scene the text does not hold would give that author nothing."""
    with pytest.raises(CheckError, match=r"1\.2"):
        chunk_authors([(1, 1)] * 4, [(0, 4)], PLAY, 0.75)


# ------------------------------------------------------------------------------- the division


def test_load_attribution_reads_scenes_as_act_and_scene(tmp_path: Path) -> None:
    path = tmp_path / "scenes.yaml"
    path.write_text(
        "plays:\n"
        "  - id: p\n"
        '    co_author: "X"\n'
        '    co_author_scenes: ["1.2", "3.10"]\n'
        '    left_out: ["2.1"]\n'
        '    citation: "c"\n',
        encoding="utf-8",
    )

    assert load_attribution(path) == [
        PlayAttribution("p", "X", frozenset({(1, 2), (3, 10)}), frozenset({(2, 1)}), "c")
    ]


def test_load_attribution_refuses_a_scene_not_written_as_act_dot_scene(tmp_path: Path) -> None:
    path = tmp_path / "scenes.yaml"
    path.write_text(
        'plays:\n  - id: p\n    co_author: "X"\n    co_author_scenes: ["III.2"]\n',
        encoding="utf-8",
    )

    with pytest.raises(CheckError, match=r"III\.2"):
        load_attribution(path)


def test_load_attribution_refuses_a_missing_file(tmp_path: Path) -> None:
    with pytest.raises(CheckError, match="missing"):
        load_attribution(tmp_path / "none.yaml")


def test_the_shipped_division_names_scenes_the_two_plays_hold() -> None:
    """Every scene of ``data/scene_attribution.yaml`` exists in its play's committed text."""
    plays = load_attribution(REPO_ROOT / "data" / "scene_attribution.yaml")

    assert [play.id for play in plays] == ["king_henry_viii", "the_life_of_timon_of_athens"]
    for play in plays:
        text = (REPO_ROOT / "data" / "corpus" / f"{play.id}.txt").read_text(encoding="utf-8")
        assert play.co_author_scenes | play.left_out <= set(scene_of_words(text))


def test_an_act_printed_on_its_own_line_sets_the_act() -> None:
    """Some editions print the act alone; its two words stand before the scene's heading."""
    assert scene_of_words("ACT II\nSCENE I.\none\n") == [None, None, (2, 1), (2, 1), (2, 1)]


# ----------------------------------------------------------------------- the two authors compared


def test_shift_share_counts_the_observed_position() -> None:
    """One chunk differs: only the observed position of four gives the full difference."""
    assert shift_share([CO_AUTHOR, MAIN, MAIN, MAIN], [1.0, 0.0, 0.0, 0.0]) == pytest.approx(0.25)


def test_shift_share_is_one_when_every_position_gives_the_same_difference() -> None:
    assert shift_share([CO_AUTHOR, MAIN] * 2, [0.2, 0.1] * 2) == pytest.approx(1.0)


def test_labels_of_neither_move_along_with_the_rest() -> None:
    """Moved three places, ``neither`` lands on the high chunk and the difference is gone."""
    labels = [CO_AUTHOR, NEITHER, MAIN, MAIN]

    assert shift_share(labels, [1.0, 0.0, 0.0, 0.0]) == pytest.approx(0.25)


def test_compare_authors_reports_both_groups_and_the_test() -> None:
    labels = [MAIN, MAIN, MAIN, NEITHER, CO_AUTHOR, CO_AUTHOR, CO_AUTHOR]
    values = [0.01, 0.02, 0.03, 0.50, 0.04, 0.05, 0.06]

    row = compare_authors(labels, values, [values, [v + 0.1 for v in values]])

    assert (row["n_main"], row["n_co_author"], row["n_neither"]) == (3, 3, 1)
    assert row["mean_main"] == pytest.approx(0.02)
    assert row["mean_co_author"] == pytest.approx(0.05)
    assert row["p_value"] == pytest.approx(0.1)  # exact, 3 against 3 with no overlap: 2 of 20
    assert row["shift_share"] == pytest.approx(1.0)  # the 0.50 chunk enters a group at every shift
    assert row["runs_co_author_higher"] == 2


def test_a_run_where_the_co_author_is_lower_is_not_counted() -> None:
    labels = [MAIN, CO_AUTHOR]

    row = compare_authors(labels, [0.2, 0.3], [[0.1, 0.5], [0.3, 0.1]])

    assert row["runs_co_author_higher"] == 1


def test_a_chunk_without_a_value_is_left_out_of_both_groups() -> None:
    labels = [MAIN, MAIN, CO_AUTHOR, CO_AUTHOR]

    row = compare_authors(labels, [0.1, None, 0.3, 0.5], [[0.1, None, 0.3, 0.5]])

    assert (row["n_main"], row["n_co_author"]) == (1, 2)
    assert row["mean_main"] == pytest.approx(0.1)


def test_a_play_with_one_author_missing_has_no_test_and_no_share() -> None:
    row = compare_authors([MAIN, MAIN, NEITHER], [0.1, 0.2, 0.3], [[0.1, 0.2, 0.3]])

    assert (row["n_main"], row["n_co_author"], row["n_neither"]) == (2, 0, 1)
    assert row["mean_co_author"] is None
    assert row["p_value"] is None
    assert row["shift_share"] is None
    assert row["runs_co_author_higher"] is None


# ------------------------------------------------------------------ found by the review of #85


def test_a_text_with_no_heading_has_no_scene_at_all() -> None:
    """Twelve corpus texts print ``Actus Primus. Scoena Prima.``, which is no heading here."""
    assert scene_of_words("Actus Primus. Scoena Prima.\nEnter one.\n") == [None] * 6


def test_a_division_for_a_text_with_no_heading_is_refused_by_name() -> None:
    scenes = scene_of_words("Actus Primus. Scoena Prima.\nEnter one.\n")

    with pytest.raises(CheckError, match=r"1\.2"):
        chunk_authors(scenes, [(0, 6)], PLAY, 0.75)


def test_a_scene_written_without_quotes_is_refused(tmp_path: Path) -> None:
    """Unquoted, YAML reads 3.10 as the number 3.1, which would name another scene."""
    path = tmp_path / "scenes.yaml"
    path.write_text(
        'plays:\n  - id: p\n    co_author: "X"\n    co_author_scenes: [3.10]\n', encoding="utf-8"
    )

    with pytest.raises(CheckError, match="quotes"):
        load_attribution(path)
