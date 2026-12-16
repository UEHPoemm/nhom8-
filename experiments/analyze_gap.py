"""Kiểm chứng đường đi trên random_10 và so sánh hai seed CSA."""
import json
import math

import pandas as pd

# VS Code chạy trực tiếp file nên Python chỉ thêm thư mục experiments vào sys.path.
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.analyze_results import RESULTS, export, optimal_lengths, results_dir
from experiments.plot_comparison import figure, save, ORANGE, TEAL, INK
from utils.data_loader import load_datasets
from utils.validation import calculate_tour_cost


def verify_route(row, matrix):
    route = json.loads(row.route)
    total = calculate_tour_cost(route, matrix)
    if not math.isclose(total, row.tour_length, abs_tol=1e-9):
        raise ValueError("Tổng chi phí cạnh không khớp CSV.")
    edges = [dict(step=i, origin=u, destination=v, distance=matrix[u][v])
             for i, (u, v) in enumerate(zip(route, route[1:]), 1)]
    return route, total, edges


def last_improvement(history, distance):
    if not history or not math.isclose(history[-1], distance, abs_tol=1e-9):
        raise ValueError("Lịch sử không khớp độ dài cuối.")
    if any(a < b for a, b in zip(history, history[1:])):
        raise ValueError("Độ dài tốt nhất không được tăng.")
    return history.index(history[-1])


def analyze_case(df, dataset, seeds=(7, 8)):
    name = dataset["name"]
    selected = df[(df.dataset_id == name) & df.valid.eq(True)]
    optimum = optimal_lengths(selected).get(name)
    if optimum is None:
        raise ValueError("Thiếu mốc tối ưu hợp lệ.")
    rows, edges = [], []
    for seed in (None, *seeds):
        group = (selected[selected.algorithm == "Backtracking"] if seed is None else
                 selected[(selected.algorithm == "CSA") & (selected.seed == seed)])
        if len(group) != 1:
            raise ValueError(f"Cần đúng một chu trình cho {name}, seed={seed}.")
        row = group.iloc[0]
        route, total, steps = verify_route(row, dataset["distance_matrix"])
        key = dict(dataset_id=name, algorithm=row.algorithm, seed=seed)
        edges.extend({**key, **step} for step in steps)
        last = idle = None
        if seed is not None:
            history = json.loads(row.history)
            # CSA giữ cả cải thiện cuối nếu hết giờ giữa vòng đánh giá.
            partial = (row.status == "timeout" and len(history) == row.iterations + 2
                       and history[-1] < history[-2])
            if len(history) != row.iterations + 1 and not partial:
                raise ValueError("Số vòng không khớp lịch sử.")
            last = last_improvement(history, total)
            idle = len(history) - 1 - last
        rows.append(dict(**key, route=json.dumps(route), reported_length=row.tour_length,
                         verified_length=total, gap_percent=100*(total-optimum)/optimum,
                         status=row.status, last_improvement=last, stagnant_iterations=idle))
    return pd.DataFrame(rows), pd.DataFrame(edges)


def plot_routes(table, points, path):
    fig, axes = figure("Cùng 10 thành phố, ba chu trình hợp lệ", len(table))
    for ax, row in zip(axes, table.itertuples()):
        x, y = zip(*(points[i] for i in json.loads(row.route)))
        color = TEAL if row.algorithm == "Backtracking" else ORANGE
        label = "Backtracking" if row.algorithm == "Backtracking" else f"CSA · seed {int(row.seed)}"
        ax.plot(x, y, color=color, lw=2)
        for i, (u, v) in enumerate(points):
            ax.text(u, v, str(i), ha="center", va="center", color="white", fontsize=9,
                    bbox=dict(boxstyle="circle,pad=.3", fc=INK if i else TEAL, ec="white"))
        ax.set_title(f"{label}\nL = {row.verified_length:.2f}   ·   Gap = {row.gap_percent:.2f}%")
        ax.set_aspect("equal")
        ax.margins(.11)
        ax.axis("off")
    save(fig, path)


def main():
    root = results_dir()
    datasets = load_datasets(RESULTS.parent / "data" / "datasets.json")
    dataset = next(d for d in datasets if d["name"] == "random_10")
    cases, edges = analyze_case(pd.read_csv(root / "benchmark_results.csv"), dataset)
    export(cases, root / "gap_case_summary.csv")
    export(edges, root / "edge_cost_comparison.csv")
    plot_routes(cases, dataset["coordinates"], root / "route_comparison.png")


if __name__ == "__main__":
    main()
