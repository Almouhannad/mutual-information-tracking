"""Visualization utilities for tracking experiments."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


FIGURES_DIR = Path("results/figures")

POLICY_NAMES = {
    "greedy_mi": "Greedy MI",
    "alternating": "Alternating",
    "greedy_map": "Greedy MAP",
}

DISTANCE_COLOR = "#2471A3"
ACOUSTIC_COLOR = "#D35400"
TRUTH_COLOR = "#252525"


def plot_tracking(results: pd.DataFrame):
    """Compare tracking estimates and sensor selections."""

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(
        4, 1,
        figsize=(11, 8),
        sharex=True,
        gridspec_kw={"height_ratios": [1, 1, 1, 0.85]},
    )

    for ax, (policy, name) in zip(axes[:3], POLICY_NAMES.items()):
        data = results[results["policy"] == policy]

        accuracy = data["correct"].mean()

        ax.step(
            data["step"],
            data["true_state"],
            where="mid",
            color=TRUTH_COLOR,
            linewidth=1.4,
            label="True position",
        )

        for sensor, color, marker in [
            ("distance", DISTANCE_COLOR, "o"),
            ("acoustic", ACOUSTIC_COLOR, "^"),
        ]:
            selected = data[data["sensor"] == sensor]

            ax.scatter(
                selected["step"],
                selected["estimate"],
                color=color,
                marker=marker,
                s=24,
                edgecolors="white",
                linewidths=0.4,
                zorder=3,
                label=f"{sensor.capitalize()} estimate",
            )

        ax.axhline(0, color="gray", linewidth=0.7, linestyle="--")

        ax.set_title(
            f"{name} - Accuracy {accuracy:.1%}",
            loc="left",
            fontsize=11,
        )

        ax.set_ylabel("Position")
        ax.set_ylim(-5.7, 5.7)
        ax.set_yticks([-5, -3, -1, 1, 3, 5])

    # Posterior probability assigned to the true side
    data = results[results["policy"] == "greedy_map"]

    true_side_probability = np.where(
        data["true_state"] > 0,
        data["p_right"],
        1 - data["p_right"],
    )

    ax = axes[3]

    ax.plot(
        data["step"],
        true_side_probability,
        color="#6941A5",
        linewidth=1.5,
    )

    ax.axhspan(0, 0.5, color="#C0392B", alpha=0.08)
    ax.axhline(0.5, color="gray", linestyle="--", linewidth=0.8)

    ax.set_title(
        "Greedy MAP - Posterior probability of the true side",
        loc="left",
        fontsize=11,
    )

    ax.set_ylabel("Probability")
    ax.set_xlabel("Time step")
    ax.set_ylim(-0.05, 1.05)
    ax.set_yticks([0, 0.5, 1])

    for ax in axes:
        ax.grid(axis="x", alpha=0.2)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(labelsize=9)

    axes[-1].set_xlim(-1, results["step"].max() + 1)

    handles, labels = axes[0].get_legend_handles_labels()

    fig.legend(
        handles,
        labels,
        loc="upper center",
        ncol=3,
        frameon=False,
    )

    fig.tight_layout(rect=(0, 0, 1, 0.95))

    for extension in ("png", "pdf"):
        fig.savefig(
            FIGURES_DIR / f"single_run.{extension}",
            dpi=200,
            bbox_inches="tight",
        )

    plt.close(fig)

def plot_monte_carlo(
    accuracy: pd.DataFrame,
    mi: pd.DataFrame,
):
    """Visualize accuracy distributions and paired policy differences."""

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    colors = {
        "greedy_mi": "#2471A3",
        "alternating": "#148F77",
        "greedy_map": "#D35400",
    }

    fig, axes = plt.subplots(
        1, 2,
        figsize=(11, 4.5),
        layout="constrained",
    )

    # Panel A: Empirical accuracy distributions
    ax = axes[0]

    for policy, name in POLICY_NAMES.items():
        ax.ecdf(
            100 * accuracy[policy],
            label=name,
            color=colors[policy],
            linewidth=1.8,
        )

    ax.set_title(
        "(a) Tracking accuracy distribution",
        loc="left",
        fontsize=11,
    )

    ax.set_xlabel("Tracking accuracy (%)")
    ax.set_ylabel("Cumulative probability")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.02)

    ax.legend(frameon=False, loc="upper left")

    # Panel B: Paired differences
    ax = axes[1]

    delta_mi = mi["alternating"] - mi["greedy_mi"]

    delta_accuracy = 100 * (
        accuracy["alternating"] - accuracy["greedy_mi"]
    )

    ax.scatter(
        delta_mi,
        delta_accuracy,
        s=14,
        color="#2471A3",
        alpha=0.3,
        edgecolors="none",
    )

    ax.scatter(
        delta_mi.mean(),
        delta_accuracy.mean(),
        marker="X",
        s=95,
        color="#C0392B",
        edgecolors="white",
        linewidths=0.7,
        label="Mean difference",
        zorder=3,
    )

    ax.axhline(0, color="gray", linestyle="--", linewidth=0.9)
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.9)

    ax.set_title(
        "(b) Alternating - Greedy MI",
        loc="left",
        fontsize=11,
    )

    ax.set_xlabel("Mean MI difference (bits per step)")
    ax.set_ylabel("Accuracy difference (percentage points)")

    ax.set_xlim(right=0.015)
    ax.set_ylim(bottom=-3)

    ax.legend(frameon=False, loc="upper right")

    for ax in axes:
        ax.grid(alpha=0.2)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(labelsize=9)

    for extension in ("png", "pdf"):
        fig.savefig(
            FIGURES_DIR / f"monte_carlo.{extension}",
            dpi=200,
            bbox_inches="tight",
        )

    plt.close(fig)