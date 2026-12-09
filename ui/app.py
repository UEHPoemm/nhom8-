"""Giao diện Streamlit minh họa bài toán TSP (phần 4). Chạy: streamlit run ui/app.py"""
from __future__ import annotations

import csv
import io
import math
import random
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable

import streamlit as st

try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ModuleNotFoundError as exc:
    if exc.name != "matplotlib":
        raise
    st.error("Chưa cài matplotlib. Hãy chạy: python -m pip install -r requirements.txt")
    st.stop()

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

ALGORITHMS = {"Backtrack": "algorithms.backtrack", "Crow Search Algorithm (CSA)": "algorithms.crow_search"}
UNIT = "đơn vị"
GRACE_SECONDS = 2.0  # chờ thêm nếu thuật toán không tự dừng đúng hạn
SAMPLES = ["Hình vuông (4 điểm)", "Ngẫu nhiên", "Theo cụm"]
Point = tuple[float, float]


# ============================================================ LOGIC (không phụ thuộc giao diện)
def euclidean_matrix(points: list[Point]) -> list[list[float]]:
    return [[math.hypot(x1 - x2, y1 - y2) for x2, y2 in points] for x1, y1 in points]


def parse_points(text: str) -> list[Point]:
    """Đọc CSV mỗi dòng 'x,y'; cho phép dòng tiêu đề 'x,y' ở đầu."""
    points: list[Point] = []
    for line_number, row in enumerate(csv.reader(io.StringIO(text)), start=1):
        cells = [cell.strip() for cell in row]
        if not any(cells):
            continue
        if len(cells) != 2:
            raise ValueError(f"Dòng {line_number}: cần đúng 2 giá trị x,y.")
        try:
            x, y = float(cells[0]), float(cells[1])
        except ValueError:
            if not points and [c.lower() for c in cells] == ["x", "y"]:
                continue
            raise ValueError(f"Dòng {line_number}: x và y phải là số.") from None
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError(f"Dòng {line_number}: tọa độ phải là số hữu hạn.")
        points.append((x, y))
    if len(points) < 3:
        raise ValueError("Cần ít nhất 3 thành phố để tạo chu trình TSP.")
    if len(set(points)) < len(points):
        raise ValueError("Có thành phố bị trùng tọa độ.")
    return points


