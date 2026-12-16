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

            try:
                finite = math.isfinite(value)
            except (TypeError, OverflowError):
                finite = False

            if not finite or value < 0:
                raise ValueError("Khoảng cách phải hữu hạn và không âm.")

    return n


def _validate_solver_inputs(dist, start, time_limit):
    """Kiểm tra dữ liệu đầu vào cho API solve()."""

    n = validate_matrix(dist)

    if isinstance(start, bool) or not isinstance(start, int) or start != 0:
        raise ValueError("Điểm xuất phát phải là thành phố 0.")

    if time_limit is not None:
        if isinstance(time_limit, bool) or not isinstance(time_limit, (int, float)):
            raise ValueError("Giới hạn thời gian không hợp lệ.")

        try:
            finite = math.isfinite(time_limit)
        except (TypeError, OverflowError):
            finite = False

        if not finite or time_limit < 0:
            raise ValueError("Giới hạn thời gian phải hữu hạn và không âm.")

    for i in range(n):
        if dist[i][i] != 0:
            raise ValueError("Đường chéo chính của ma trận phải bằng 0.")

        for j in range(i):
            if dist[i][j] != dist[j][i]:
                raise ValueError("Ma trận khoảng cách phải đối xứng.")

    return n


def _search_tsp(dist, start=0, trace=False, time_limit=None):
    """Bộ tìm kiếm Backtracking kết hợp cắt nhánh và giới hạn thời gian."""

    n = validate_matrix(dist)

    if isinstance(start, bool) or not isinstance(start, int) or not (0 <= start < n):
        raise ValueError("Thành phố xuất phát không hợp lệ.")

    # Khởi tạo một chu trình hợp lệ làm nghiệm tốt nhất ban đầu.
    best_tour = [start] + [
        city for city in range(n) if city != start
    ]

    best_length = sum(
        dist[best_tour[i]][best_tour[(i + 1) % n]]
        for i in range(n)
    )

    path = [start]

    visited = [False] * n
    visited[start] = True

    trace_log = []
    timed_out = False

    search_started = time.perf_counter()

    deadline = (
        None
        if time_limit is None
        else search_started + time_limit
    )

    def time_is_up():
        return deadline is not None and time.perf_counter() >= deadline

    def search(current_cost):
        nonlocal best_tour, best_length, timed_out

        if timed_out:
            return

        if time_is_up():
            timed_out = True
            return

        # Đã thăm tất cả thành phố, cộng thêm cạnh quay về điểm xuất phát.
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

        # Thử từng thành phố chưa được thăm.
        for next_city in range(n):

            if time_is_up():
                timed_out = True
                return

            if visited[next_city]:
                continue

            next_cost = (
                current_cost + dist[current_city][next_city]
            )

            # Cắt nhánh vì mọi cạnh đều có chi phí không âm.
            if next_cost >= best_length:
                if trace:
                    trace_log.append({
                        "event": "prune",
                        "city": next_city,
                        "cost": next_cost,
                        "best": best_length
                    })

                continue

            # Chọn thành phố tiếp theo.
            path.append(next_city)
            visited[next_city] = True

            if trace:
                trace_log.append({
                    "event": "choose",
                    "city": next_city,
                    "path": path.copy(),
                    "cost": next_cost
                })

            # Đệ quy tìm kiếm nhánh tiếp theo.
            search(next_cost)

            # Quay lui, khôi phục trạng thái trước đó.
            visited[next_city] = False
            path.pop()

            if trace:
                trace_log.append({
                    "event": "backtrack",
                    "city": next_city,
                    "path": path.copy()
                })

            if timed_out:
                return

    search(0)

    runtime_ms = (
        time.perf_counter() - search_started
    ) * 1000

    return {
        "tour": best_tour,
        "length": float(best_length),
        "runtime_ms": runtime_ms,
        "optimality_proven": not timed_out,
        "status": "timeout" if timed_out else "completed",
        "trace": trace_log
    }


def backtrack_tsp(dist, start=0, trace=False):
    """API độc lập, giữ tương thích với các test Backtracking hiện tại."""

    result = _search_tsp(
        dist,
        start=start,
        trace=trace
    )

    return {
        "tour": result["tour"],
        "length": result["length"],
        "runtime_ms": result["runtime_ms"],
        "optimality_proven": result["optimality_proven"],
        "trace": result["trace"]
    }


def solve(distance_matrix, *, start=0, time_limit=None):
    """API chuẩn để giao diện Streamlit gọi Backtracking."""

    _validate_solver_inputs(
        distance_matrix,
        start,
        time_limit
    )

    result = _search_tsp(
        distance_matrix,
        start=start,
        time_limit=time_limit
    )

    # Đóng chu trình bằng cách quay về thành phố xuất phát.
    route = result["tour"] + [start]

    return {
        "route": route,
        "distance": result["length"],
        "runtime_ms": result["runtime_ms"],
        "status": result["status"],
        "optimality_proven": result["optimality_proven"]
    }
