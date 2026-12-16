import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from experiments.analyze_gap import last_improvement, verify_route
from experiments.analyze_parameters import check_design
from experiments.analyze_results import summarize


def benchmark(lengths):
    base = dict(dataset_id="sample", distribution="random", number_of_cities=4,
                algorithm="Backtracking", status="completed", valid=True, timeout=False,
                runtime_ms=1, optimality_proven=True, tour_length=10.)
    return pd.DataFrame([base] + [dict(base, algorithm="CSA", seed=i, optimality_proven=False,
                                       tour_length=length) for i, length in enumerate(lengths)])


def test_sample_statistics():
    row = summarize(benchmark([10, 20, 30])).iloc[0]
    assert (row.csa_best, row.csa_mean, row.csa_std) == (10, 20, 10)
    assert row.best_gap_percent == 0
    assert row.mean_gap_percent == pytest.approx(100)
    assert row.optimal_rate_percent == pytest.approx(100/3)


def test_rounding_and_rate():
    row = summarize(benchmark([10 + 1e-10] * 8 + [11, 12])).iloc[0]
    assert row.optimal_rate_percent == 80
    assert row.mean_gap_percent == pytest.approx(3)


@pytest.mark.parametrize("column, value", [
    ("timeout", True), ("valid", False), ("tour_length", 0), ("optimality_proven", False),
    ("status", "error")])
def test_unknown_optimum(column, value):
    data = benchmark([11])
    data.loc[0, column] = value
    row = summarize(data).iloc[0]
    assert row.valid_runs == 1 and row.evaluated_runs == 0
    assert np.isnan(row.mean_gap_percent) and np.isnan(row.optimal_rate_percent)


def test_timeout_with_route_and_invalid_run():
    data = benchmark([10, 11, 12])
    data.loc[1, "valid"] = False
    data.loc[2, ["timeout", "status"]] = [True, "timeout"]
    row = summarize(data).iloc[0]
    assert (row.timeout_count, row.valid_runs, row.evaluated_runs) == (1, 2, 2)
    assert row.mean_gap_percent == pytest.approx(15)


def test_no_valid_runs():
    data = benchmark([11])
    data.loc[1, "valid"] = False
    row = summarize(data).iloc[0]
    assert row.valid_runs == 0 and np.isnan(row.csa_mean)
    assert np.isnan(row.optimal_rate_percent)


def test_duplicate_seed_and_invalid_optimum():
    with pytest.raises(ValueError):
        summarize(benchmark([9]))
    data = benchmark([11, 12])
    data.loc[2, "seed"] = 0
    with pytest.raises(ValueError):
        summarize(data)


def test_edge_cost_includes_return():
    matrix = [[0, 3, 4], [3, 0, 5], [4, 5, 0]]
    row = SimpleNamespace(route=json.dumps([0, 1, 2, 0]), tour_length=12)
    _, cost, edges = verify_route(row, matrix)
    assert cost == 12 and [e["distance"] for e in edges] == [3, 5, 4]
    row.tour_length = 8
    with pytest.raises(ValueError):
        verify_route(row, matrix)


def test_history():
    assert last_improvement([12, 11, 10, 10], 10) == 2
    assert last_improvement([10, 10], 10) == 0
    with pytest.raises(ValueError):
        last_improvement([12, 10, 11], 11)


def test_validation_seed_overlap():
    survey = pd.DataFrame({"seed": [1, 2]})
    with pytest.raises(ValueError, match="Seed"):
        check_design(survey, pd.DataFrame({"seed": [2, 3]}))
