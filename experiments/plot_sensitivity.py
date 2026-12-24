"""Plot the saved sensitivity results. Run from the repository root."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap

from experiments.monte_carlo import TABLES_DIR
from experiments.plotting import FIGURES_DIR, POLICY_NAMES
from tracking.information import entropy


POLICIES = ("greedy_mi", "alternating", "greedy_map")


def save_figure(fig, name):
    """Save a preview for GitHub and a vector figure for the report."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    for extension in ("png", "pdf"):
        fig.savefig(
            FIGURES_DIR / f"{name}.{extension}", dpi=200, bbox_inches="tight"
        )
    plt.close(fig)


def draw_grid(ax, p, q, values, labels, title, cmap, low, high):
    """Draw one annotated heatmap. Both axes list discrete settings."""
    image = ax.imshow(
        values, cmap=cmap, vmin=low, vmax=high, aspect="auto",
        interpolation="nearest",
    )
    ax.set_xticks(range(len(q)), [f"{v:.2f}" for v in q])
    ax.set_yticks(range(len(p)), [f"{v:.2f}" for v in p])
    ax.set_title(title, loc="left", fontsize=11, pad=8)
    ax.tick_params(length=0, pad=5, labelsize=9)

    for row, col in np.ndindex(values.shape):
        red, green, blue, _ = image.cmap(image.norm(values[row, col]))
        lightness = 0.299 * red + 0.587 * green + 0.114 * blue
        ax.text(
            col, row, labels[row, col], ha="center", va="center",
            fontsize=9, color="black" if lightness > 0.55 else "white",
        )
    return image


def plot_accuracy(p, q, scores):
    """Use the same color scale for the three policies."""
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.1), layout="constrained")
    for ax, policy, grid in zip(axes, POLICIES, scores):
        image = draw_grid(
            ax, p, q, grid, np.char.mod("%.2f", grid),
            POLICY_NAMES[policy], "viridis", 35, 100,
        )
    axes[-1].set_xlabel("Acoustic accuracy q")
    fig.supylabel("Movement attempt probability p", fontsize=11)
    fig.colorbar(image, ax=axes, label="Mean tracking accuracy (%)", shrink=0.85)
    save_figure(fig, "sensitivity_accuracy")


def plot_selection(p, q, scores, usage):
    """Compare sample means and mark the predicted distance-only region."""
    # Use unrounded values to rank policies. Preserve ties explicitly.
    top = scores.max(axis=0)
    tied = np.isclose(scores, top, rtol=0, atol=1e-10).sum(axis=0) > 1
    winner = np.where(tied, 3, scores.argmax(axis=0))
    labels = np.array(["MI", "ALT", "MAP", "Tie"])
    colors = ListedColormap(["#2471A3", "#147460", "#A44215", "#E1E5EA"])

    fig, axes = plt.subplots(2, 1, figsize=(10, 5.9), layout="constrained")
    draw_grid(
        axes[0], p, q, winner, labels[winner],
        "(a) Highest observed mean accuracy", colors, -0.5, 3.5,
    )
    draw_grid(
        axes[1], p, q, usage, np.char.mod("%.2f", usage),
        "(b) Greedy MI acoustic sensor usage (%)", "Blues", 0, 12,
    )

    # With a uniform initial belief, distance is always selected when
    # H_2(p / 2) >= 1 - H_2(q). Equality favors the distance sensor.
    min_distance_mi = entropy(np.column_stack((p / 2, 1 - p / 2)))
    acoustic_mi = 1 - entropy(np.column_stack((q, 1 - q)))
    distance_only = min_distance_mi[:, None] >= acoustic_mi[None, :]

    # The stair line separates columns of tested settings, not a continuous q axis.
    cuts = distance_only.sum(axis=1) - 0.5
    edges = np.arange(len(p) + 1) - 0.5
    axes[1].plot(
        np.repeat(cuts, 2), np.repeat(edges, 2)[1:-1],
        color="#BD3824", linewidth=2.2,
    )
    axes[1].set_xlabel("Acoustic accuracy q")
    fig.supylabel("Movement attempt probability p", fontsize=11)
    save_figure(fig, "sensitivity_policies")

    print("Highest observed mean accuracy")
    for code, label in enumerate(labels):
        print(f"  {label}  {np.count_nonzero(winner == code)} settings")
    print("Predicted distance-only settings:", distance_only.sum())
    print("Observed distance-only settings:", (usage == 0).sum())
    print("Predicted distance-only with acoustic use:",
          np.count_nonzero(distance_only & (usage > 0)))
    print("Acoustic use possible but never observed:",
          np.count_nonzero(~distance_only & (usage == 0)))


def main():
    data = pd.read_csv(TABLES_DIR / "sensitivity_summary.csv")
    p = np.sort(data["p_move"].unique())
    q = np.sort(data["acoustic_accuracy"].unique())

    def grid(policy, metric):
        table = data.loc[data["policy"] == policy].pivot(
            index="p_move", columns="acoustic_accuracy", values=metric
        )
        return table.loc[p, q].to_numpy()

    scores = np.stack([100 * grid(policy, "mean_accuracy") for policy in POLICIES])
    usage = 100 * (1 - grid("greedy_mi", "distance_usage"))
    plot_accuracy(p, q, scores)
    plot_selection(p, q, scores, usage)


if __name__ == "__main__":
    main()