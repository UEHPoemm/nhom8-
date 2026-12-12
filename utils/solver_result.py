from typing import Literal, TypedDict


class SolverResult(TypedDict):
    """Shared result for completed searches and timeouts with a feasible tour."""

    route: list[int]
    distance: float
    runtime_ms: float
    status: Literal["completed", "timeout"]
    optimality_proven: bool
