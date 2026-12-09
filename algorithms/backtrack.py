import math
import time


def validate_matrix(dist):
    """Kiểm tra ma trận khoảng cách."""
    if not isinstance(dist, (list, tuple)) or len(dist) == 0:
        raise ValueError("Ma trận khoảng cách rỗng hoặc sai kiểu.")

    n = len(dist)

    for row in dist:
        if not isinstance(row, (list, tuple)) or len(row) != n:
            raise ValueError("Ma trận phải vuông n x n.")

        for value in row:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Ma trận chứa giá trị không phải số.")

            if not math.isfinite(value) or value < 0:
                raise ValueError("Khoảng cách phải hữu hạn và không âm.")

    return n

def backtrack_tsp(dist, start=0, trace=False):
    """
    Giải bài toán TSP bằng Backtracking kết hợp cắt nhánh.

    Parameters:
        dist: Ma trận khoảng cách.
        start: Thành phố xuất phát.
        trace: Bật/tắt ghi lại quá trình tìm kiếm.

    Returns:
        Dictionary gồm tour, length, runtime_ms,
        optimality_proven và trace.
    """

    n = validate_matrix(dist)

    if not isinstance(start, int) or not (0 <= start < n):
        raise ValueError("Thành phố xuất phát không hợp lệ.")

    path = [start]

    visited = [False] * n
    visited[start] = True

    best_tour = []
    best_length = float("inf")

    trace_log = []

    def search(current_cost):

        nonlocal best_tour, best_length

        if len(path) == n:

            total_cost = current_cost + dist[path[-1]][start]

            if total_cost < best_length:
                best_length = total_cost
                best_tour = path.copy()

            if trace:
                trace_log.append({
                    "event": "complete",
                    "tour": path.copy(),
                    "length": total_cost,
                    "best": best_length
                })

            return

        current_city = path[-1]

        for next_city in range(n):

            if visited[next_city]:
                continue

            next_cost = current_cost + dist[current_city][next_city]

            if next_cost >= best_length:
                if trace:
                    trace_log.append({
                        "event": "prune",
                        "city": next_city,
                        "cost": next_cost,
                        "best": best_length
                    })
                continue

            path.append(next_city)
            visited[next_city] = True

            if trace:
                trace_log.append({
                    "event": "choose",
                    "city": next_city,
                    "path": path.copy(),
                    "cost": next_cost
                })

            search(next_cost)

            visited[next_city] = False
            path.pop()

            if trace:
                trace_log.append({
                    "event": "backtrack",
                    "city": next_city,
                    "path": path.copy()
                })

    start_time = time.perf_counter()

    search(0)

    runtime_ms = (time.perf_counter() - start_time) * 1000

    return {
        "tour": best_tour,
        "length": best_length,
        "runtime_ms": runtime_ms,
        "optimality_proven": True,
        "trace": trace_log
    }
