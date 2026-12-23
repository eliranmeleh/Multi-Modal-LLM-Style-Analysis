"""Two order-free style distances over function-word counts, compared with FWED in M16.

For an original chunk ``c`` and its rewrite ``r``, with ``n_x(w)`` the count of function word ``w``
in ``FW(x)``::

    fw_freq_cosine     = 1 - cos(n_c, n_r)
    fw_freq_manhattan  = 0.5 * sum over w of | n_c(w) / |FW(c)| - n_r(w) / |FW(r)| |

The second is the total-variation distance between the two function-word distributions. Both lie in
``[0, 1]`` and ignore word order, which is what separates them from FWED. Both are computed in
integers up to one final division, so identity and symmetry hold exactly, not only approximately.

See ``docs/designs/M16-distance-and-classifier-comparison.md`` section 3.
"""

from __future__ import annotations

import math
from collections import Counter

from mmlsa.distance.base import DistanceResult
from mmlsa.distance.tokenize import extract_function_words, load_function_words


class _FunctionWordFrequency:
    """The shared part: count each side's function words, and handle the empty cases."""

    name = ""

    def __init__(self, function_words_path: str, *, with_detail: bool = False) -> None:
        self._function_words = load_function_words(function_words_path)
        self._with_detail = with_detail

    def __call__(self, original: str, rewrite: str) -> DistanceResult:
        """Return the distance between the function-word counts of the two texts.

        Neither side has a function word: 0, flagged ``degenerate``, as for FWED. Only one side
        has none: 1, because every function word had to be introduced or removed.
        """
        counts_original = Counter(extract_function_words(original, self._function_words))
        counts_rewrite = Counter(extract_function_words(rewrite, self._function_words))
        n_original = counts_original.total()
        n_rewrite = counts_rewrite.total()

        if n_original == 0 and n_rewrite == 0:
            return DistanceResult(value=0.0, n_units_original=0, n_units_rewrite=0, degenerate=True)
        if n_original == 0 or n_rewrite == 0:
            value = 1.0
        else:
            value = min(1.0, max(0.0, self._distance(counts_original, counts_rewrite)))

        detail = (
            {"original": dict(counts_original), "rewrite": dict(counts_rewrite)}
            if self._with_detail
            else None
        )
        return DistanceResult(
            value=value, n_units_original=n_original, n_units_rewrite=n_rewrite, detail=detail
        )

    @staticmethod
    def _distance(left: Counter[str], right: Counter[str]) -> float:
        """The distance between two non-empty count vectors."""
        raise NotImplementedError


class FunctionWordFrequencyCosine(_FunctionWordFrequency):
    """One minus the cosine similarity of the two function-word count vectors."""

    name = "fw_freq_cosine"

    @staticmethod
    def _distance(left: Counter[str], right: Counter[str]) -> float:
        """``1 - cos``, with the dot product and the squared norms kept as integers."""
        dot = sum(count * right[word] for word, count in left.items())
        squared_norms = sum(c * c for c in left.values()) * sum(c * c for c in right.values())
        return 1.0 - dot / math.sqrt(squared_norms)


class FunctionWordFrequencyManhattan(_FunctionWordFrequency):
    """Half the L1 distance between the two function-word distributions (total variation)."""

    name = "fw_freq_manhattan"

    @staticmethod
    def _distance(left: Counter[str], right: Counter[str]) -> float:
        """``sum |a/A - b/B| / 2``, written as ``sum |a*B - b*A| / (2*A*B)`` over integers."""
        total_left = left.total()
        total_right = right.total()
        numerator = sum(
            abs(left[word] * total_right - right[word] * total_left)
            for word in left.keys() | right.keys()
        )
        return numerator / (2 * total_left * total_right)