def make_sample(name: str, n: int, seed: int) -> list[Point]:
    rng = random.Random(seed)
    if name == "Hình vuông (4 điểm)":
        return [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    if name == "Theo cụm":
        centers = [(2.0, 2.0), (8.0, 2.0), (5.0, 8.0)]
        return [(round(rng.gauss(cx, 0.8), 4), round(rng.gauss(cy, 0.8), 4))
                for cx, cy in (centers[i % 3] for i in range(n))]
    return [(round(rng.uniform(0, 10), 4), round(rng.uniform(0, 10), 4)) for _ in range(n)]


def normalize_route(route: list[int], n: int) -> list[int]:
    """Xoay chu trình về dạng [0, ..., 0], giữ nguyên thứ tự thăm."""
    route = [int(city) for city in route]
    if len(route) == n + 1 and route[0] == route[-1]:
        route = route[:-1]
    if 0 not in route:
        raise ValueError("chu trình không chứa thành phố 0")
    i = route.index(0)
    return route[i:] + route[:i] + [0]


def is_valid_route(route: list[int], n: int) -> bool:
    return len(route) == n + 1 and route[0] == route[-1] == 0 and sorted(route[:-1]) == list(range(n))


def route_length(route: list[int], distances: list[list[float]]) -> float:
    return sum(distances[a][b] for a, b in zip(route, route[1:]))


def load_solver(module_name: str) -> Callable[..., Any]:
    """Chỉ bắt lỗi khi chưa có tệp/hàm; lỗi bên trong thuật toán để nguyên."""
    try:
        module = __import__(module_name, fromlist=["solve"])
    except ModuleNotFoundError as exc:
        if exc.name and module_name.startswith(exc.name):
            raise RuntimeError(f"Chưa có tệp {module_name.replace('.', '/')}.py.") from None
        raise
    solve = getattr(module, "solve", None)
    if not callable(solve):
        raise RuntimeError(f"{module_name.replace('.', '/')}.py chưa có hàm solve().")
    return solve


class BackgroundRun:
    """Chạy hàm trên luồng nền để giao diện vẫn cập nhật thời gian và báo hết giờ."""

    def __init__(self, func: Callable[..., Any], *args: Any, **kwargs: Any):
        self.result: Any = None
        self.error: BaseException | None = None
        self.solve_ms = 0.0
        self.started = time.perf_counter()
        self._thread = threading.Thread(target=self._run, args=(func, args, kwargs), daemon=True)
        self._thread.start()

    def _run(self, func, args, kwargs) -> None:
        t0 = time.perf_counter()
        try:
            self.result = func(*args, **kwargs)
        except BaseException as exc:  # noqa: BLE001
            self.error = exc
        finally:
            self.solve_ms = (time.perf_counter() - t0) * 1000

    @property
    def done(self) -> bool:
        return not self._thread.is_alive()

    @property
    def elapsed(self) -> float:
        return time.perf_counter() - self.started


# ============================================================ GIAO DIỆN
def draw_route(points, route=None, title="Dữ liệu đầu vào") -> None:
    fig, ax = plt.subplots(figsize=(7, 4.8))
    xs, ys = zip(*points)
    if route:
        ax.plot([points[i][0] for i in route], [points[i][1] for i in route],
                color="#E07A2D", linewidth=1.8, zorder=2, label="Chu trình")
    ax.scatter(xs[1:], ys[1:], s=70, color="#2878B5", zorder=3, label="Thành phố")
    ax.scatter([xs[0]], [ys[0]], s=160, marker="*", color="#C0392B", zorder=4, label="Điểm xuất phát (0)")
    for i, (x, y) in enumerate(points):
        ax.annotate(str(i), (x, y), xytext=(5, 5), textcoords="offset points", fontsize=9)
    ax.set_xlabel(f"Tọa độ x ({UNIT})")
    ax.set_ylabel(f"Tọa độ y ({UNIT})")
    ax.set_title(title)
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(alpha=0.2)
    ax.legend(loc="best", fontsize=9)
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def sidebar() -> dict:
    cfg: dict = {}
    with st.sidebar:
        st.header("Dữ liệu")
        cfg["source"] = st.radio("Nguồn dữ liệu", ["Bộ dữ liệu mẫu", "Nhập tọa độ CSV"])
        if cfg["source"] == "Bộ dữ liệu mẫu":
            cfg["sample"] = st.selectbox("Bộ dữ liệu mẫu", SAMPLES)
            fixed = cfg["sample"] == SAMPLES[0]
            cfg["n"] = int(st.number_input("Số thành phố", 3, 500, 10, disabled=fixed))
            cfg["data_seed"] = int(st.number_input("Seed tạo dữ liệu", 0, 2**31 - 1, 42, disabled=fixed))
        else:
            cfg["csv_text"] = st.text_area("Tọa độ CSV (mỗi dòng x,y)", "x,y\n0,0\n1,0\n1,1\n0,1", height=140)

        st.header("Thuật toán")
        cfg["algorithm"] = st.selectbox("Thuật toán", list(ALGORITHMS))
        cfg["time_limit"] = float(st.number_input("Giới hạn thời gian (giây)", 0.1, 3600.0, 10.0, 0.5))
        if cfg["algorithm"].startswith("Crow"):
            cfg["population_size"] = int(st.number_input("Số con quạ", 2, 500, 30))
            cfg["max_iterations"] = int(st.number_input("Số vòng lặp tối đa", 1, 100_000, 500))
            cfg["awareness_probability"] = float(st.slider("Xác suất nhận biết AP", 0.0, 1.0, 0.1, 0.01))
            cfg["flight_length"] = float(st.number_input("Độ dài bay fl", 0.0, 10.0, 2.0, 0.1))
            cfg["seed"] = int(st.number_input("Seed CSA", 0, 2**31 - 1, 7))
        cfg["run"] = st.button("Chạy thuật toán", type="primary", width="stretch")
    return cfg


def run_algorithm(cfg: dict, points) -> dict:
    distances = euclidean_matrix(points)
    solve = load_solver(ALGORITHMS[cfg["algorithm"]])
    kwargs = {"start": 0, "time_limit": cfg["time_limit"]}
    if cfg["algorithm"].startswith("Crow"):
        kwargs.update({k: cfg[k] for k in ("population_size", "max_iterations",
                                           "awareness_probability", "flight_length", "seed")})

    job = BackgroundRun(solve, distances, **kwargs)
    box, bar = st.empty(), st.progress(0.0)
    while not job.done and job.elapsed < cfg["time_limit"] + GRACE_SECONDS:
        box.info(f"⏳ Đang chạy {cfg['algorithm']}... {job.elapsed:.1f} / {cfg['time_limit']:.1f} giây")
        bar.progress(min(job.elapsed / cfg["time_limit"], 1.0))
        time.sleep(0.1)
    box.empty()
    bar.empty()

    if not job.done:
        raise TimeoutError(f"quá {cfg['time_limit']:.1f} giây mà thuật toán chưa trả kết quả.")
    if job.error is not None:
        raise job.error
    if not isinstance(job.result, dict) or "route" not in job.result:
        raise RuntimeError("Hàm solve() cần trả về dict có khóa 'route'.")
    try:
        route = normalize_route(job.result["route"], len(points))
    except (TypeError, ValueError) as exc:
        raise RuntimeError(f"Chu trình không hợp lệ: {exc}.") from None
    if not is_valid_route(route, len(points)):
        raise RuntimeError("Chu trình không hợp lệ: thiếu, lặp thành phố hoặc không quay về điểm đầu.")

    timed_out = bool(job.result.get("timed_out", False))
    return {
        "algorithm": cfg["algorithm"],
        "points": list(points),
        "route": route,
        "distance": route_length(route, distances),
        "runtime_ms": float(job.result.get("runtime_ms", job.solve_ms)),
        "timed_out": timed_out,
        "status": job.result.get("status", "Hết giờ" if timed_out else "Hoàn tất"),
        "proven": job.result.get("optimality_proven", cfg["algorithm"] == "Backtrack" and not timed_out),
    }


def show_result(result: dict) -> None:
    m1, m2, m3 = st.columns(3)
    m1.metric(f"Tổng độ dài ({UNIT})", f"{result['distance']:.4f}")
    m2.metric("Thời gian giải", f"{result['runtime_ms']:.2f} ms")
    m3.metric("Trạng thái", str(result["status"]))
    if result["timed_out"]:
        st.warning("⏱️ Hết thời gian giới hạn: đây là nghiệm tốt nhất tìm được, chưa chắc tối ưu.")
    st.write("**Thuật toán:**", result["algorithm"])
    st.write("**Đã chứng minh tối ưu:**", "Có" if result["proven"] else "Chưa")
    st.write("**Chu trình:**", " → ".join(map(str, result["route"])))
    draw_route(result["points"], result["route"], title=f"Chu trình tìm được – {result['algorithm']}")


def main() -> None:
    st.set_page_config(page_title="TSP | Backtrack và CSA", page_icon="🗺️", layout="wide")
    st.title("Minh họa bài toán người du lịch (TSP)")
    st.caption("Khoảng cách Euclid; xuất phát và quay về thành phố 0.")

    cfg = sidebar()
    left, right = st.columns([1.1, 1])

    with left:
        st.subheader("Dữ liệu đầu vào")
        try:
            if cfg["source"] == "Bộ dữ liệu mẫu":
                points = make_sample(cfg["sample"], cfg["n"], cfg["data_seed"])
            else:
                points = parse_points(cfg["csv_text"])
        except ValueError as exc:
            points = []
            st.error(f"Dữ liệu không hợp lệ: {exc}")
        if points:
            st.success(f"Đã nạp {len(points)} thành phố.")
            st.dataframe({"Thành phố": range(len(points)),
                          f"x ({UNIT})": [p[0] for p in points],
                          f"y ({UNIT})": [p[1] for p in points]},
                         hide_index=True, width="stretch", height=min(35 * len(points) + 38, 300))
            draw_route(points)

    with right:
        st.subheader("Kết quả")
        if points and cfg["algorithm"] == "Backtrack" and len(points) > 12:
            st.warning(f"Backtrack có độ phức tạp O(n!), với n = {len(points)} có thể hết giờ.")

        if cfg["run"]:
            st.session_state.pop("tsp_result", None)
            if not points:
                st.warning("Hãy sửa dữ liệu đầu vào trước khi chạy.")
            else:
                try:
                    st.session_state["tsp_result"] = run_algorithm(cfg, points)
                except TimeoutError as exc:
                    st.error(f"⏱️ Hết giờ: {exc}")
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Không chạy được: {exc}")

        result = st.session_state.get("tsp_result")
        if result and result["points"] != list(points):
            st.info("Dữ liệu đã thay đổi, hãy nhấn **Chạy thuật toán** lại.")
        elif result:
            show_result(result)
        elif not cfg["run"]:
            st.info("Chọn dữ liệu và tham số, sau đó nhấn **Chạy thuật toán**.")


if __name__ == "__main__":
    main()
