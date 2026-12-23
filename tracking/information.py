"""Information-theoretic quantities for sensor selection"""

import numpy as np


def entropy(probabilities: np.ndarray) -> float | np.ndarray:
    """
    Compute Shannon entropy in bits.

    For a matrix, compute the entropy of each row independently.
    """
    p = np.asarray(probabilities, dtype=float)

    log_p = np.zeros_like(p)
    np.log2(p, out=log_p, where=p > 0)

    return -np.sum(p * log_p, axis=-1)


def mutual_information(
    belief: np.ndarray,
    observation_matrix: np.ndarray,
) -> float:
    """
    Compute mutual information between the target state
    and a sensor measurement, in bits.
    """
    # I(X;Y) = H(Y) - H(Y|X)
    #        = H(bB) - sum_i b_i H(B_i)
    # b is the belief and B is the observation matrix. B_i is the i-th row
    measurement_probs = belief @ observation_matrix

    measurement_entropy = entropy(measurement_probs)
    conditional_entropy = belief @ entropy(observation_matrix)

    return float(measurement_entropy - conditional_entropy)