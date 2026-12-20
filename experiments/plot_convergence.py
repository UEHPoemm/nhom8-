"""Vẽ hội tụ từ CSV của chế độ convergence."""
import argparse
import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

if __package__:
    from .analyze_results import RESULTS, optimal_lengths
else:
    from analyze_results import RESULTS, optimal_lengths

DEFAULT_DATASETS = ("random_8", "clustered_8", "random_10", "clustered_10")


def average_gap(histories, optimum):
    """Chỉ so sánh trên các vòng có dữ liệu của tất cả seed."""
    length = min(map(len, histories))
    values = np.array([h[:length] for h in histories], dtype=float)
    return (100 * (values - optimum) / optimum).mean(axis=0)


def plot_convergence(path, output, datasets=DEFAULT_DATASETS, focus="random_10"):
    df = pd.read_csv(path)
    if "optimality_proven" not in df:
        warnings.warn("CSV cũ: dùng quy ước Backtracking hoàn tất là tối ưu.")
        df["optimality_proven"] = df.algorithm.eq("Backtracking") & df.status.eq("completed")
    refs = optimal_lengths(df)
    csa = df[(df.algorithm == "CSA") & df.valid.eq(True)
             & df.status.isin(["completed", "timeout"])].copy()
    csa["h"] = csa.history.map(json.loads)
    fig, (gap, detail) = plt.subplots(1, 2, figsize=(8, 3.4), dpi=200)
    try:
        for name in datasets:
            group = csa[csa.dataset_id == name]
            if name not in refs or group.empty:
                warnings.warn(f"Bỏ qua Gap cho {name}: thiếu mốc tối ưu hoặc dữ liệu CSA.")
                continue
            gap.plot(average_gap(group.h.tolist(), refs[name]), label=f"{name} ({len(group)})")
        if not gap.lines:
            raise ValueError("Không có bộ dữ liệu đủ điều kiện tính Gap.")
        gap.set(xlabel="Vòng lặp", ylabel="Gap trung bình (%)", title="Gap trung bình (số lượt CSA)")
        gap.legend(frameon=False)
        group = csa[csa.dataset_id == focus]
        if group.empty:
            raise ValueError(f"Thiếu dữ liệu CSA cho {focus}.")
        for row in group.itertuples():
            highlight = row.seed in (7, 8)
            detail.plot(row.h, lw=1.5 if highlight else 0.8,
                        label=f"seed {int(row.seed)}" if highlight else None)
        if focus in refs:
            detail.axhline(refs[focus], ls="--", color="k", lw=0.8, label="Tối ưu")
        detail.set(xlabel="Vòng lặp", ylabel="Độ dài tốt nhất", title=f"{focus} theo từng seed")
        if detail.get_legend_handles_labels()[0]:
            detail.legend(frameon=False)
        fig.tight_layout()
        output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output)
    finally:
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=RESULTS / "benchmark_convergence_results.csv")
    parser.add_argument("--output", type=Path, default=RESULTS / "convergence.png")
    parser.add_argument("--datasets", nargs="+", default=DEFAULT_DATASETS)
    parser.add_argument("--focus", default="random_10")
    args = parser.parse_args()
    plot_convergence(args.input, args.output, args.datasets, args.focus)
    print("Saved:", args.output.name)


if __name__ == "__main__":
    main()
