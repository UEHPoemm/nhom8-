import math
from typing import Literal, TypedDict

from utils.validation import calculate_tour_cost, validate_tour


class SolverResult(TypedDict):
    """Shared result for completed searches and timeouts with a feasible tour."""

    route: list[int]
    distance: float
    runtime_ms: float
    status: Literal["completed", "timeout"]
    optimality_proven: bool


def validate_solver_result(result: SolverResult, distance_matrix: list[list[float]]) -> SolverResult:
    """Kiểm tra kết quả solver và xác nhận lại độ dài bằng ma trận đầu vào."""
    required_fields = SolverResult.__required_keys__
    if not isinstance(result, dict) or not required_fields.issubset(result):
        raise RuntimeError("Hàm solve() phải trả về đủ các trường của SolverResult.")

    try:
        validate_tour(result["route"], len(distance_matrix), start=0)
        recalculated_distance = calculate_tour_cost(result["route"], distance_matrix)
    except (TypeError, ValueError, IndexError) as exc:
        raise RuntimeError(f"Solver trả về chu trình không hợp lệ: {exc}") from exc

    reported_distance = result["distance"]
    if (isinstance(reported_distance, bool)
            or not isinstance(reported_distance, (int, float))
            or not math.isfinite(reported_distance)):
        raise RuntimeError("Solver trả về độ dài chu trình không hợp lệ.")
    if not math.isclose(reported_distance, recalculated_distance, rel_tol=1e-9, abs_tol=1e-9):
        raise RuntimeError(
            "Độ dài solver trả về không khớp với ma trận: "
            f"{reported_distance} != {recalculated_distance}."
        )

    return {**result, "distance": recalculated_distance}
