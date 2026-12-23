"""Monte Carlo evaluation of sensor selection strategies."""

from pathlib import Path

import pandas as pd

from tracking.config import (
    RANDOM_SEED,
    MOVE_PROBABILITY,
    ACOUSTIC_ACCURACY,
)
from tracking.simulation import simulate


N_RUNS = 1000
STEPS = 100
FIRST_SEED = RANDOM_SEED + 1

TABLES_DIR = Path("results/tables")


def longest_side_error(data: pd.DataFrame) -> int:
    """Return the longest consecutive interval of wrong-side estimates."""

    wrong_side = (
        (data["true_state"] > 0)
        != (data["estimate"] > 0)
    )

    longest = 0
    current = 0

    for error in wrong_side:
        current = current + 1 if error else 0
        longest = max(longest, current)

    return longest


def run_monte_carlo(
    n_runs: int,
    steps: int,
    p_move: float,
    accuracy: float,
    first_seed: int = FIRST_SEED,
) -> pd.DataFrame:
    """Evaluate all policies over independent simulation scenarios."""

    records = []

    for run in range(n_runs):
        seed = first_seed + run

        results = simulate(
            steps=steps,
            p_move=p_move,
            accuracy=accuracy,
            seed=seed,
        )

        for policy, data in results.groupby("policy", sort=False):
            records.append({
                "seed": seed,
                "policy": policy,
                "accuracy": data["correct"].mean(),
                "expected_accuracy": data["expected_accuracy"].mean(),
                "mean_mi": data["mutual_information"].mean(),
                "mean_entropy": data["posterior_entropy"].mean(),
                "distance_usage": (data["sensor"] == "distance").mean(),
                "longest_side_error": longest_side_error(data),
            })

        if (run + 1) % 100 == 0:
            print(f"Completed {run + 1}/{n_runs} simulations")

    return pd.DataFrame(records)


def summarize(results: pd.DataFrame) -> pd.DataFrame:
    """Summarize performance across independent trajectories."""

    return results.groupby("policy", sort=False).agg(
        mean_accuracy=("accuracy", "mean"),
        std_accuracy=("accuracy", "std"),
        expected_accuracy=("expected_accuracy", "mean"),
        mean_mi=("mean_mi", "mean"),
        mean_entropy=("mean_entropy", "mean"),
        distance_usage=("distance_usage", "mean"),
        mean_longest_error=("longest_side_error", "mean"),
    )


def main():
    print("Monte Carlo tracking experiment")
    print(f"Runs: {N_RUNS}")
    print(f"Steps per run: {STEPS}")
    print(f"Movement probability: {MOVE_PROBABILITY}")
    print(f"Acoustic accuracy: {ACOUSTIC_ACCURACY}")
    print(f"Seeds: {FIRST_SEED} to {FIRST_SEED + N_RUNS - 1}")
    print()

    results = run_monte_carlo(
        n_runs=N_RUNS,
        steps=STEPS,
        p_move=MOVE_PROBABILITY,
        accuracy=ACOUSTIC_ACCURACY,
    )

    summary = summarize(results)

    print("\nPerformance summary:")
    print(summary.round(4).to_string())

    print("\nAccuracy distribution:")

    distribution = (
        results.groupby("policy", sort=False)["accuracy"]
        .quantile([0.05, 0.25, 0.50, 0.75, 0.95])
        .unstack()
    )

    print(distribution.round(4).to_string())

    print("\nProbability of accuracy below 50%:")

    low_accuracy = (
        results["accuracy"]
        .lt(0.5)
        .groupby(results["policy"], sort=False)
        .mean()
    )

    print(low_accuracy.round(4).to_string())

    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        TABLES_DIR / "monte_carlo_runs.csv",
        index=False,
    )

    summary.to_csv(
        TABLES_DIR / "monte_carlo_summary.csv",
    )

    print("\nResults saved to results/tables/")


if __name__ == "__main__":
    main()