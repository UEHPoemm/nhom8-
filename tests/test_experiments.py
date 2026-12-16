import json

import pandas as pd
import pytest

from experiments import benchmark as bench
from experiments.plot_convergence import average_gap, optimal_lengths


def test_default_benchmark(tmp_path):
    bench.main(["--output-dir", str(tmp_path)])
    rows = pd.read_csv(tmp_path / "benchmark_results.csv")
    assert len(rows) == 88 and rows.valid.all()
    assert rows[rows.algorithm == "Backtracking"].optimality_proven.all()
    assert not rows[rows.algorithm == "CSA"].optimality_proven.any()
    for route in rows.route.map(json.loads):
        assert route[0] == route[-1] == 0


@pytest.mark.parametrize("mode, count, first", [("parameters", 12, 0), ("validation", 2, 10)])
def test_parameter_modes(monkeypatch, tmp_path, mode, count, first):
    monkeypatch.setattr(bench, "run_one", lambda *args: {
        "valid": True, "timeout": False, "seed": args[3]})
    bench.main(["--mode", mode, "--output-dir", str(tmp_path)])
    info = json.loads(next(tmp_path.glob("*.json")).read_text(encoding="utf8"))
    rows = pd.read_csv(next(tmp_path.glob("*.csv")))
    assert len(rows) == info["total_runs"] == 80 * count
    assert info["backtrack_runs_per_dataset"] == 0
    assert info["csa_runs_per_dataset"] == count * 10
    assert sorted(rows.seed.unique()) == info["csa_seeds"] == list(range(first, first + 10))
    assert info["unique_configurations"] == (9 if count == 12 else 2)


def test_gap_rejects_bad_references():
    ref = dict(algorithm="Backtracking", valid=True, timeout=False, status="completed",
               optimality_proven=True, tour_length=10, dataset_id="a")
    bad = [dict(timeout=True, status="timeout"), dict(optimality_proven=False),
           dict(valid=False), dict(tour_length=0), dict(status="error")]
    df = pd.DataFrame([ref] + [{**ref, **fields} for fields in bad])
    assert optimal_lengths(df) == {"a": 10}


def test_short_history_uses_common_iterations():
    gaps = average_gap([[15, 12, 10], [13, 11]], 10)
    assert gaps.tolist() == pytest.approx([40, 15])
