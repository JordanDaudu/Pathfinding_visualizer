"""Algorithm registry and shared typing.

Algorithms register themselves through the :func:`register_algorithm` decorator.
That makes the app scalable: to add a new algorithm, create a new module under
``algorithms/`` and decorate its generator function.
"""

from collections.abc import Callable, Generator
from dataclasses import dataclass
from typing import Any

from grid import Grid
from models import GridPosition, SearchStats

# Each yielded step sends an action string plus a payload that the app can
# interpret and convert into visual changes.
StepPayload = GridPosition | list[GridPosition] | dict[str, Any] | None
StepGenerator = Generator[tuple[str, StepPayload], None, None]
AlgorithmRunner = Callable[[Grid, SearchStats], StepGenerator]


@dataclass(frozen=True)
class AlgorithmDefinition:
    """Small container used by the registry to expose an algorithm runner."""

    key: str
    runner: AlgorithmRunner


# Runtime registry populated by decorator calls during module import.
ALGORITHM_REGISTRY: dict[str, AlgorithmDefinition] = {}


def register_algorithm(key: str) -> Callable[[AlgorithmRunner], AlgorithmRunner]:
    """Register an algorithm generator under a user-facing key.

    The returned decorator lets each algorithm file self-register without having
    to touch central dispatcher code.
    """

    def decorator(func: AlgorithmRunner) -> AlgorithmRunner:
        ALGORITHM_REGISTRY[key] = AlgorithmDefinition(key=key, runner=func)
        return func

    return decorator
