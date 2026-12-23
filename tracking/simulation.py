"""Reproducible simulation of target tracking and sensor selection."""

import numpy as np
import pandas as pd

from .config import (
    STATES,
    MOVE_PROBABILITY,
    ACOUSTIC_ACCURACY,
    RANDOM_SEED,
)
from .dynamics import transition_matrix
from .sensors import (
    distance_matrix,
    acoustic_matrix,
    DISTANCE_READINGS,
    ACOUSTIC_READINGS,
)
from .filter import predict, update
from .information import entropy, mutual_information
from .metrics import expected_map_accuracy
from .policies import POLICIES, select_sensor


def generate_scenario(
    steps: int,
    transition_matrix: np.ndarray,
    accuracy: float,
    seed: int,
):
    """Generate a shared target trajectory and random samples."""

    motion_rng, noise_rng, tie_rng = np.random.default_rng(seed).spawn(3)

    # Generate the target trajectory
    indices = np.empty(steps, dtype=int)
    indices[0] = motion_rng.integers(len(STATES))

    for t in range(1, steps):
        previous = indices[t - 1]

        indices[t] = motion_rng.choice(
            len(STATES),
            p=transition_matrix[previous],
        )

    true_states = np.asarray(STATES)[indices]

    # Generate potential acoustic measurements
    sides = np.sign(true_states)
    correct = noise_rng.random(steps) < accuracy
    acoustic_readings = np.where(correct, sides, -sides)

    # Shared random values for MAP tie-breaking
    tie_samples = tie_rng.random(steps)

    return true_states, acoustic_readings, tie_samples


def map_estimate(belief: np.ndarray, sample: float) -> int:
    """Return a MAP estimate with tolerance-aware random tie-breaking."""

    candidates = np.flatnonzero(
        np.isclose(
            belief,
            belief.max(),
            rtol=0.0,
            atol=1e-12,
        )
    )

    index = candidates[int(sample * len(candidates))]

    return STATES[index]


def simulate(
    steps: int = 100,
    p_move: float = MOVE_PROBABILITY,
    accuracy: float = ACOUSTIC_ACCURACY,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Evaluate all sensor selection policies on a shared scenario."""

    if steps < 1:
        raise ValueError("The number of steps must be positive.")

    P = transition_matrix(p_move)
    D = distance_matrix()
    A = acoustic_matrix(accuracy)

    true_states, acoustic_readings, tie_samples = generate_scenario(
        steps, P, accuracy, seed
    )

    records = []
    right_mask = np.asarray(STATES) > 0

    for policy in POLICIES:
        belief = np.full(len(STATES), 1 / len(STATES))

        for t, true_state in enumerate(true_states):

            # Prediction
            prior = belief if t == 0 else predict(belief, P)

            # Sensor selection
            sensor = select_sensor(policy, t, prior, D, A)

            # Acquire the selected measurement
            if sensor == "distance":
                observation_matrix = D
                measurement = abs(true_state)
                column = DISTANCE_READINGS.index(measurement)
            else:
                observation_matrix = A
                measurement = acoustic_readings[t]
                column = ACOUSTIC_READINGS.index(measurement)

            # Bayesian update
            likelihood = observation_matrix[:, column]
            belief = update(prior, likelihood)

            # Position estimation
            estimate = map_estimate(belief, tie_samples[t])

            records.append({
                "step": t,
                "policy": policy,
                "true_state": true_state,
                "sensor": sensor,
                "measurement": measurement,
                "estimate": estimate,
                "correct": estimate == true_state,
                "expected_accuracy": expected_map_accuracy(
                    prior, observation_matrix
                ),
                "mutual_information": mutual_information(
                    prior, observation_matrix
                ),
                "posterior_entropy": entropy(belief),
                "p_right": float(belief[right_mask].sum()),
            })

    return pd.DataFrame(records)