import random
import sys
import time

if __name__ == "__main__" and not __package__:
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.distance import build_distance_matrix
from utils.solver_result import SolverResult
from utils.validation import validate_distance_matrix, validate_solver_options


class CSASolverResult(SolverResult):
    iterations: int


def validate_matrix(dist):
    """Kiểm tra ma trận khoảng cách và trả về số thành phố."""
    validate_distance_matrix(dist)
    return len(dist)


def tour_length(dist, tour):
    """Độ dài chu trình đóng: cộng cả cạnh quay về điểm đầu."""
    n = len(tour)
    if n <= 1:
        return 0.0
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def is_valid_tour(tour, n, start=None):
    """Đủ n điểm, không lặp, đúng khoảng 0..n-1 (và bắt đầu từ start nếu có)."""
    if len(tour) != n or sorted(tour) != list(range(n)):
        return False
    return start is None or tour[0] == start


def decode(keys, start, n):
    """Khóa số -> thứ tự thăm. Điểm đầu cố định, các điểm còn lại sắp theo khóa."""
    others = [c for c in range(n) if c != start]
    order = sorted(range(len(keys)), key=lambda k: keys[k])  # argsort
    return [start] + [others[k] for k in order]


def euclid_matrix(points):
    """Tiện ích: ma trận Euclid từ danh sách tọa độ [(x, y), ...]."""
    return build_distance_matrix(points)


