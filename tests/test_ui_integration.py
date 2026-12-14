import math
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ui.app import ALGORITHMS, load_solver, validate_solver_result
from utils.distance import build_distance_matrix


POINTS = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]


@pytest.mark.parametrize("algorithm_name", list(ALGORITHMS))
def test_both_solvers_accept_same_input_and_match_recalculated_distance(algorithm_name):
    distance_matrix = build_distance_matrix(POINTS)
    solve = load_solver(ALGORITHMS[algorithm_name])
    kwargs = {"start": 0, "time_limit": 5}
    if algorithm_name.startswith("Crow"):
        kwargs.update(
            population_size=8,
            max_iterations=20,
            awareness_probability=0.1,
            flight_length=2.0,
            seed=42,
        )

    raw_result = solve(distance_matrix, **kwargs)
    result = validate_solver_result(raw_result, distance_matrix)

    assert result["route"][0] == result["route"][-1] == 0
    assert set(result["route"][:-1]) == set(range(len(POINTS)))
    assert math.isclose(result["distance"], 4.0, rel_tol=1e-9, abs_tol=1e-9)


def test_integration_rejects_solver_distance_that_disagrees_with_matrix():
    distance_matrix = build_distance_matrix(POINTS)
    solve = load_solver(ALGORITHMS["Backtrack"])
    result = solve(distance_matrix, start=0, time_limit=5)
    result["distance"] += 1

    with pytest.raises(RuntimeError, match="không khớp"):
        validate_solver_result(result, distance_matrix)


def test_demo_hides_result_after_algorithm_or_parameter_change():
    app_path = Path(__file__).resolve().parents[1] / "ui" / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=20).run()
    app.button[0].click().run()
    assert app.metric[0].value == "4.0000"

    algorithm = next(widget for widget in app.selectbox if widget.label == "Thuật toán")
    algorithm.set_value("Crow Search Algorithm (CSA)").run()
    assert not app.exception
    assert not app.metric

    app.button[0].click().run()
    assert app.metric[0].value == "4.0000"

    iterations = next(widget for widget in app.number_input if widget.label == "Số vòng lặp tối đa")
    iterations.set_value(20).run()
    assert not app.exception
    assert not app.metric

    app.button[0].click().run()
    assert app.metric[0].value == "4.0000"
