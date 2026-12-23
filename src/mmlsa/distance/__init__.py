"""Style distances: the tokenizer, the metrics, and the registry that selects between them."""

from mmlsa.distance.base import DistanceResult, StyleDistance
from mmlsa.distance.frequency import FunctionWordFrequencyCosine, FunctionWordFrequencyManhattan
from mmlsa.distance.fwed import FunctionWordEditDistance
from mmlsa.distance.registry import available, build_distance, register
from mmlsa.distance.signal import FunctionWordDensitySignal

__all__ = [
    "DistanceResult",
    "FunctionWordDensitySignal",
    "FunctionWordEditDistance",
    "FunctionWordFrequencyCosine",
    "FunctionWordFrequencyManhattan",
    "StyleDistance",
    "available",
    "build_distance",
    "register",
]
