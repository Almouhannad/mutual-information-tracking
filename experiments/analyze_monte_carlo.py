"""Statistical analysis of Monte Carlo tracking results."""

import pandas as pd

from experiments.monte_carlo import TABLES_DIR
from experiments.plotting import plot_monte_carlo


COMPARISONS = [
    ("alternating", "greedy_mi"),
    ("greedy_map", "greedy_mi"),
    ("alternating", "greedy_map"),
]


def paired_comparisons(accuracy: pd.DataFrame) -> pd.DataFrame:
    """Compare policy accuracy using paired trajectory differences."""

    records = []

    for first, second in COMPARISONS:
        difference = 100 * (accuracy[first] - accuracy[second])

        mean = difference.mean()
        margin = 1.96 * difference.sem()

        wins = difference > 0
        losses = difference < 0

        records.append({
            "policy_a": first,
            "policy_b": second,
            "mean_diff_pp": mean,
            "ci_lower": mean - margin,
            "ci_upper": mean + margin,
            "wins": wins.sum(),
            "ties": (difference == 0).sum(),
            "losses": losses.sum(),
            "mean_win_pp": difference[wins].mean(),
            "mean_loss_pp": -difference[losses].mean(),
        })

    return pd.DataFrame(records)


def main():
    results = pd.read_csv(TABLES_DIR / "monte_carlo_runs.csv")

    accuracy = results.pivot(
        index="seed",
        columns="policy",
        values="accuracy",
    )

    mi = results.pivot(
        index="seed",
        columns="policy",
        values="mean_mi",
    )

    comparisons = paired_comparisons(accuracy)

    print("Paired accuracy comparisons (percentage points):")
    print(comparisons.round(4).to_string(index=False))

    print("\nTrajectory-level statistics:")

    statistics = results.groupby("policy", sort=False).agg(
        perfect_tracking=("accuracy", lambda x: (x == 1).sum()),
        zero_accuracy=("accuracy", lambda x: (x == 0).sum()),
        below_50_percent=("accuracy", lambda x: (x < 0.5).sum()),
        side_error_50_steps=(
            "longest_side_error",
            lambda x: (x >= 50).sum(),
        ),
        side_error_90_steps=(
            "longest_side_error",
            lambda x: (x >= 90).sum(),
        ),
    )

    print(statistics.to_string())

    better_accuracy = (
        accuracy["alternating"] > accuracy["greedy_mi"]
    )

    lower_mi = (
        mi["alternating"] < mi["greedy_mi"]
    )

    print("\nAlternating vs Greedy MI:")
    print("Higher accuracy:", better_accuracy.sum())
    print("Lower mean MI:", lower_mi.sum())
    print("Both conditions:", (better_accuracy & lower_mi).sum())

    comparisons.to_csv(
        TABLES_DIR / "paired_comparisons.csv",
        index=False,
    )

    statistics.to_csv(
        TABLES_DIR / "trajectory_statistics.csv",
    )

    plot_monte_carlo(accuracy, mi)

    print("\nAnalysis completed.")


if __name__ == "__main__":
    main()