
import unittest
import json
import tempfile
from pathlib import Path

from utils.data_loader import load_datasets, get_dataset_by_name
from utils.data_generator import (
    generate_random_dataset,
    generate_clustered_dataset
)


class TestDataLoader(unittest.TestCase):

    def test_load_all_datasets(self):
        datasets = load_datasets()
        self.assertEqual(len(datasets), 8)

    def test_random_seed_reproducibility(self):
        data_1 = generate_random_dataset(10, 1004)
        data_2 = generate_random_dataset(10, 1004)
        self.assertEqual(data_1, data_2)

    def test_clustered_seed_reproducibility(self):
        data_1 = generate_clustered_dataset(10, 2004)
        data_2 = generate_clustered_dataset(10, 2004)
        self.assertEqual(data_1, data_2)

    def test_larger_datasets(self):
        from utils.distance import build_distance_matrix

        for n in [20, 50, 100]:
            coordinates = generate_random_dataset(n, 1234)
            matrix = build_distance_matrix(coordinates)

            self.assertEqual(len(coordinates), n)
            self.assertEqual(len(matrix), n)

            for row in matrix:
                self.assertEqual(len(row), n)

    def test_get_existing_dataset(self):
        dataset = get_dataset_by_name("random_4")
        self.assertEqual(dataset["number_of_cities"], 4)

    def test_get_non_existing_dataset(self):
        with self.assertRaises(ValueError):
            get_dataset_by_name("random_100")

    def test_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            load_datasets("data/not_found.json")

    def test_missing_field(self):
        invalid_data = [
            {
                "name": "random_4",
                "type": "random"
            }
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "invalid.json"

            with file_path.open("w", encoding="utf-8") as file:
                json.dump(invalid_data, file)

            with self.assertRaises(ValueError):
                load_datasets(file_path)

    def test_invalid_city_count(self):
        invalid_values = [0, 1, -5, 2.5, "abc", True]

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    generate_random_dataset(value, 1234)

    def test_invalid_random_seed(self):
        invalid_seeds = [1.5, "abc", None, True]

        for seed in invalid_seeds:
            with self.subTest(seed=seed):
                with self.assertRaises(ValueError):
                    generate_random_dataset(10, seed)

    def test_invalid_clustered_input(self):
        with self.assertRaises(ValueError):
            generate_clustered_dataset(0, 1234)

        with self.assertRaises(ValueError):
            generate_clustered_dataset(10, "abc")


if __name__ == "__main__":
    unittest.main()
