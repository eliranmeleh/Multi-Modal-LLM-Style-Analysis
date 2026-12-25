"""A style distance over the density of function words along a passage, compared with FWED in M16.

Cut the tokens of ``x`` into consecutive windows of ``window`` tokens, the last one possibly shorter.
Each window gives the share of its tokens that are function words, so ``x`` becomes the sequence
``s(x)``. The distance is the dynamic-time-warping cost between ``s(c)`` and ``s(r)``, with cost
``|a - b|`` per step, divided by ``max(len(s(c)), len(s(r)))``.

A token that is only digits is left out before the windows are cut. An edition may print line numbers
in the margin and a rewrite leaves them out, which would shift every window after them and read as a
change of rhythm (#84, ``docs/RESULTS.md`` F-25). ``skip_numbers=False`` counts every token.

A monotone path of that many steps always exists and each step costs at most 1, so the value lies
in ``[0, 1]``. It measures the rhythm of function words, not which ones were used. This definition
is the project's own (``docs/designs/M16-distance-and-classifier-comparison.md`` section 3).
"""

from __future__ import annotations

import numpy as np

from mmlsa.distance.base import DistanceResult
from mmlsa.distance.tokenize import load_function_words, tokenize


def dtw_cost(left: list[float], right: list[float]) -> float:
    """The minimal dynamic-time-warping cost between two non-empty sequences, step cost ``|a-b|``."""
    n, m = len(left), len(right)
    cost = np.full((n + 1, m + 1), np.inf)
    cost[0, 0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            step = abs(left[i - 1] - right[j - 1])
            cost[i, j] = step + min(cost[i - 1, j], cost[i, j - 1], cost[i - 1, j - 1])
    return float(cost[n, m])


class FunctionWordDensitySignal:
    """DTW between the per-window function-word shares of a chunk and its rewrite."""

    name = "signal"

    def __init__(
        self,
        function_words_path: str,
        *,
        with_detail: bool = False,
        window: int = 20,
        skip_numbers: bool = True,
    ) -> None:
        if window < 1:
            raise ValueError(f"signal window must be at least 1 token, got {window}")
        self._vocabulary = frozenset(load_function_words(function_words_path))
        self._with_detail = with_detail
        self._window = window
        self._skip_numbers = skip_numbers

    @property
    def window(self) -> int:
        """Tokens per window."""
        return self._window

    @property
    def skip_numbers(self) -> bool:
        """Whether a token that is only digits is left out of the windows."""
        return self._skip_numbers

    def density(self, text: str) -> list[float]:
        """``s(x)``: the function-word share of each consecutive window of tokens."""
        tokens = tokenize(text)
        if self._skip_numbers:
            tokens = [token for token in tokens if not token.isdigit()]
        return [
            sum(token in self._vocabulary for token in chunk) / len(chunk)
            for chunk in (
                tokens[start : start + self._window]
                for start in range(0, len(tokens), self._window)
            )
        ]

    def __call__(self, original: str, rewrite: str) -> DistanceResult:
        """Compute the signal distance.

        Neither side has a function word: 0, flagged ``degenerate``, as for FWED. A text with no
        token at all has no window; it is compared as the single window ``[0.0]``, a passage with
        no function word.
        """
        s_original = self.density(original)
        s_rewrite = self.density(rewrite)
        degenerate = not any(s_original) and not any(s_rewrite)

        if degenerate:
            value = 0.0
        else:
            left = s_original or [0.0]
            right = s_rewrite or [0.0]
            value = dtw_cost(left, right) / max(len(left), len(right))
            value = min(1.0, max(0.0, value))

        detail = {"original": s_original, "rewrite": s_rewrite} if self._with_detail else None
        return DistanceResult(
            value=value,
            n_units_original=len(s_original),
            n_units_rewrite=len(s_rewrite),
            degenerate=degenerate,
            detail=detail,
        )