def crow_search_tsp(
    dist,
    n_crows=30,
    max_iter=300,
    ap=0.1,
    fl=2.0,
    start=0,
    seed=None,
    time_limit=None,   # giây; None = không giới hạn
    patience=None,     # dừng nếu số vòng liên tiếp không cải thiện; None = tắt
    trace=False,       # True: ghi lại truy vết từng bước (dùng cho báo cáo)
):
    """
    Trả về dict:
      tour        : danh sách điểm theo thứ tự thăm (bắt đầu từ `start`, chưa lặp điểm đầu)
      length      : độ dài chu trình đóng
      history     : sau khởi tạo, từng vòng và cải thiện ở vòng dở dang nếu có
      iterations  : số vòng hoàn tất
      timed_out   : True nếu dừng vì hết giờ
      stop_reason : 'max_iter' | 'time_limit' | 'patience' | 'trivial'
      runtime_ms  : thời gian giải (ms)
      seed, params: để tái lập kết quả
      trace       : danh sách bước truy vết (rỗng nếu trace=False)
    """
    # ---- kiểm tra đầu vào ----
    n = validate_matrix(dist)
    if not isinstance(start, int) or not (0 <= start < n):
        raise ValueError("Điểm đầu không hợp lệ.")
    if isinstance(n_crows, bool) or not isinstance(n_crows, int) or n_crows < 2:
        raise ValueError("Số con quạ phải là số nguyên từ 2 trở lên.")
    if isinstance(max_iter, bool) or not isinstance(max_iter, int) or max_iter < 0:
        raise ValueError("Số vòng lặp tối đa phải là số nguyên không âm.")
    if isinstance(ap, bool) or not isinstance(ap, (int, float)) or not 0.0 <= ap <= 1.0:
        raise ValueError("AP phải nằm trong [0, 1].")
    if isinstance(fl, bool) or not isinstance(fl, (int, float)) or not 0 < fl <= sys.float_info.max:
        raise ValueError("Độ dài bay phải là số hữu hạn lớn hơn 0.")

    params = dict(n_crows=n_crows, max_iter=max_iter, ap=ap, fl=fl, start=start,
                  time_limit=time_limit, patience=patience)
    t0 = time.perf_counter()

    def expired():
        return time_limit is not None and time.perf_counter() - t0 >= time_limit

    def finish(tour, length, history, reason, trace_log):
        completed = len(history) - 1
        if length < history[-1]:
            history.append(length)
        elapsed = time.perf_counter() - t0
        timed_out = time_limit is not None and elapsed >= time_limit
        return dict(tour=tour, length=length, history=history, iterations=completed,
                    timed_out=timed_out, stop_reason="time_limit" if timed_out else reason,
                    runtime_ms=elapsed * 1000, seed=seed, params=params, trace=trace_log)

    rng = random.Random(seed)
    m = n - 1  # số khóa mỗi quạ

    # ---- trường hợp tầm thường: n <= 3 chỉ có 1 chu trình (theo độ dài) ----
    if n <= 3:
        tour = [start] + [c for c in range(n) if c != start]
        L = tour_length(dist, tour)
        return finish(tour, L, [L], "trivial", [])

    def fitness(keys):
        return tour_length(dist, decode(keys, start, n))

    # ---- 1. Khởi tạo vị trí và bộ nhớ ----
    # Luôn đánh giá ít nhất một nghiệm để có chu trình hợp lệ khi hết giờ.
    X, M, F = [], [], []
    for i in range(n_crows):
        if i and expired():
            break
        keys = [rng.random() for _ in range(m)]
        X.append(keys)
        M.append(keys[:])
        F.append(fitness(keys))

    best_idx = min(range(len(F)), key=F.__getitem__)
    best_len = F[best_idx]
    best_keys = M[best_idx][:]
    history = [best_len]
    trace_log = []
    if trace:
        trace_log.append(dict(iter=0, event="init",
                              best=best_len,
                              memory_lengths=[round(f, 4) for f in F]))

    stop_reason = "max_iter"
    no_improve = 0

    def current_result(reason):
        return finish(decode(best_keys, start, n), best_len, history, reason, trace_log)

    # ---- 2. Vòng lặp chính ----
    for it in range(1, max_iter + 1):
        new_X, steps = [], []
        for i in range(n_crows):
            if expired():
                return current_result("time_limit")
            j = rng.randrange(n_crows - 1)
            if j >= i:
                j += 1                          # j != i
            r = rng.random()
            if r >= ap:                         # j không biết bị theo dõi -> bám theo
                ri = rng.random()
                new = [X[i][d] + ri * fl * (M[j][d] - X[i][d]) for d in range(m)]
                branch = "follow"
            else:                               # j đánh lừa -> nhảy ngẫu nhiên
                new = [rng.random() for _ in range(m)]
                branch = "random"
            new_X.append(new)
            steps.append((i, j, r, branch))

        improved_round = False
        for (i, j, r, branch), new in zip(steps, new_X):
            if expired():
                return current_result("time_limit")
            f_new = fitness(new)
            X[i] = new                          # luôn hợp lệ nhờ mã hóa random-key
            updated = f_new < F[i]
            if updated:
                M[i], F[i] = new[:], f_new
                if f_new < best_len:
                    best_len, best_keys = f_new, new[:]
                    improved_round = True
            if trace:
                trace_log.append(dict(
                    iter=it, crow=i, follows=j, r=round(r, 4), branch=branch,
                    tour=decode(new, start, n), length=round(f_new, 4),
                    memory_updated=updated, best=round(best_len, 4)))

        history.append(best_len)
        no_improve = 0 if improved_round else no_improve + 1

        # 2c. Điều kiện dừng
        if patience is not None and no_improve >= patience:
            stop_reason = "patience"
            break

    return current_result(stop_reason)


def solve(
    distance_matrix, *, start=0, time_limit=None, population_size=30, max_iterations=300,
    awareness_probability=0.1, flight_length=2.0, seed=None,
) -> CSASolverResult:
    """Return a project-standard result while preserving the standalone CSA API."""
    validate_solver_options(start, time_limit)
    result = crow_search_tsp(
        distance_matrix, start=start, time_limit=time_limit, n_crows=population_size,
        max_iter=max_iterations, ap=awareness_probability, fl=flight_length, seed=seed,
    )
    return {
        "route": result["tour"] + [start],
        "distance": result["length"],
        "runtime_ms": result["runtime_ms"],
        "iterations": result["iterations"],
        "status": "timeout" if result["timed_out"] else "completed",
        "optimality_proven": False,
    }


if __name__ == "__main__":
    pts = [(0, 0), (1, 0), (1, 1), (0, 1)]
    res = crow_search_tsp(euclid_matrix(pts), seed=42)
    print("Tour:", res["tour"] + [res["tour"][0]])
    print("Độ dài:", round(res["length"], 6), "| vòng:", res["iterations"],
          "| dừng do:", res["stop_reason"], "| ms:", round(res["runtime_ms"], 2))
