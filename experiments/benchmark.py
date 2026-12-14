"""Benchmark the Backtracking and CSA TSP solvers."""

import csv
import json
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from algorithms.backtrack import solve as backtrack_solve
from algorithms.csa import solve as csa_solve
from utils.data_loader import load_datasets
from utils.solver_result import validate_solver_result


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"

TIME_LIMIT = 10.0

CSA_PARAMS = {
    "population_size": 30,
    "max_iterations": 500,
    "awareness_probability": 0.1,
    "flight_length": 2.0,
}

CSA_SEEDS = list(range(10))

CSV_FIELDS = [
    "dataset_id",
    "number_of_cities",
    "distribution",
    "algorithm",
    "parameters",
    "seed",
    "iterations",
    "tour_length",
    "runtime_ms",
    "valid",
    "timeout",
    "status",
    "error",
]


def get_code_version():
    if not (ROOT / ".git").exists():
        return "unknown"
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def get_machine_info():
    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "operating_system": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "machine": platform.machine(),
        "python_version": sys.version,
        "code_version": get_code_version(),
        "time_limit_seconds": TIME_LIMIT,
        "csa_parameters": CSA_PARAMS,
        "csa_seeds": CSA_SEEDS,
        "backtrack_runs_per_dataset": 1,
        "csa_runs_per_dataset": len(CSA_SEEDS),
    }


def run_one(algorithm, solve, dataset, seed=None):
    matrix = dataset["distance_matrix"]

    params = {
        "start": 0,
        "time_limit": TIME_LIMIT,
    }

    if algorithm == "CSA":
        params.update(CSA_PARAMS)
        params["seed"] = seed

    started = time.perf_counter()

    try:
        result = validate_solver_result(solve(matrix, **params), matrix)
        status = result["status"]

        return {
            "dataset_id": dataset["name"],
            "number_of_cities": dataset["number_of_cities"],
            "distribution": dataset["type"],
            "algorithm": algorithm,
            "parameters": json.dumps(params, ensure_ascii=False),
            "seed": "" if seed is None else seed,
            "iterations": result.get("iterations", ""),
            "tour_length": result["distance"],
            "runtime_ms": result["runtime_ms"],
            "valid": True,
            "timeout": status == "timeout",
            "status": status,
            "error": "",
        }

    except Exception as exc:
        wall_runtime_ms = (time.perf_counter() - started) * 1000

        return {
            "dataset_id": dataset["name"],
            "number_of_cities": dataset["number_of_cities"],
            "distribution": dataset["type"],
            "algorithm": algorithm,
            "parameters": json.dumps(params, ensure_ascii=False),
            "seed": "" if seed is None else seed,
            "iterations": "",
            "tour_length": "",
            "runtime_ms": round(wall_runtime_ms, 4),
            "valid": False,
            "timeout": isinstance(exc, TimeoutError),
            "status": "error",
            "error": repr(exc),
        }


def run_benchmark():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    datasets = load_datasets(ROOT / "data" / "datasets.json")
    rows = []

    total_runs = len(datasets) * (1 + len(CSA_SEEDS))
    current_run = 0

    print("=" * 65)
    print("BENCHMARK TSP: BACKTRACKING VS CSA")
    print("=" * 65)
    print(f"So bo du lieu: {len(datasets)}")
    print(f"Gioi han thoi gian: {TIME_LIMIT} giay/lan")
    print(f"So seed CSA: {len(CSA_SEEDS)}")
    print(f"Tong so lan chay: {total_runs}")
    print("=" * 65)

    for dataset in datasets:
        print(
            f"\nBo du lieu: {dataset['name']} "
            f"({dataset['number_of_cities']} thanh pho)"
        )

        current_run += 1
        print(f"[{current_run}/{total_runs}] Backtracking...")

        row = run_one(
            "Backtracking",
            backtrack_solve,
            dataset,
        )
        rows.append(row)

        print(
            f"  Trang thai: {row['status']} | "
            f"Hop le: {row['valid']} | "
            f"Thoi gian: {row['runtime_ms']} ms"
        )

        for seed in CSA_SEEDS:
            current_run += 1
            print(f"[{current_run}/{total_runs}] CSA - seed {seed}...")

            row = run_one(
                "CSA",
                csa_solve,
                dataset,
                seed=seed,
            )
            rows.append(row)

            print(
                f"  Trang thai: {row['status']} | "
                f"Hop le: {row['valid']} | "
                f"Thoi gian: {row['runtime_ms']} ms"
            )

    csv_path = RESULTS_DIR / "benchmark_results.csv"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    metadata_path = RESULTS_DIR / "benchmark_metadata.json"

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(
            get_machine_info(),
            file,
            indent=4,
            ensure_ascii=False,
        )

    valid_count = sum(row["valid"] for row in rows)
    timeout_count = sum(row["timeout"] for row in rows)

    print("\n" + "=" * 65)
    print("DA HOAN THANH BENCHMARK")
    print("=" * 65)
    print(f"Tong so lan chay: {len(rows)}")
    print(f"So ket qua hop le: {valid_count}")
    print(f"So lan het gio: {timeout_count}")
    print(f"CSV: {csv_path.relative_to(ROOT)}")
    print(f"Thong tin may: {metadata_path.relative_to(ROOT)}")


if __name__ == "__main__":
    run_benchmark()
