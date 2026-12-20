"""Biểu đồ so sánh hai thuật toán trên cùng lượt benchmark."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# VS Code chạy trực tiếp file nên Python chỉ thêm thư mục experiments vào sys.path.
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.analyze_results import optimal_lengths, results_dir, score_runs, summarize

TEAL, ORANGE, INK = "#00766B", "#C35525", "#18374B"


def figure(title, cols=1, rows=1):
    fig, axes = plt.subplots(rows, cols, figsize=(11, 4.9 if rows == 1 else 8),
                             layout="constrained", squeeze=False)
    fig.suptitle(title, fontsize=16, weight="bold", color=INK)
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
    return fig, list(axes.flat)


def save(fig, path):
    fig.savefig(path, dpi=180)
    plt.close(fig)
    print("Saved:", path.name)


def plot_runtime(summary, root):
    groups = list(summary.groupby("distribution"))
    fig, axes = figure("Thời gian giải theo số thành phố", len(groups))
    for ax, (name, g) in zip(axes, groups):
        x = g.number_of_cities
        ax.plot(x, g.backtrack_runtime_ms, "o-", color=TEAL, label="Backtracking (1 lượt)")
        ax.plot(x, g.csa_runtime_mean_ms, "s-", color=ORANGE, label="CSA (trung bình)")
        ax.set(title={"random": "Ngẫu nhiên", "clustered": "Theo cụm"}.get(name, name),
               xlabel="Số thành phố", ylabel="Thời gian (ms, thang log)", xticks=x, yscale="log")
        ax.legend(frameon=False)
    save(fig, root / "runtime_comparison.png")


def plot_metric(summary, column, title, ylabel, path):
    fig, (ax,) = figure(title)
    for name, color in [("random", TEAL), ("clustered", ORANGE)]:
        g = summary[summary.distribution == name]
        # Đặt cột theo thứ tự chung để hai phân bố cùng kích thước nằm cạnh nhau.
        positions = np.flatnonzero(summary.distribution == name)
        bars = ax.bar(positions, g[column], color=color, width=.7)
        ax.bar_label(bars, labels=[f"{v:.2f}%" if pd.notna(v) else "" for v in g[column]], padding=4)
    ax.set_xticks(range(len(summary)), summary.dataset_id, rotation=15)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, max(1, summary[column].max() * 1.18))
    save(fig, path)


def plot_stability(summary, runs, root):
    fig, (ax,) = figure("Độ lệch của từng lượt CSA so với nghiệm tối ưu")
    groups = [runs.loc[runs.dataset_id == name, "gap"].dropna() for name in summary.dataset_id]
    ax.boxplot(groups, showfliers=False, patch_artist=True, boxprops={"facecolor": "#B8E3DC"},
               medianprops={"color": INK})
    for i, values in enumerate(groups, 1):
        ax.scatter(i + np.linspace(-.15, .15, len(values)), values, color=ORANGE, s=18, zorder=3)
    ax.set_xticks(range(1, len(groups)+1), summary.dataset_id, rotation=15)
    ax.set_ylabel("Gap (%)")
    save(fig, root / "stability.png")


def main():
    root = results_dir()
    data = pd.read_csv(root / "benchmark_results.csv")
    summary = summarize(data)
    plot_runtime(summary, root)
    plot_metric(summary, "mean_gap_percent", "Độ lệch trung bình của CSA", "Gap (%)",
                root / "gap_comparison.png")
    plot_metric(summary, "optimal_rate_percent", "Tỷ lệ CSA đạt độ dài tối ưu", "Tỷ lệ (%)",
                root / "optimal_rate.png")
    plot_stability(summary, score_runs(data, optimal_lengths(data)), root)


if __name__ == "__main__":
    main()
