"""
Crow Search Algorithm (CSA) cho bài toán TSP - tự cài đặt từ đầu.
Người phụ trách: Nguyễn Quang Linh (Nhóm 8 - Trí tuệ nhân tạo, UEH)

Ý tưởng mã hóa (random-key):
  - Cố định điểm đầu `start`.
  - Mỗi con quạ giữ một vector n-1 "khóa số" thực, mỗi khóa ứng với 1 điểm còn lại.
  - Sắp xếp tăng dần các khóa -> thứ tự thăm. Vì sắp xếp luôn cho hoán vị,
    mọi nghiệm đều hợp lệ (đủ điểm, không lặp), không cần bước "sửa nghiệm".
  - Chu trình đóng bằng cạnh quay về điểm đầu khi tính độ dài.

Cập nhật vị trí (Askarzadeh, 2016):
  Quạ i chọn ngẫu nhiên quạ j (j != i) để bám theo.
  - Nếu r >= AP (j không biết bị theo dõi): x_i <- x_i + r_i * fl * (m_j - x_i)
  - Ngược lại (j đánh lừa): x_i <- vị trí ngẫu nhiên mới
  Sau đó m_i <- x_i mới nếu độ dài tốt hơn m_i cũ.
"""
import math
import random
import time


# ----------------------------------------------------------------------------
# Hàm phụ (độc lập, có thể thay bằng hàm dùng chung của nhóm - utils/)
# ----------------------------------------------------------------------------
def validate_matrix(dist):
    """Kiểm tra ma trận khoảng cách; báo lỗi ValueError nếu sai."""
    if not isinstance(dist, (list, tuple)) or len(dist) == 0:
        raise ValueError("Ma trận khoảng cách rỗng hoặc sai kiểu.")
    n = len(dist)
    for row in dist:
        if not isinstance(row, (list, tuple)) or len(row) != n:
            raise ValueError("Ma trận khoảng cách phải vuông n x n.")
        for v in row:
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise ValueError("Ma trận chứa giá trị không phải số.")
            if math.isnan(v) or math.isinf(v) or v < 0:
                raise ValueError("Khoảng cách phải là số hữu hạn, không âm.")
    return n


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
    return [[math.dist(p, q) for q in points] for p in points]


# ----------------------------------------------------------------------------
# Thuật toán chính
# ----------------------------------------------------------------------------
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
      history     : độ dài tốt nhất sau mỗi vòng (history[0] = sau khởi tạo)
      iterations  : số vòng đã chạy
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
    if n_crows < 2:
        raise ValueError("Cần ít nhất 2 con quạ.")
    if max_iter < 0:
        raise ValueError("max_iter phải >= 0.")
    if not (0.0 <= ap <= 1.0):
        raise ValueError("AP phải nằm trong [0, 1].")
    if fl <= 0:
        raise ValueError("Flight length phải > 0.")

    params = dict(n_crows=n_crows, max_iter=max_iter, ap=ap, fl=fl, start=start,
                  time_limit=time_limit, patience=patience)
    t0 = time.perf_counter()
    rng = random.Random(seed)
    m = n - 1  # số khóa mỗi quạ

    # ---- trường hợp tầm thường: n <= 3 chỉ có 1 chu trình (theo độ dài) ----
    if n <= 3:
        tour = [start] + [c for c in range(n) if c != start]
        L = tour_length(dist, tour)
        return dict(tour=tour, length=L, history=[L], iterations=0,
                    timed_out=False, stop_reason="trivial",
                    runtime_ms=(time.perf_counter() - t0) * 1000,
                    seed=seed, params=params, trace=[])

    def fitness(keys):
        return tour_length(dist, decode(keys, start, n))

    # ---- 1. Khởi tạo vị trí và bộ nhớ ----
    X = [[rng.random() for _ in range(m)] for _ in range(n_crows)]
    M = [x[:] for x in X]                      # ban đầu bộ nhớ = vị trí
    F = [fitness(x) for x in M]                # độ dài của bộ nhớ

    best_idx = min(range(n_crows), key=lambda i: F[i])
    best_len = F[best_idx]
    best_keys = M[best_idx][:]
    history = [best_len]
    trace_log = []
    if trace:
        trace_log.append(dict(iter=0, event="init",
                              best=best_len,
                              memory_lengths=[round(f, 4) for f in F]))

    stop_reason = "max_iter"
    timed_out = False
    no_improve = 0
    it = 0

    # ---- 2. Vòng lặp chính ----
    for it in range(1, max_iter + 1):
        if time_limit is not None and (time.perf_counter() - t0) >= time_limit:
            stop_reason, timed_out = "time_limit", True
            it -= 1
            break

        # 2a. Sinh vị trí mới cho mọi quạ (dùng bộ nhớ của vòng trước)
        new_X, steps = [], []
        for i in range(n_crows):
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

        # 2b. Đánh giá, cập nhật vị trí và bộ nhớ
        improved_round = False
        for (i, j, r, branch), new in zip(steps, new_X):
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

    tour = decode(best_keys, start, n)
    return dict(tour=tour, length=best_len, history=history, iterations=it,
                timed_out=timed_out, stop_reason=stop_reason,
                runtime_ms=(time.perf_counter() - t0) * 1000,
                seed=seed, params=params, trace=trace_log)


if __name__ == "__main__":
    # Demo nhanh: hình vuông cạnh 1 -> tối ưu = 4
    pts = [(0, 0), (1, 0), (1, 1), (0, 1)]
    res = crow_search_tsp(euclid_matrix(pts), seed=42)
    print("Tour:", res["tour"] + [res["tour"][0]])
    print("Độ dài:", round(res["length"], 6), "| vòng:", res["iterations"],
          "| dừng do:", res["stop_reason"], "| ms:", round(res["runtime_ms"], 2))
