"""Observation models for distance and acoustic sensors."""

import numpy as np

from .config import STATES, ACOUSTIC_ACCURACY


DISTANCE_READINGS = (1, 2, 3, 4, 5)
ACOUSTIC_READINGS = (-1, 1) # Left=-1, Right=1


def distance_matrix() -> np.ndarray:
    """
    Construct the observation matrix of the perfect distance sensor.

    Rows correspond to target states and columns correspond
    to possible distance measurements.
    """
    distances = np.abs(STATES)

    return np.array([DISTANCE_READINGS == d for d in distances], dtype=float)


def acoustic_matrix(
    accuracy: float = ACOUSTIC_ACCURACY,
) -> np.ndarray:
    """
    Construct the observation matrix of the noisy acoustic sensor.

    Rows correspond to target states and columns correspond
    to left and right measurements, respectively.
    """
    if not 0 <= accuracy <= 1:
        raise ValueError("accuracy must be between 0 and 1")

    sides = np.sign(STATES)
    correct = np.array([ACOUSTIC_READINGS == s for s in sides])

    return np.where(correct, accuracy, 1 - accuracy)