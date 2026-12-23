"""Compare information gain and expected tracking accuracy."""

import numpy as np

from tracking.config import STATES
from tracking.dynamics import transition_matrix
from tracking.sensors import (
    distance_matrix,
    acoustic_matrix,
    DISTANCE_READINGS,
)
from tracking.filter import predict, update
from tracking.information import entropy, mutual_information
from tracking.metrics import expected_map_accuracy

def main():
    P = transition_matrix()
    B_distance = distance_matrix()
    B_acoustic = acoustic_matrix()

    initial_belief = np.full(len(STATES), 1 / len(STATES))

    print("Initial entropy:", round(entropy(initial_belief), 6))

    cases = {"Initial": initial_belief}

    # Predict the next belief after each possible distance measurement
    for distance, likelihood in zip(DISTANCE_READINGS, B_distance.T):
        posterior = update(initial_belief, likelihood)
        cases[f"d = {distance}"] = predict(posterior, P)

    print()
    print(
        f"{'Case':<12}"
        f"{'H(X)':>10}"
        f"{'MI(D)':>10}"
        f"{'MI(A)':>10}"
        f"{'Acc(D)':>10}"
        f"{'Acc(A)':>10}"
    )
    print("-" * 62)

    for label, belief in cases.items():
        h = entropy(belief)

        mi_d = mutual_information(belief, B_distance)
        mi_a = mutual_information(belief, B_acoustic)

        acc_d = expected_map_accuracy(belief, B_distance)
        acc_a = expected_map_accuracy(belief, B_acoustic)

        print(
            f"{label:<12}"
            f"{h:>10.4f}"
            f"{mi_d:>10.4f}"
            f"{mi_a:>10.4f}"
            f"{acc_d:>10.2%}"
            f"{acc_a:>10.2%}"
        )


if __name__ == "__main__":
    main()