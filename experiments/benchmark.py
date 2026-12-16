
"""Benchmark Backtracking vÃ  CSA cho bÃ i toÃ¡n TSP.

Cháº¡y tá»« thÆ° má»¥c gá»‘c dá»± Ã¡n:
    python -m experiments.benchmark
"""

import csv
import json
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.backtrack import solve as backtrack_solve
from algorithms.csa import crow_search_tsp
from utils.data_loader import load_datasets
from utils.solver_result import validate_solver_result


RESULTS_DIR = ROOT / "results"

TIME_LIMIT = 10.0

CSA_PARAMS = {
    "population_size": 30,
    "max_iterations": 500,
    "awareness_probability": 0.1,
    "flight_length": 2.0,
}

CSA_SEEDS = list(range(10))

PARAMETER_EXPERIMENTS = {
    "population_size": [15, 30, 50],
    "max_iterations": [100, 300, 500],
    "awareness_probability": [0.05, 0.1, 0.2],
    "flight_length": [1.0, 2.0, 3.0],
}

CSV_FIELDS = [
    "dataset_id",
    "number_of_cities",
    "distribution",
    "algorithm",
    "parameters",
    "seed",
    "iterations",
    "stop_reason",
    "history",
    "tour_length",
    "runtime_ms",
    "valid",
    "timeout",
    "status",
    "error",
]


def get_code_version():
    """Láº¥y commit Git hiá»‡n táº¡i náº¿u cÃ³."""
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except Exception:
        return "unknown"


def get_machine_info():
    """Thu tháº­p thÃ´ng tin mÃ´i trÆ°á»ng thá»±c nghiá»‡m."""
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

def csa_benchmark_solve(
    distance_matrix,
    *,
    start=0,
    time_limit=None,
    population_size=30,
    max_iterations=300,
    awareness_probability=0.1,
    flight_length=2.0,
    seed=None,
):
    result = crow_search_tsp(
        distance_matrix,
        n_crows=population_size,
        max_iter=max_iterations,
        ap=awareness_probability,
        fl=flight_length,
        start=start,
        seed=seed,
        time_limit=time_limit,
    )

    return {
        "route": result["tour"] + [start],
        "distance": result["length"],
        "runtime_ms": result["runtime_ms"],
        "iterations": result["iterations"],
        "status": "timeout" if result["timed_out"] else "completed",
        "optimality_proven": False,
        "history": result["history"],
        "stop_reason": result["stop_reason"],
    }

def run_one(algorithm, solve, dataset, seed=None, csa_params=None):
    """Cháº¡y má»™t láº§n vÃ  kiá»ƒm tra nghiá»‡m Ä‘á»™c láº­p."""
    matrix = dataset["distance_matrix"]

    params = {
        "start": 0,
        "time_limit": TIME_LIMIT,
    }

    if algorithm == "CSA":
        params.update(CSA_PARAMS if csa_params is None else csa_params)
        params["seed"] = seed

    started = time.perf_counter()

    try:
        result = solve(matrix, **params)
        distance = result["distance"]
        runtime_ms = result["runtime_ms"]
        status = result["status"]
        iterations = result.get("iterations", "")
        history = result.get("history", [])

        valid = False
        error = ""

        try:
            distance = validate_solver_result(result, matrix)["distance"]
            valid = True
        except (RuntimeError, ValueError, TypeError, KeyError) as exc:
            error = str(exc)

        return {
            "dataset_id": dataset["name"],
            "number_of_cities": dataset["number_of_cities"],
            "distribution": dataset["type"],
            "algorithm": algorithm,
            "parameters": json.dumps(params, ensure_ascii=False),
            "seed": "" if seed is None else seed,
            "iterations": iterations,
            "stop_reason": result.get("stop_reason", ""),
            "history": json.dumps(history, ensure_ascii=False),
            "tour_length": distance if valid else "",
            "runtime_ms": runtime_ms,
            "valid": valid,
            "timeout": status == "timeout",
            "status": status,
            "error": error,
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
            "stop_reason": "",
            "history": "",
            "tour_length": "",
            "runtime_ms": round(wall_runtime_ms, 4),
            "valid": False,
            "timeout": isinstance(exc, TimeoutError),
            "status": "error",
            "error": repr(exc),
        }


def run_benchmark():
    """Cháº¡y toÃ n bá»™ thá»±c nghiá»‡m vÃ  lÆ°u káº¿t quáº£."""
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
                csa_benchmark_solve,
                dataset,
                seed=seed,
            )
            rows.append(row)

            print(
                f"  Trang thai: {row['status']} | "
                f"Hop le: {row['valid']} | "
                f"Thoi gian: {row['runtime_ms']} ms"
            )

    csv_path = RESULTS_DIR / "benchmark_convergence_results.csv"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    metadata_path = RESULTS_DIR / "benchmark_convergence_metadata.json"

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
    print(f"CSV: {csv_path}")
    print(f"Thong tin may: {metadata_path}")


