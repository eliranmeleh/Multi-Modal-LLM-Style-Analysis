"""Step 4 alternatives: the frequency and signal distances compared with FWED (M16).

The exact values below are worked by hand in ``docs/designs/M16-distance-and-classifier-comparison.md``
section 3. ``a``, ``and`` and ``the`` are on the shipped list; ``cat``, ``dog`` and ``sea`` are not.
"""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from mmlsa.distance.base import StyleDistance
from mmlsa.distance.frequency import FunctionWordFrequencyCosine, FunctionWordFrequencyManhattan
from mmlsa.distance.registry import build_distance
from mmlsa.distance.signal import FunctionWordDensitySignal
from mmlsa.distance.tokenize import load_function_words
from mmlsa.experiments import metrics
from mmlsa.settings import build_config
from tests.conftest import CONFIGS_DIR, REPO_ROOT

LIST_PATH = str(REPO_ROOT / "data" / "function_words" / "en_core_v1.txt")

CHUNK = "the cat and the dog"
REWRITE = "a cat and a dog"

# An edition prints a line number in the margin, and a rewrite leaves it out (#84).
PRINTED = "the cat 5 and the dog 10 sat by the sea"
UNNUMBERED = "the cat and the dog sat by the sea"

VOCABULARY = [*load_function_words(LIST_PATH), "cat", "dog", "sea"]
TEXTS = st.lists(st.sampled_from(VOCABULARY), max_size=40).map(" ".join)

NEW_DISTANCES = ["fw_freq_cosine", "fw_freq_manhattan", "signal"]


def _build(name: str) -> StyleDistance:
    """Each new distance, with a window short enough that ``signal`` sees several windows."""
    options = {"window": 3} if name == "signal" else {}
    return build_distance(name, LIST_PATH, **options)


# ---------------------------------------------------------------------------------- exact values


def test_cosine_exact_value() -> None:
    """Counts (the 2, and 1) against (a 2, and 1): cosine 1/5, distance 0.8."""
    result = FunctionWordFrequencyCosine(LIST_PATH)(CHUNK, REWRITE)

    assert result.value == pytest.approx(0.8)
    assert (result.n_units_original, result.n_units_rewrite) == (3, 3)


def test_manhattan_exact_value() -> None:
    """Shares (the 2/3, and 1/3) against (a 2/3, and 1/3): half of 4/3."""
    result = FunctionWordFrequencyManhattan(LIST_PATH)(CHUNK, REWRITE)

    assert result.value == pytest.approx(2 / 3)
    assert (result.n_units_original, result.n_units_rewrite) == (3, 3)


def test_signal_with_one_window_compares_the_overall_shares() -> None:
    """Five tokens fit one window of 20; both sides have a share of 3/5."""
    result = FunctionWordDensitySignal(LIST_PATH)(CHUNK, REWRITE)

    assert result.value == 0.0
    assert (result.n_units_original, result.n_units_rewrite) == (1, 1)


def test_signal_exact_value_over_several_windows() -> None:
    """s(c) = [0.5, 1.0, 0.0] and s(r) = [0.0, 1.0, 1.0]: DTW cost 1.5 over 3 windows."""
    distance = FunctionWordDensitySignal(LIST_PATH, window=2, with_detail=True)
    result = distance(CHUNK, "cat dog the and the")

    assert result.detail == {"original": [0.5, 1.0, 0.0], "rewrite": [0.0, 1.0, 1.0]}
    assert result.value == pytest.approx(0.5)
    assert (result.n_units_original, result.n_units_rewrite) == (3, 3)


def test_signal_does_not_count_a_printed_number() -> None:
    """A token that is only digits is no word of the passage: dropping it is no change of rhythm."""
    distance = FunctionWordDensitySignal(LIST_PATH, window=2, with_detail=True)

    result = distance(PRINTED, UNNUMBERED)

    assert result.detail is not None
    assert result.detail["original"] == result.detail["rewrite"] == [0.5, 1.0, 0.0, 1.0, 0.0]
    assert result.value == 0.0


