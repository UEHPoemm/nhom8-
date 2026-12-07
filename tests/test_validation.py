
import unittest

from utils.distance import build_distance_matrix
from utils.validation import (
    validate_distance_matrix,
    validate_tour,
    calculate_tour_cost
)


class TestTSPValidation(unittest.TestCase):

    def test_valid_distance_matrix(self):
        matrix = [
            [0, 1, 2],
            [1, 0, 3],
            [2, 3, 0]
        ]

        self.assertTrue(validate_distance_matrix(matrix))

    def test_invalid_matrix_size(self):
        matrix = [
            [0, 1],
            [1, 0, 2]
        ]

        with self.assertRaises(ValueError):
            validate_distance_matrix(matrix)

    def test_negative_distance(self):
        matrix = [
            [0, -1],
            [-1, 0]
        ]

        with self.assertRaises(ValueError):
            validate_distance_matrix(matrix)

    def test_asymmetric_matrix(self):
        matrix = [
            [0, 2],
            [3, 0]
        ]

        with self.assertRaises(ValueError):
            validate_distance_matrix(matrix)

    def test_valid_tour(self):
        tour = [0, 1, 2, 3, 0]

        self.assertTrue(validate_tour(tour, 4))

    def test_duplicate_city(self):
        tour = [0, 1, 2, 2, 0]

        with self.assertRaises(ValueError):
            validate_tour(tour, 4)

    def test_missing_city(self):
        tour = [0, 1, 2, 0]

        with self.assertRaises(ValueError):
            validate_tour(tour, 4)

    def test_not_return_to_start(self):
        tour = [0, 1, 2, 3, 1]

        with self.assertRaises(ValueError):
            validate_tour(tour, 4)

    def test_square_tour_cost(self):
        # Hinh vuong canh 1
        coordinates = [
            (0, 0),
            (1, 0),
            (1, 1),
            (0, 1)
        ]

        matrix = build_distance_matrix(coordinates)

        tour = [0, 1, 2, 3, 0]

        cost = calculate_tour_cost(tour, matrix)

        self.assertAlmostEqual(cost, 4.0)

    def test_independent_manual_calculation(self):
        # Hinh chu nhat: chieu dai 3, chieu rong 4
        coordinates = [
            (0, 0),  # A
            (3, 0),  # B
            (3, 4),  # C
            (0, 4)   # D
        ]

        matrix = build_distance_matrix(coordinates)

        tour = [0, 1, 2, 3, 0]

        # Tinh bang tay: 3 + 4 + 3 + 4 = 14
        expected_cost = 14.0

        actual_cost = calculate_tour_cost(tour, matrix)

        self.assertAlmostEqual(actual_cost, expected_cost)

    def test_invalid_tour_cost(self):
        matrix = [
            [0, 1, 2],
            [1, 0, 3],
            [2, 3, 0]
        ]

        tour = [0, 1, 1, 0]

        with self.assertRaises(ValueError):
            calculate_tour_cost(tour, matrix)


if __name__ == "__main__":
    unittest.main()
