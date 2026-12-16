"""Thống kê chất lượng nghiệm theo từng bộ dữ liệu, không gộp các lần chạy khác."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"


def results_dir():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=RESULTS)
    return parser.parse_args().results_dir


def optimal_lengths(df):
    if "optimality_proven" not in df:
        raise ValueError("Thiếu optimality_proven. Chạy lại benchmark để xác minh mốc tối ưu.")
    refs = df[(df.algorithm == "Backtracking") & df.valid.eq(True)
              & df.timeout.eq(False) & df.status.eq("completed")
              & df.optimality_proven.eq(True)
              & np.isfinite(df.tour_length) & (df.tour_length > 0)]
    if not refs.dataset_id.is_unique:
        raise ValueError("Có nhiều mốc tối ưu cho cùng một bộ dữ liệu.")
    return refs.set_index("dataset_id").tour_length.to_dict()


def score_runs(df, refs):
    """Chỉ dùng nghiệm hợp lệ. Timeout còn nghiệm vẫn được đánh giá."""
    runs = df[df.algorithm == "CSA"].copy()
    valid = (runs.valid.eq(True) & runs.status.isin(["completed", "timeout"])
             & np.isfinite(runs.tour_length) & (runs.tour_length >= 0))
    runs["length"] = runs.tour_length.where(valid)
    runs["ms"] = runs.runtime_ms.where(valid & np.isfinite(runs.runtime_ms)
                                        & (runs.runtime_ms >= 0))
    base = runs.dataset_id.map(refs).astype(float)
    base = base.where((base > 0) & np.isfinite(base))
    close = np.isclose(runs.length, base, atol=1e-9, rtol=1e-9)
    runs["gap"] = (100 * (runs.length - base) / base).mask(close, 0.0)
    if (runs.gap < 0).any():
        raise ValueError("Nghiệm ngắn hơn mốc tối ưu. Kiểm tra dữ liệu và mốc tham chiếu.")
    return runs


def statistics(g):
    evaluated = g.gap.count()
    hits = int(g.gap.eq(0).sum())
    return dict(total_runs=len(g), valid_runs=g.length.count(), evaluated_runs=evaluated,
                timeout_count=g.timeout.sum(), optimal_count=hits,
                optimal_rate_percent=100 * hits / evaluated if evaluated else np.nan,
                best_gap_percent=g.gap.min(), mean_gap_percent=g.gap.mean(),
                std_gap_percent=g.gap.std(), csa_runtime_mean_ms=g.ms.mean(),
                csa_runtime_std_ms=g.ms.std())


def summarize(df):
    refs = optimal_lengths(df)
    runs = score_runs(df, refs)
    if runs.duplicated(["dataset_id", "seed"]).any():
        raise ValueError("Trùng seed trong cùng bộ dữ liệu.")
    bt = df[df.algorithm == "Backtracking"].set_index("dataset_id")
    if not bt.index.is_unique:
        raise ValueError("Mỗi bộ chỉ được có một lượt Backtracking.")
    rows = []
    for name, g in runs.groupby("dataset_id"):
        b = bt.loc[name] if name in bt.index else None
        rows.append(dict(dataset_id=name, number_of_cities=g.number_of_cities.iloc[0],
                         distribution=g.distribution.iloc[0],
                         backtrack_length=refs.get(name),
                         backtrack_runtime_ms=b.runtime_ms if b is not None and b.valid else None,
                         backtrack_status=b.status if b is not None else "missing",
                         csa_best=g.length.min(), csa_mean=g.length.mean(), csa_std=g.length.std(),
                         **statistics(g)))
    if not rows:
        raise ValueError("Không có lượt CSA.")
    return pd.DataFrame(rows).sort_values(["number_of_cities", "distribution"])


def export(table, path):
    table.to_csv(path, index=False, encoding="utf-8-sig", float_format="%.12g")
    print(path.name, len(table))


def main():
    root = results_dir()
    summary = summarize(pd.read_csv(root / "benchmark_results.csv"))
    export(summary, root / "summary_results.csv")
    print("Optimal:", summary.optimal_count.sum(), "/", summary.evaluated_runs.sum())


if __name__ == "__main__":
    main()
