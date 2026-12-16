"""Thực nghiệm TSP. Xem các chế độ bằng python -m experiments.benchmark --help."""

import argparse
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
VALIDATION_SEEDS = list(range(10, 20))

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
    "route",
    "optimality_proven",
    "tour_length",
    "runtime_ms",
    "valid",
    "timeout",
    "status",
    "error",
]


def get_code_version():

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
    try:
        dirty = bool(subprocess.check_output(
            ["git", "status", "--porcelain", "--", "algorithms", "utils", "experiments", "data"],
            cwd=ROOT, stderr=subprocess.DEVNULL,
        ))
    except (OSError, subprocess.CalledProcessError):
        dirty = None

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "operating_system": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "machine": platform.machine(),
        "python_version": sys.version,
        "code_version": get_code_version(),
        "time_limit_seconds": TIME_LIMIT,
        "csa_parameters": CSA_PARAMS,
        "source_or_data_modified": dirty,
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
            "route": json.dumps(result["route"]) if valid else "",
            "optimality_proven": valid and result["optimality_proven"],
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
            "route": "",
            "optimality_proven": False,
            "tour_length": "",
            "runtime_ms": round(wall_runtime_ms, 4),
            "valid": False,
            "timeout": isinstance(exc, TimeoutError),
            "status": "error",
            "error": repr(exc),
        }


def experiment_plan(mode):
    """Mỗi cấu hình gồm nhãn xuất CSV và bộ tham số thực sự truyền vào CSA."""
    if mode == "parameters":
        configs = [
            ({"experiment_factor": factor, "experiment_value": value},
             {**CSA_PARAMS, factor: value})
            for factor, values in PARAMETER_EXPERIMENTS.items()
            for value in values
        ]
        return "parameter_experiment", CSA_SEEDS, configs
    if mode == "validation":
        return "parameter_validation", VALIDATION_SEEDS, [
            ({"configuration": "baseline"}, CSA_PARAMS),
            ({"configuration": "proposed"}, {**CSA_PARAMS, "awareness_probability": 0.2}),
        ]
    if mode in ("benchmark", "convergence"):
        prefix = "benchmark" if mode == "benchmark" else "benchmark_convergence"
        return prefix, CSA_SEEDS, [({}, CSA_PARAMS)]
    raise ValueError(f"Unknown mode: {mode}")


def run_experiment(mode, output_dir):
    prefix, seeds, configs = experiment_plan(mode)
    datasets = load_datasets(ROOT / "data" / "datasets.json")
    compare = mode in ("benchmark", "convergence")
    total = len(datasets) * (int(compare) + len(configs) * len(seeds))
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata = get_machine_info()
    metadata.update(
        mode=mode, total_runs=total, csa_seeds=seeds,
        backtrack_runs_per_dataset=int(compare),
        csa_runs_per_dataset=len(configs) * len(seeds),
        total_configurations=len(configs),
        unique_configurations=len({tuple(sorted(params.items())) for _, params in configs}),
    )
    if mode == "parameters":
        metadata.update(experiment_type="One-Factor-at-a-Time (OFAT)",
                        parameter_experiments=PARAMETER_EXPERIMENTS)
    elif mode == "validation":
        metadata.update(experiment_type="CSA Parameter Validation",
                        configurations={label["configuration"]: params for label, params in configs})

    print(f"{mode}: {total} runs", flush=True)
    rows = []
    for dataset in datasets:
        if compare:
            rows.append(run_one("Backtracking", backtrack_solve, dataset))
        for labels, params in configs:
            for seed in seeds:
                row = run_one("CSA", csa_benchmark_solve, dataset, seed, params)
                rows.append({**labels, **row})
        print(f"{dataset['name']}: {len(rows)}/{total}", flush=True)

    csv_path = output_dir / f"{prefix}_results.csv"
    metadata_path = output_dir / f"{prefix}_metadata.json"
    fields = [*configs[0][0], *CSV_FIELDS]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    metadata["invalid_runs"] = sum(not row["valid"] for row in rows)
    metadata["timeout_runs"] = sum(row["timeout"] for row in rows)
    metadata_path.write_text(json.dumps(metadata, indent=4, ensure_ascii=False), encoding="utf-8")
    print(csv_path.name, metadata_path.name, sep="\n")
    if metadata["invalid_runs"]:
        raise RuntimeError(f"Invalid runs: {metadata['invalid_runs']}. See CSV error column.")


def run_benchmark():
    run_experiment("benchmark", RESULTS_DIR)


def run_parameter_experiment():
    run_experiment("parameters", RESULTS_DIR)


def run_parameter_validation():
    run_experiment("validation", RESULTS_DIR)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["benchmark", "convergence", "parameters", "validation"],
                        default="benchmark", help="Default: benchmark (88 runs)")
    parser.add_argument("--output-dir", type=Path, default=RESULTS_DIR)
    args = parser.parse_args(argv)
    run_experiment(args.mode, args.output_dir)


if __name__ == "__main__":
    main()
