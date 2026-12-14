import random
import time

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.distance import build_distance_matrix
from utils.solver_result import SolverResult
from utils.validation import validate_distance_matrix, validate_solver_options


def validate_matrix(dist):
    """Kiá»ƒm tra ma tráº­n khoáº£ng cÃ¡ch vÃ  tráº£ vá» sá»‘ thÃ nh phá»‘."""
    validate_distance_matrix(dist)
    return len(dist)


def tour_length(dist, tour):
    """Äá»™ dÃ i chu trÃ¬nh Ä‘Ã³ng: cá»™ng cáº£ cáº¡nh quay vá» Ä‘iá»ƒm Ä‘áº§u."""
    n = len(tour)
    if n <= 1:
        return 0.0
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def is_valid_tour(tour, n, start=None):
    """Äá»§ n Ä‘iá»ƒm, khÃ´ng láº·p, Ä‘Ãºng khoáº£ng 0..n-1 (vÃ  báº¯t Ä‘áº§u tá»« start náº¿u cÃ³)."""
    if len(tour) != n or sorted(tour) != list(range(n)):
        return False
    return start is None or tour[0] == start


def decode(keys, start, n):
    """KhÃ³a sá»‘ -> thá»© tá»± thÄƒm. Äiá»ƒm Ä‘áº§u cá»‘ Ä‘á»‹nh, cÃ¡c Ä‘iá»ƒm cÃ²n láº¡i sáº¯p theo khÃ³a."""
    others = [c for c in range(n) if c != start]
    order = sorted(range(len(keys)), key=lambda k: keys[k])  # argsort
    return [start] + [others[k] for k in order]


def euclid_matrix(points):
    """Tiá»‡n Ã­ch: ma tráº­n Euclid tá»« danh sÃ¡ch tá»a Ä‘á»™ [(x, y), ...]."""
    return build_distance_matrix(points)


