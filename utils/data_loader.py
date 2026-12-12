
import json
import math
from pathlib import Path

from utils.distance import build_distance_matrix, validate_dataset_coordinates
from utils.validation import validate_distance_matrix


def load_datasets(file_path="data/datasets.json"):
    """
    Doc danh sach bo du lieu TSP tu file JSON.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Khong tim thay file du lieu: {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            datasets = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            "File JSON khong dung dinh dang."
        ) from error

    if not isinstance(datasets, list):
        raise ValueError(
            "Du lieu TSP phai la mot danh sach."
        )

    for dataset in datasets:

        if not isinstance(dataset, dict):
            raise ValueError(
                "Moi bo du lieu phai la mot dictionary."
            )

        required_fields = [
            "name",
            "type",
            "number_of_cities",
            "seed",
            "description",
            "coordinates",
            "distance_matrix"
        ]

        for field in required_fields:
            if field not in dataset:
                raise ValueError(
                    f"Bo du lieu bi thieu truong: {field}"
                )

        number_of_cities = dataset["number_of_cities"]
        coordinates = dataset["coordinates"]
        matrix = dataset["distance_matrix"]

        if (
            isinstance(number_of_cities, bool)
            or not isinstance(number_of_cities, int)
        ):
            raise ValueError("So thanh pho khong hop le.")

        if not isinstance(coordinates, list):
            raise ValueError(
                "Toa do phai la mot danh sach."
            )

        if len(coordinates) != number_of_cities:
            raise ValueError(
                "So luong toa do khong khop voi so thanh pho."
            )

        validate_dataset_coordinates(coordinates)
        validate_distance_matrix(matrix)

        if len(matrix) != number_of_cities:
            raise ValueError(
                "Kich thuoc ma tran khong khop voi so thanh pho."
            )

        expected = build_distance_matrix(coordinates)
        if any(
            not math.isclose(actual, euclidean, rel_tol=1e-12, abs_tol=1e-12)
            for row, expected_row in zip(matrix, expected)
            for actual, euclidean in zip(row, expected_row)
        ):
            raise ValueError("Ma trận khoảng cách Euclid không khớp với tọa độ.")

    return datasets


def get_dataset_by_name(name, file_path="data/datasets.json"):
    """
    Tim mot bo du lieu TSP theo ten.
    """

    datasets = load_datasets(file_path)

    for dataset in datasets:
        if dataset["name"] == name:
            return dataset

    raise ValueError(
        f"Khong tim thay bo du lieu: {name}"
    )
