"""Sensor selection strategies for discrete-state tracking."""

import numpy as np

from .information import mutual_information
from .metrics import expected_map_accuracy


POLICIES = ("greedy_mi", "alternating", "greedy_map")


def select_sensor(
    policy: str,
    step: int,
    belief: np.ndarray,
    distance_observation_matrix: np.ndarray,
    acoustic_observation_matrix: np.ndarray,
) -> str:
    """
    Select a sensor before acquiring a measurement.

    The belief is the predicted state distribution.
    Ties are resolved in favor of the distance sensor.
    """
    if policy == "alternating":
        return "distance" if step % 2 == 0 else "acoustic"

    if policy == "greedy_mi":
        score = mutual_information

    elif policy == "greedy_map":
        score = expected_map_accuracy

    else:
        raise ValueError(f"Unknown policy: {policy}")

    distance_score = score(belief, distance_observation_matrix)
    acoustic_score = score(belief, acoustic_observation_matrix)

    if distance_score >= acoustic_score:
        return "distance"

    return "acoustic"