def crow_search_tsp(
    dist,
    n_crows=30,
    max_iter=300,
    ap=0.1,
    fl=2.0,
    start=0,
    seed=None,
    time_limit=None,   # giÃ¢y; None = khÃ´ng giá»›i háº¡n
    patience=None,     # dá»«ng náº¿u sá»‘ vÃ²ng liÃªn tiáº¿p khÃ´ng cáº£i thiá»‡n; None = táº¯t
    trace=False,       # True: ghi láº¡i truy váº¿t tá»«ng bÆ°á»›c (dÃ¹ng cho bÃ¡o cÃ¡o)
):
    """
    Tráº£ vá» dict:
      tour        : danh sÃ¡ch Ä‘iá»ƒm theo thá»© tá»± thÄƒm (báº¯t Ä‘áº§u tá»« `start`, chÆ°a láº·p Ä‘iá»ƒm Ä‘áº§u)
      length      : Ä‘á»™ dÃ i chu trÃ¬nh Ä‘Ã³ng
      history     : Ä‘á»™ dÃ i tá»‘t nháº¥t sau má»—i vÃ²ng (history[0] = sau khá»Ÿi táº¡o)
      iterations  : sá»‘ vÃ²ng Ä‘Ã£ cháº¡y
      timed_out   : True náº¿u dá»«ng vÃ¬ háº¿t giá»
      stop_reason : 'max_iter' | 'time_limit' | 'patience' | 'trivial'
      runtime_ms  : thá»i gian giáº£i (ms)
      seed, params: Ä‘á»ƒ tÃ¡i láº­p káº¿t quáº£
      trace       : danh sÃ¡ch bÆ°á»›c truy váº¿t (rá»—ng náº¿u trace=False)
    """
    # ---- kiá»ƒm tra Ä‘áº§u vÃ o ----
    n = validate_matrix(dist)
    if not isinstance(start, int) or not (0 <= start < n):
        raise ValueError("Äiá»ƒm Ä‘áº§u khÃ´ng há»£p lá»‡.")
    if n_crows < 2:
        raise ValueError("Cáº§n Ã­t nháº¥t 2 con quáº¡.")
    if max_iter < 0:
        raise ValueError("max_iter pháº£i >= 0.")
    if not (0.0 <= ap <= 1.0):
        raise ValueError("AP pháº£i náº±m trong [0, 1].")
    if fl <= 0:
        raise ValueError("Flight length pháº£i > 0.")

    params = dict(n_crows=n_crows, max_iter=max_iter, ap=ap, fl=fl, start=start,
                  time_limit=time_limit, patience=patience)
    t0 = time.perf_counter()
    rng = random.Random(seed)
    m = n - 1  # sá»‘ khÃ³a má»—i quáº¡

    # ---- trÆ°á»ng há»£p táº§m thÆ°á»ng: n <= 3 chá»‰ cÃ³ 1 chu trÃ¬nh (theo Ä‘á»™ dÃ i) ----
    if n <= 3:
        tour = [start] + [c for c in range(n) if c != start]
        L = tour_length(dist, tour)
        return dict(tour=tour, length=L, history=[L], iterations=0,
                    timed_out=False, stop_reason="trivial",
                    runtime_ms=(time.perf_counter() - t0) * 1000,
                    seed=seed, params=params, trace=[])

    def fitness(keys):
        return tour_length(dist, decode(keys, start, n))

    # ---- 1. Khá»Ÿi táº¡o vá»‹ trÃ­ vÃ  bá»™ nhá»› ----
    X = [[rng.random() for _ in range(m)] for _ in range(n_crows)]
    M = [x[:] for x in X]                      # ban Ä‘áº§u bá»™ nhá»› = vá»‹ trÃ­
    F = [fitness(x) for x in M]                # Ä‘á»™ dÃ i cá»§a bá»™ nhá»›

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

    # ---- 2. VÃ²ng láº·p chÃ­nh ----
    for it in range(1, max_iter + 1):
        if time_limit is not None and (time.perf_counter() - t0) >= time_limit:
            stop_reason, timed_out = "time_limit", True
            it -= 1
            break

        new_X, steps = [], []
        for i in range(n_crows):
            j = rng.randrange(n_crows - 1)
            if j >= i:
                j += 1                          # j != i
            r = rng.random()
            if r >= ap:                         # j khÃ´ng biáº¿t bá»‹ theo dÃµi -> bÃ¡m theo
                ri = rng.random()
                new = [X[i][d] + ri * fl * (M[j][d] - X[i][d]) for d in range(m)]
                branch = "follow"
            else:                               # j Ä‘Ã¡nh lá»«a -> nháº£y ngáº«u nhiÃªn
                new = [rng.random() for _ in range(m)]
                branch = "random"
            new_X.append(new)
            steps.append((i, j, r, branch))

        improved_round = False
        for (i, j, r, branch), new in zip(steps, new_X):
            f_new = fitness(new)
            X[i] = new                          # luÃ´n há»£p lá»‡ nhá» mÃ£ hÃ³a random-key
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

        # 2c. Äiá»u kiá»‡n dá»«ng
        if patience is not None and no_improve >= patience:
            stop_reason = "patience"
            break

    tour = decode(best_keys, start, n)
    return dict(tour=tour, length=best_len, history=history, iterations=it,
                timed_out=timed_out, stop_reason=stop_reason,
                runtime_ms=(time.perf_counter() - t0) * 1000,
                seed=seed, params=params, trace=trace_log)


def solve(
    distance_matrix, *, start=0, time_limit=None, population_size=30, max_iterations=300,
    awareness_probability=0.1, flight_length=2.0, seed=None,
) -> SolverResult:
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
    print("Äá»™ dÃ i:", round(res["length"], 6), "| vÃ²ng:", res["iterations"],
          "| dá»«ng do:", res["stop_reason"], "| ms:", round(res["runtime_ms"], 2))

