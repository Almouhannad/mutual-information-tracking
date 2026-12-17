"""Bayesian filtering for discrete-state target tracking."""

import numpy as np


def predict(
    belief: np.ndarray,
    transition: np.ndarray,
) -> np.ndarray:
    """
    Predict the next state distribution using the motion model.
    """
    return belief @ transition


def update(
    predicted_belief: np.ndarray,
    likelihood: np.ndarray,
) -> np.ndarray:
    """
    Update the predicted belief using a measurement likelihood.

    The likelihood vector contains the probability of observing
    the received measurement for each possible target state.
    """
    weights = predicted_belief * likelihood
    evidence = weights.sum()

    if evidence == 0:
        raise ValueError(
            "The measurement has zero probability under the predicted belief."
        )

    return weights / evidence