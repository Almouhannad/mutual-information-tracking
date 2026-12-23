"""Performance metrics for discrete-state tracking."""

import numpy as np


def expected_map_accuracy(
    belief: np.ndarray,
    observation_matrix: np.ndarray,
) -> float:
    """Compute the expected probability of a correct MAP estimate."""
    # Joint probability: P(x, y) = P(x) * P(y | x)
    joint = belief.reshape(-1, 1) * observation_matrix

    # Expected MAP accuracy: sum_y max_x P(x, y)
    return float(np.max(joint, axis=0).sum())