"""Target motion model for discrete-state tracking."""

import numpy as np

from .config import STATES, MOVE_PROBABILITY


def transition_matrix(p_move: float = MOVE_PROBABILITY) -> np.ndarray:
    """
    Construct the transition matrix of a symmetric random walk.

    Each row corresponds to the current state and each column
    corresponds to the next state.

    Attempts to move beyond the boundaries leave the target
    at its current position.
    """
    if not 0 <= p_move <= 1:
        raise ValueError("p_move must be between 0 and 1")

    n = len(STATES)
    P = np.zeros((n, n))

    for i in range(n):
        # Stay at the current position
        P[i, i] = 1 - p_move

        # Move to an adjacent position
        P[i, max(i - 1, 0)] += p_move / 2
        P[i, min(i + 1, n - 1)] += p_move / 2

    return P