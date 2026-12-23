"""Run a reproducible single-trajectory tracking experiment."""

from tracking.config import (
    RANDOM_SEED,
    MOVE_PROBABILITY,
    ACOUSTIC_ACCURACY,
)
from tracking.simulation import simulate
from experiments.plotting import plot_tracking


STEPS = 100

def print_diagnostics(results):
    """Inspect acoustic measurements and persistent side errors."""

    data = results[results["policy"] == "greedy_map"].copy()

    true_right = data["true_state"] > 0
    estimated_right = data["estimate"] > 0

    wrong_side = true_right != estimated_right

    # Identify consecutive runs of incorrect side estimates
    groups = wrong_side.ne(
        wrong_side.shift(fill_value=False)
    ).cumsum()

    intervals = (
        data.loc[wrong_side]
        .groupby(groups)["step"]
        .agg(["min", "max", "size"])
        .rename(columns={
            "min": "start",
            "max": "end",
            "size": "duration",
        })
        .sort_values("duration", ascending=False)
    )

    print("\nGreedy MAP diagnostics")

    print("\nWrong-side estimates:", wrong_side.sum())

    print("\nLongest wrong-side intervals:")
    print(intervals.head(5).to_string(index=False))

    # Inspect the acoustic measurements received by the filter
    acoustic = data[data["sensor"] == "acoustic"].copy()

    acoustic["sensor_correct"] = (
        (acoustic["measurement"] > 0)
        == (acoustic["true_state"] > 0)
    )

    columns = [
        "step",
        "true_state",
        "measurement",
        "sensor_correct",
        "estimate",
        "p_right",
    ]

    print("\nAcoustic measurement history:")
    print(acoustic[columns].round(4).to_string(index=False))

    # Identify actual crossings of the reference point
    crossings = true_right.ne(
        true_right.shift(fill_value=true_right.iloc[0])
    )

    print("\nTrue side changes:")
    print(data.loc[crossings, "step"].tolist())

def main():
    results = simulate(
        steps=STEPS,
        p_move=MOVE_PROBABILITY,
        accuracy=ACOUSTIC_ACCURACY,
        seed=RANDOM_SEED,
    )

    print("Single-run tracking experiment")
    print(f"Steps: {STEPS}")
    print(f"Seed: {RANDOM_SEED}")
    print(f"Movement probability: {MOVE_PROBABILITY}")
    print(f"Acoustic accuracy: {ACOUSTIC_ACCURACY}")

    summary = results.groupby("policy", sort=False).agg(
        accuracy=("correct", "mean"),
        expected_accuracy=("expected_accuracy", "mean"),
        mean_mi=("mutual_information", "mean"),
        mean_entropy=("posterior_entropy", "mean"),
        distance_usage=("sensor", lambda x: (x == "distance").mean()),
    )

    print("\nPerformance summary:")
    print(summary.round(4).to_string())

    print("\nSensor usage:")

    usage = results.groupby(
        ["policy", "sensor"]
    ).size().unstack(fill_value=0)

    print(usage.to_string())

    print("\nFirst 10 time steps:")

    columns = [
        "step",
        "policy",
        "true_state",
        "sensor",
        "measurement",
        "estimate",
        "correct",
    ]

    preview = results[results["step"] < 10]

    print(
        preview.sort_values(["step", "policy"])[columns]
        .to_string(index=False)
    )

    print_diagnostics(results)

    plot_tracking(results)

    print("\nFigures saved to results/figures/")


if __name__ == "__main__":
    main()