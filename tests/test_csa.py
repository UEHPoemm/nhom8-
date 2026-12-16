import itertools
import math
import random
import unittest
from unittest.mock import patch

from algorithms.csa import (crow_search_tsp, decode, euclid_matrix,
                            is_valid_tour, solve, tour_length, validate_matrix)


def brute_force(dist):
    n = len(dist)
    best = min(tour_length(dist, [0] + list(p)) for p in itertools.permutations(range(1, n)))
    return best


class TestDecode(unittest.TestCase):
    def test_decode_is_permutation_and_fixed_start(self):
        rng = random.Random(1)
        for n in (4, 7, 12):
            for start in (0, n - 1):
                keys = [rng.random() for _ in range(n - 1)]
                tour = decode(keys, start, n)
                self.assertTrue(is_valid_tour(tour, n, start))

    def test_decode_order(self):
        # n=4, start=0, điểm còn lại [1,2,3]; khóa nhỏ nhất đi trước
        self.assertEqual(decode([0.9, 0.1, 0.5], 0, 4), [0, 2, 3, 1])


class TestTourLength(unittest.TestCase):
    def test_closed_length_square(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        self.assertAlmostEqual(tour_length(d, [0, 1, 2, 3]), 4.0)
        self.assertAlmostEqual(tour_length(d, [0, 2, 1, 3]), 2 + 2 * math.sqrt(2))

    def test_hand_case_3_4_5_triangle(self):
        d = euclid_matrix([(0, 0), (3, 0), (0, 4)])
        self.assertAlmostEqual(tour_length(d, [0, 1, 2]), 12.0)


class TestCSA(unittest.TestCase):
    def test_square_optimal_is_4(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        res = crow_search_tsp(d, seed=0)
        self.assertAlmostEqual(res["length"], 4.0)
        self.assertTrue(is_valid_tour(res["tour"], 4, 0))

    def test_hand_case_rectangle_2x1(self):
        d = euclid_matrix([(0, 0), (2, 0), (2, 1), (0, 1)])
        self.assertAlmostEqual(crow_search_tsp(d, seed=3)["length"], 6.0)

    def test_length_recomputed_matches_reported(self):
        rng = random.Random(5)
        pts = [(rng.random() * 100, rng.random() * 100) for _ in range(12)]
        d = euclid_matrix(pts)
        res = crow_search_tsp(d, seed=7)
        self.assertTrue(is_valid_tour(res["tour"], 12, 0))
        self.assertAlmostEqual(tour_length(d, res["tour"]), res["length"], places=9)

    def test_same_seed_reproducible(self):
        rng = random.Random(9)
        d = euclid_matrix([(rng.random() * 50, rng.random() * 50) for _ in range(10)])
        a = crow_search_tsp(d, seed=123)
        b = crow_search_tsp(d, seed=123)
        self.assertEqual(a["tour"], b["tour"])
        self.assertEqual(a["history"], b["history"])

    def test_history_non_increasing(self):
        rng = random.Random(2)
        d = euclid_matrix([(rng.random() * 50, rng.random() * 50) for _ in range(10)])
        h = crow_search_tsp(d, seed=1)["history"]
        self.assertTrue(all(h[i + 1] <= h[i] + 1e-12 for i in range(len(h) - 1)))

    def test_close_to_optimum_on_n8(self):
        rng = random.Random(11)
        d = euclid_matrix([(rng.random() * 100, rng.random() * 100) for _ in range(8)])
        opt = brute_force(d)
        gaps = [100 * (crow_search_tsp(d, seed=s)["length"] - opt) / opt for s in range(10)]
        self.assertLess(sum(gaps) / len(gaps), 5.0)   # gap trung bình < 5%
        self.assertGreaterEqual(min(gaps), -1e-9)     # không thể tốt hơn tối ưu

    def test_start_city_other_than_zero(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 2)])
        res = crow_search_tsp(d, start=3, seed=4)
        self.assertTrue(is_valid_tour(res["tour"], 5, 3))

    def test_tiny_instances(self):
        self.assertEqual(crow_search_tsp([[0]])["tour"], [0])
        d2 = [[0, 5], [5, 0]]
        self.assertAlmostEqual(crow_search_tsp(d2)["length"], 10.0)
        d3 = euclid_matrix([(0, 0), (3, 0), (0, 4)])
        self.assertAlmostEqual(crow_search_tsp(d3)["length"], 12.0)

    def test_time_limit(self):
        rng = random.Random(0)
        d = euclid_matrix([(rng.random(), rng.random()) for _ in range(40)])
        res = crow_search_tsp(d, max_iter=10**9, time_limit=0.2, seed=1)
        self.assertTrue(res["timed_out"])
        self.assertEqual(res["stop_reason"], "time_limit")
        self.assertTrue(is_valid_tour(res["tour"], 40, 0))

    def test_patience_stops_early(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        res = crow_search_tsp(d, max_iter=1000, patience=20, seed=1)
        self.assertEqual(res["stop_reason"], "patience")
        self.assertLess(res["iterations"], 1000)

    def test_timeout_during_initialization_keeps_a_valid_tour(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        with patch("algorithms.csa.tour_length", wraps=tour_length) as cost:
            result = solve(d, time_limit=0, seed=7)
        self.assertEqual(cost.call_count, 1)
        self.assertEqual(result["status"], "timeout")
        self.assertEqual(result["iterations"], 0)
        self.assertTrue(is_valid_tour(result["route"][:-1], 4, 0))
        self.assertEqual(result["route"][-1], 0)

    def test_timeout_during_last_iteration(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        # Hai lần tính đầu là khởi tạo. Giả lập hết giờ ở quạ đầu hoặc cuối vòng.
        for cutoff, completed in [(3, 0), (4, 1)]:
            with self.subTest(cutoff=cutoff), patch("algorithms.csa.time") as clock:
                with patch("algorithms.csa.tour_length", wraps=tour_length) as cost:
                    clock.perf_counter.side_effect = lambda: float(cost.call_count >= cutoff)
                    result = crow_search_tsp(d, n_crows=2, max_iter=1, time_limit=1, seed=7)
                    self.assertEqual(cost.call_count, cutoff)
                self.assertTrue(result["timed_out"])
                self.assertEqual(result["stop_reason"], "time_limit")
                self.assertEqual(result["iterations"], completed)
                self.assertEqual(result["history"][-1], result["length"])
                self.assertEqual(result["length"], tour_length(d, result["tour"]))

    def test_trace_recorded(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        res = crow_search_tsp(d, n_crows=3, max_iter=2, seed=1, trace=True)
        self.assertEqual(res["trace"][0]["event"], "init")
        self.assertEqual(len(res["trace"]), 1 + 2 * 3)


class TestInvalidInput(unittest.TestCase):
    def test_solve_rejects_invalid_search_parameters(self):
        matrix = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        invalid = (
            {"flight_length": float("nan")},
            {"flight_length": float("inf")},
            {"flight_length": 10**400},
            {"max_iterations": 2.5},
            {"max_iterations": True},
            {"population_size": 2.5},
            {"awareness_probability": "0.5"},
        )
        for options in invalid:
            with self.subTest(options=options), self.assertRaises(ValueError):
                solve(matrix, **options)

    def test_bad_matrices(self):
        bad = [[], [[0, 1], [1]], [[0, "a"], [1, 0]], [[0, -1], [-1, 0]],
               [[0, float("nan")], [1, 0]], [[0, float("inf")], [1, 0]], "abc", None]
        for m in bad:
            with self.assertRaises(ValueError):
                validate_matrix(m)

    def test_bad_params(self):
        d = euclid_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        for kw in (dict(start=9), dict(n_crows=1), dict(ap=1.5), dict(fl=0), dict(max_iter=-1)):
            with self.assertRaises(ValueError):
                crow_search_tsp(d, **kw)


if __name__ == "__main__":
    unittest.main()