def run_parameter_experiment():
    """Danh gia anh huong cua cac tham so CSA."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    datasets = load_datasets(ROOT / "data" / "datasets.json")
    rows = []

    configurations = []

    for factor, values in PARAMETER_EXPERIMENTS.items():
        for value in values:
            params = CSA_PARAMS.copy()
            params[factor] = value

            configurations.append({
                "factor": factor,
                "value": value,
                "params": params,
            })

    total_runs = len(configurations) * len(datasets) * len(CSA_SEEDS)
    current_run = 0

    print("=" * 65)
    print("CSA PARAMETER EXPERIMENT")
    print("=" * 65)
    print(f"So cau hinh: {len(configurations)}")
    print(f"So bo du lieu: {len(datasets)}")
    print(f"So seed: {len(CSA_SEEDS)}")
    print(f"Tong so lan chay: {total_runs}")

    for config in configurations:
        factor = config["factor"]
        value = config["value"]
        params = config["params"]

        print(f"\nTham so: {factor} = {value}")

        for dataset in datasets:
            for seed in CSA_SEEDS:
                current_run += 1

                print(
                    f"[{current_run}/{total_runs}] "
                    f"{dataset['name']} - seed {seed}"
                )

                row = run_one(
                    "CSA",
                    csa_benchmark_solve,
                    dataset,
                    seed=seed,
                    csa_params=params,
                )

                row["experiment_factor"] = factor
                row["experiment_value"] = value
                rows.append(row)

    fields = ["experiment_factor", "experiment_value"] + CSV_FIELDS

    csv_path = RESULTS_DIR / "parameter_experiment_results.csv"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    metadata = get_machine_info()
    metadata["experiment_type"] = "One-Factor-at-a-Time (OFAT)"
    metadata["parameter_experiments"] = PARAMETER_EXPERIMENTS
    metadata["total_configurations"] = len(configurations)
    metadata["total_runs"] = len(rows)

    metadata_path = RESULTS_DIR / "parameter_experiment_metadata.json"

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)

    valid_count = sum(row["valid"] for row in rows)
    timeout_count = sum(row["timeout"] for row in rows)

    print("\n" + "=" * 65)
    print("DA HOAN THANH PARAMETER EXPERIMENT")
    print("=" * 65)
    print(f"Tong so lan chay: {len(rows)}")
    print(f"So ket qua hop le: {valid_count}")
    print(f"So lan het gio: {timeout_count}")
    print(f"CSV: {csv_path}")
    print(f"Metadata: {metadata_path}")


def run_parameter_validation():
    """So sanh cau hinh CSA goc va cau hinh de xuat."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    datasets = load_datasets(ROOT / "data" / "datasets.json")
    rows = []

    configurations = {
        "baseline": CSA_PARAMS.copy(),
        "proposed": {
            **CSA_PARAMS,
            "awareness_probability": 0.2,
        },
    }

    total_runs = len(configurations) * len(datasets) * len(CSA_SEEDS)
    current_run = 0

    print("=" * 65)
    print("CSA PARAMETER VALIDATION")
    print("=" * 65)
    print(f"So cau hinh: {len(configurations)}")
    print(f"So bo du lieu: {len(datasets)}")
    print(f"So seed: {len(CSA_SEEDS)}")
    print(f"Tong so lan chay: {total_runs}")

    for config_name, params in configurations.items():
        print(f"\nCau hinh: {config_name}")
        print(f"Tham so: {params}")

        for dataset in datasets:
            for seed in CSA_SEEDS:
                current_run += 1

                print(
                    f"[{current_run}/{total_runs}] "
                    f"{config_name} - {dataset['name']} "
                    f"- seed {seed}"
                )

                row = run_one(
                    "CSA",
                    csa_benchmark_solve,
                    dataset,
                    seed=seed,
                    csa_params=params,
                )

                row["configuration"] = config_name
                rows.append(row)

    fields = ["configuration"] + CSV_FIELDS

    csv_path = RESULTS_DIR / "parameter_validation_results.csv"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    metadata = get_machine_info()
    metadata["experiment_type"] = "CSA Parameter Validation"
    metadata["configurations"] = configurations
    metadata["total_runs"] = len(rows)

    metadata_path = RESULTS_DIR / "parameter_validation_metadata.json"

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)

    valid_count = sum(row["valid"] for row in rows)
    timeout_count = sum(row["timeout"] for row in rows)

    print("\n" + "=" * 65)
    print("DA HOAN THANH PARAMETER VALIDATION")
    print("=" * 65)
    print(f"Tong so lan chay: {len(rows)}")
    print(f"So ket qua hop le: {valid_count}")
    print(f"So lan het gio: {timeout_count}")
    print(f"CSV: {csv_path}")
    print(f"Metadata: {metadata_path}")


if __name__ == "__main__":
    run_parameter_experiment()
