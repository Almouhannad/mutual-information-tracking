"""Sensitivity analysis of motion and sensor reliability parameters."""

import pandas as pd

from experiments.monte_carlo import (
    TABLES_DIR,
    STEPS,
    FIRST_SEED,
    N_RUNS,
    run_monte_carlo,
    summarize,
)

from tracking.policies import POLICIES


MOVEMENT_PROBABILITIES = [
    0.05, 0.10, 0.20, 0.40, 0.60,
]

ACOUSTIC_ACCURACIES = [
    0.50, 0.60, 0.70, 0.80, 0.87,
    0.88, 0.90, 0.95, 0.99, 1.00,
]

RUNS_PER_SETTING = N_RUNS
SENSITIVITY_FIRST_SEED = FIRST_SEED + N_RUNS


def main():
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    all_runs = []
    summaries = []

    total = len(MOVEMENT_PROBABILITIES) * len(ACOUSTIC_ACCURACIES)
    completed = 0

    print("Sensitivity analysis")
    print(f"Parameter combinations: {total}")
    print(f"Runs per combination: {RUNS_PER_SETTING}")
    print(f"Steps per run: {STEPS}")

    for p_move in MOVEMENT_PROBABILITIES:
        for accuracy in ACOUSTIC_ACCURACIES:

            completed += 1

            print(
                f"\n[{completed}/{total}] "
                f"p = {p_move:.2f}, q = {accuracy:.2f}"
            )

            runs = run_monte_carlo(
                n_runs=RUNS_PER_SETTING,
                steps=STEPS,
                p_move=p_move,
                accuracy=accuracy,
                first_seed=SENSITIVITY_FIRST_SEED,
            )

            summary = summarize(runs).reset_index()

            runs["p_move"] = p_move
            runs["acoustic_accuracy"] = accuracy

            summary["p_move"] = p_move
            summary["acoustic_accuracy"] = accuracy

            all_runs.append(runs)
            summaries.append(summary)

    results = pd.concat(all_runs, ignore_index=True)
    summary = pd.concat(summaries, ignore_index=True)

    results.to_csv(
        TABLES_DIR / "sensitivity_runs.csv",
        index=False,
    )

    summary.to_csv(
        TABLES_DIR / "sensitivity_summary.csv",
        index=False,
    )

    # Display mean tracking accuracy for each policy
    for policy in POLICIES:
        data = summary[summary["policy"] == policy]

        table = data.pivot(
            index="p_move",
            columns="acoustic_accuracy",
            values="mean_accuracy",
        )

        print(f"\n{policy} - Mean accuracy (%)")
        print((100 * table).round(2).to_string())

    # Examine sensor selection behavior of greedy MI
    greedy_mi = summary[summary["policy"] == "greedy_mi"]

    distance_usage = greedy_mi.pivot(
        index="p_move",
        columns="acoustic_accuracy",
        values="distance_usage",
    )

    print("\nGreedy MI - Acoustic sensor usage (%)")
    print((100 * (1 - distance_usage)).round(2).to_string())

    print("\nSensitivity results saved to results/tables/")


if __name__ == "__main__":
    main()