def test_signal_counts_numbers_when_told_to() -> None:
    """The comparison of F-25 counted every token, and that reading stays reachable."""
    distance = FunctionWordDensitySignal(LIST_PATH, window=2, skip_numbers=False, with_detail=True)

    result = distance(PRINTED, UNNUMBERED)

    assert result.detail is not None
    assert result.detail["original"] == [0.5, 0.5, 0.5, 0.0, 1.0, 0.0]
    assert result.value > 0.0


# ------------------------------------------------------------------------------------ edge cases


@pytest.mark.parametrize("name", NEW_DISTANCES)
def test_both_empty_is_zero_and_degenerate(name: str) -> None:
    """Nothing to measure on either side: 0, flagged so that it is counted, as for FWED."""
    for original, rewrite in [("", ""), ("cats sleep", "dogs bark")]:
        result = _build(name)(original, rewrite)

        assert result.value == 0.0
        assert result.degenerate is True


@pytest.mark.parametrize("name", ["fw_freq_cosine", "fw_freq_manhattan"])
def test_one_side_without_function_words_is_one(name: str) -> None:
    """Every function word had to be introduced or removed."""
    distance = _build(name)

    assert distance("cat dog sea", CHUNK).value == 1.0
    assert distance(CHUNK, "cat dog sea").value == 1.0
    assert distance(CHUNK, "cat dog sea").degenerate is False


# ------------------------------------------------------------------------------------ properties


@pytest.mark.parametrize("name", NEW_DISTANCES)
@given(text=TEXTS)
@settings(max_examples=100, deadline=None)
def test_identity(name: str, text: str) -> None:
    """A text compared with itself needed no rewrite."""
    assert _build(name)(text, text).value == 0.0


@pytest.mark.parametrize("name", NEW_DISTANCES)
@given(left=TEXTS, right=TEXTS)
@settings(max_examples=100, deadline=None)
def test_symmetry(name: str, left: str, right: str) -> None:
    """Which side is the original does not change the distance."""
    distance = _build(name)

    assert distance(left, right).value == pytest.approx(distance(right, left).value)


@pytest.mark.parametrize("name", NEW_DISTANCES)
@given(left=TEXTS, right=TEXTS)
@settings(max_examples=100, deadline=None)
def test_value_lies_in_the_unit_interval(name: str, left: str, right: str) -> None:
    """Every distance is read as a share."""
    assert 0.0 <= _build(name)(left, right).value <= 1.0


# -------------------------------------------------------------------------------------- registry


def test_registry_builds_every_new_distance_by_name() -> None:
    """Each is selectable by the same config key as FWED."""
    for name in NEW_DISTANCES:
        assert build_distance(name, LIST_PATH).name == name


def test_registry_forwards_options_to_the_distance() -> None:
    """The window is a parameter of the experiment, so it has to reach the distance."""
    distance = build_distance("signal", LIST_PATH, window=2)

    assert isinstance(distance, FunctionWordDensitySignal)
    assert distance.window == 2


def test_the_comparison_tells_signal_whether_to_skip_numbers() -> None:
    """It skips them unless the configuration says otherwise (#84)."""
    default = CONFIGS_DIR / "default.yaml"
    counting = build_config(default, set_options=["experiment.metrics.signal_skip_numbers=false"])

    skipping = metrics._build("signal", LIST_PATH, build_config(default))
    told_to_count = metrics._build("signal", LIST_PATH, counting)

    assert isinstance(skipping, FunctionWordDensitySignal)
    assert isinstance(told_to_count, FunctionWordDensitySignal)
    assert skipping.skip_numbers is True
    assert told_to_count.skip_numbers is False


def test_registry_still_rejects_an_unknown_name() -> None:
    """A misspelled metric fails at construction, naming what is available."""
    with pytest.raises(ValueError, match="Available"):
        build_distance("not_a_metric", LIST_PATH)
