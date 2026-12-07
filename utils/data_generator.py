
import random
import json
import math
from pathlib import Path

from utils.distance import build_distance_matrix


def validate_generator_input(number_of_cities, seed):
    """
    Kiem tra dau vao cua ham sinh du lieu.
    """

    if (
        isinstance(number_of_cities, bool)
        or not isinstance(number_of_cities, int)
        or number_of_cities < 2
    ):
        raise ValueError(
            "So thanh pho phai la so nguyen lon hon hoac bang 2."
        )

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError(
            "Seed phai la mot so nguyen."
        )


def generate_random_dataset(number_of_cities, seed):
    """
    Tao du lieu TSP ngau nhien phan bo deu.
    """

    validate_generator_input(number_of_cities, seed)

    rng = random.Random(seed)

    coordinates = []

    for i in range(number_of_cities):
        x = round(rng.uniform(0, 100), 2)
        y = round(rng.uniform(0, 100), 2)

        coordinates.append([x, y])

    return coordinates


def generate_clustered_dataset(number_of_cities, seed):
    """
    Tao du lieu TSP gom hai cum thanh pho.
    """

    validate_generator_input(number_of_cities, seed)

    rng = random.Random(seed)

    centers = [
        (25, 25),
        (75, 75)
    ]

    coordinates = []

    for i in range(number_of_cities):

        center = centers[i % 2]

        x = round(rng.gauss(center[0], 8), 2)
        y = round(rng.gauss(center[1], 8), 2)

        # Gioi han toa do trong khoang 0 den 100
        x = max(0, min(100, x))
        y = max(0, min(100, y))

        coordinates.append([x, y])

    return coordinates


def create_all_datasets():
    """
    Tao bo du lieu TSP gom 4, 6, 8 va 10 thanh pho.
    Moi kich thuoc co du lieu Random va Clustered.
    """

    datasets = []

    city_sizes = [4, 6, 8, 10]

    for n in city_sizes:

        random_seed = 1000 + n

        random_coordinates = generate_random_dataset(
            n, random_seed
        )

        datasets.append({
            "name": f"random_{n}",
            "type": "random",
            "number_of_cities": n,
            "seed": random_seed,
            "description": (
                f"{n} cities with uniformly random coordinates "
                "in the range 0-100."
            ),
            "coordinates": random_coordinates,
            "distance_matrix": build_distance_matrix(
                random_coordinates
            )
        })

        clustered_seed = 2000 + n

        clustered_coordinates = generate_clustered_dataset(
            n, clustered_seed
        )

        datasets.append({
            "name": f"clustered_{n}",
            "type": "clustered",
            "number_of_cities": n,
            "seed": clustered_seed,
            "description": (
                f"{n} cities distributed around two clusters."
            ),
            "coordinates": clustered_coordinates,
            "distance_matrix": build_distance_matrix(
                clustered_coordinates
            )
        })

    return datasets


def save_datasets(datasets, output_path="data/datasets.json"):
    """
    Luu bo du lieu vao file JSON.
    """

    output_file = Path(output_path)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            datasets,
            file,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":

    datasets = create_all_datasets()

    save_datasets(datasets)

    print("Da tao du lieu TSP thanh cong!")

    for dataset in datasets:
        print(
            dataset["name"],
            "- So thanh pho:",
            dataset["number_of_cities"],
            "- Seed:",
            dataset["seed"]
        )
