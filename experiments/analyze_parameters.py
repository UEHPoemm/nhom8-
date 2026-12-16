"""Khảo sát từng tham số CSA và kiểm tra hai cấu hình trên seed mới."""
import pandas as pd

# VS Code chạy trực tiếp file nên Python chỉ thêm thư mục experiments vào sys.path.
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.analyze_results import export, optimal_lengths, results_dir, score_runs, statistics
from experiments.plot_comparison import figure, save, TEAL

LABELS = {"population_size": "Số quạ", "max_iterations": "Số vòng lặp",
          "awareness_probability": "Xác suất nhận biết (AP)", "flight_length": "Độ dài bay"}


def check_design(survey, validation):
    if set(survey.seed) & set(validation.seed):
        raise ValueError("Seed kiểm định trùng khảo sát. Chạy lại --mode validation.")
    if set(validation.configuration) != {"baseline", "proposed"}:
        raise ValueError("Thiếu cấu hình kiểm định.")
    pairs = ["dataset_id", "seed"]
    if validation.duplicated(["configuration", *pairs]).any() or (
            validation.groupby(pairs).size() != 2).any():
        raise ValueError("Hai cấu hình phải dùng cùng cặp dữ liệu và seed.")
    if survey.duplicated(["experiment_factor", "experiment_value", *pairs]).any():
        raise ValueError("Lặp lượt trong cùng mức khảo sát.")


def summarize_parameters(survey, validation, refs):
    check_design(survey, validation)
    rows = []
    for (factor, value), g in score_runs(survey, refs).groupby(["experiment_factor", "experiment_value"]):
        rows.append(dict(experiment_factor=factor, experiment_value=value, **statistics(g)))
    checks = [dict(configuration=name, **statistics(g))
              for name, g in score_runs(validation, refs).groupby("configuration")]
    return pd.DataFrame(rows), pd.DataFrame(checks)


def plot_effects(table, root):
    fig, axes = figure("Ảnh hưởng của từng tham số CSA đến Gap trung bình", 2, 2)
    for ax, (factor, title) in zip(axes, LABELS.items()):
        g = table[table.experiment_factor == factor].sort_values("experiment_value")
        bars = ax.bar([f"{v:g}" for v in g.experiment_value], g.mean_gap_percent, color=TEAL, width=.55)
        ax.bar_label(bars, fmt="%.3f", padding=4)
        ax.set(title=title, ylabel="Gap (%)", ylim=(0, max(1, table.mean_gap_percent.max()*1.25)))
    save(fig, root / "parameter_effects.png")


def main():
    root = results_dir()
    refs = optimal_lengths(pd.read_csv(root / "benchmark_results.csv"))
    survey, validation = summarize_parameters(
        pd.read_csv(root / "parameter_experiment_results.csv"),
        pd.read_csv(root / "parameter_validation_results.csv"), refs)
    export(survey, root / "parameter_summary.csv")
    export(validation, root / "parameter_validation_summary.csv")
    plot_effects(survey, root)


if __name__ == "__main__":
    main()
