import unittest
import random
import math
import sys

from pathlib import Path
from itertools import permutations

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from algorithms.backtrack import backtrack_tsp, solve


def euclid_matrix(points):
    """Create distance matrix from city coordinates."""
    return [
        [math.dist(p, q) for q in points]
        for p in points
    ]


def tour_length(dist, tour):
    """Calculate the closed tour length."""
    n = len(tour)

    return sum(
        dist[tour[i]][tour[(i + 1) % n]]
        for i in range(n)
    )


def is_valid_tour(tour, n, start=0):
    """Check whether every city is visited exactly once."""
    return (
        len(tour) == n
        and sorted(tour) == list(range(n))
        and tour[0] == start
    )


def brute_force(dist, start=0):
    """Find optimal solution by checking all permutations."""
    n = len(dist)
    cities = [i for i in range(n) if i != start]

    best = float("inf")

    for p in permutations(cities):
        tour = [start] + list(p)
        best = min(best, tour_length(dist, tour))

    return best


class TestBacktrack(unittest.TestCase):

    def test_four_city_example(self):
        dist = [
            [0, 10, 15, 20],
            [10, 0, 35, 25],
            [15, 35, 0, 30],
            [20, 25, 30, 0]
        ]

        result = backtrack_tsp(dist)

        self.assertAlmostEqual(result["length"], 80.0)
        self.assertTrue(is_valid_tour(result["tour"], 4))

    def test_square_optimal_is_4(self):
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist)

        self.assertAlmostEqual(result["length"], 4.0)
        self.assertTrue(is_valid_tour(result["tour"], 4))

    def test_rectangle_optimal_is_6(self):
        points = [(0, 0), (2, 0), (2, 1), (0, 1)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist)

        self.assertAlmostEqual(result["length"], 6.0)
        self.assertTrue(is_valid_tour(result["tour"], 4))

    def test_triangle_3_4_5(self):
        points = [(0, 0), (3, 0), (0, 4)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist)

        self.assertAlmostEqual(result["length"], 12.0)
        self.assertTrue(is_valid_tour(result["tour"], 3))

    def test_matches_brute_force(self):
        rng = random.Random(11)

        points = [
            (rng.random() * 100, rng.random() * 100)
            for _ in range(7)
        ]

        dist = euclid_matrix(points)

        result = backtrack_tsp(dist)
        optimal = brute_force(dist)

        self.assertAlmostEqual(result["length"], optimal)

    def test_recomputed_distance(self):
        points = [(0, 0), (3, 0), (4, 4), (0, 5)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist)

        calculated = tour_length(dist, result["tour"])

        self.assertAlmostEqual(
            calculated,
            result["length"]
        )

    def test_start_city_other_than_zero(self):
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist, start=2)

        self.assertTrue(
            is_valid_tour(result["tour"], 4, 2)
        )

        self.assertAlmostEqual(result["length"], 4.0)

    def test_optimality_proven(self):
        dist = [
            [0, 10, 15, 20],
            [10, 0, 35, 25],
            [15, 35, 0, 30],
            [20, 25, 30, 0]
        ]

        result = backtrack_tsp(dist)

        self.assertTrue(result["optimality_proven"])
        self.assertAlmostEqual(result["length"], 80.0)

    def test_trace_recorded(self):
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist, trace=True)

        events = [
            step["event"] for step in result["trace"]
        ]

        self.assertIn("choose", events)
        self.assertIn("complete", events)
        self.assertIn("backtrack", events)

    def test_trace_disabled(self):
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        dist = euclid_matrix(points)

        result = backtrack_tsp(dist, trace=False)

        self.assertEqual(result["trace"], [])

    def test_tiny_instances(self):
        result1 = backtrack_tsp([[0]])

        self.assertEqual(result1["tour"], [0])
        self.assertEqual(result1["length"], 0.0)

        result2 = backtrack_tsp([
            [0, 5],
            [5, 0]
        ])

        self.assertEqual(result2["tour"], [0, 1])
        self.assertAlmostEqual(result2["length"], 10.0)


class TestInvalidInput(unittest.TestCase):
    def test_project_solver_rejects_asymmetric_matrix_and_nonzero_diagonal(self):
        bad_matrices = ([[0, 1], [2, 0]], [[1, 2], [2, 0]])
        for matrix in bad_matrices:
            with self.subTest(matrix=matrix), self.assertRaises(ValueError):
                solve(matrix)


    def test_bad_matrices(self):
        bad_matrices = [
            [],
            [[0, 1], [1]],
            [[0, -1], [-1, 0]],
            [[0, "a"], ["a", 0]],
            [[0, float("nan")], [1, 0]],
            [[0, float("inf")], [1, 0]],
            "abc",
            None
        ]

        for dist in bad_matrices:
            with self.subTest(dist=dist):
                with self.assertRaises(ValueError):
                    backtrack_tsp(dist)

    def test_invalid_start(self):
        dist = [[0, 5], [5, 0]]

        with self.assertRaises(ValueError):
            backtrack_tsp(dist, start=9)


if __name__ == "__main__":
    unittest.main()
