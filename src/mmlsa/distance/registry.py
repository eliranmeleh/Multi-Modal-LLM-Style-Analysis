"""The style-distance registry.

Phase B compares several distances on the *same recorded rewrites*, so the metric has to be
selectable by configuration without touching pipeline code. The registry exists from day one
(``docs/DECISIONS.md`` I15); the frequency and signal distances joined FWED for that comparison
(milestone M16).
"""

from __future__ import annotations

from collections.abc import Callable

from mmlsa.distance.base import StyleDistance
from mmlsa.distance.frequency import FunctionWordFrequencyCosine, FunctionWordFrequencyManhattan
from mmlsa.distance.fwed import FunctionWordEditDistance
from mmlsa.distance.signal import FunctionWordDensitySignal

DistanceFactory = Callable[..., StyleDistance]

_REGISTRY: dict[str, DistanceFactory] = {
    FunctionWordEditDistance.name: FunctionWordEditDistance,
    FunctionWordFrequencyCosine.name: FunctionWordFrequencyCosine,
    FunctionWordFrequencyManhattan.name: FunctionWordFrequencyManhattan,
    FunctionWordDensitySignal.name: FunctionWordDensitySignal,
}


def register(name: str, factory: DistanceFactory) -> None:
    """Register a distance implementation under ``name``."""
    if name in _REGISTRY:
        raise ValueError(f"distance '{name}' is already registered")
    _REGISTRY[name] = factory


def available() -> list[str]:
    """The names of every registered distance."""
    return sorted(_REGISTRY)


def build_distance(
    name: str, function_words_path: str, *, with_detail: bool = False, **options: object
) -> StyleDistance:
    """Construct the configured distance.

    ``options`` go to the distance's constructor unchanged, such as ``window`` for ``signal``.
    An unimplemented but specified metric fails here with a message naming what is available, rather
    than failing later with an attribute error deep inside the scoring loop.
    """
    factory = _REGISTRY.get(name)
    if factory is None:
        raise ValueError(f"unknown distance '{name}'. Available: {', '.join(available())}")
    return factory(function_words_path, with_detail=with_detail, **options)
