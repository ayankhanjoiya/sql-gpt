"""Optional progress callbacks for measured SQL pipeline operations."""

from contextlib import contextmanager
from dataclasses import dataclass
from time import perf_counter
from typing import Callable, Optional

StageCallback = Callable[[str, str, Optional[float]], None]


@dataclass
class StageResult:
    outcome: str = "Success"


@contextmanager
def track_stage(callback: Optional[StageCallback], name: str, initial_status: str = "Running"):
    """Report the start and measured outcome of an operation in seconds."""
    result = StageResult()
    if callback is None:
        yield result
        return

    callback(name, initial_status, None)
    start = perf_counter()
    try:
        yield result
    except BaseException:
        result.outcome = "Failed"
        raise
    finally:
        callback(name, result.outcome, perf_counter() - start)
