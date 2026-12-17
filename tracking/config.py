"""Default parameters shared across tracking experiments."""

# Discrete target positions
STATES = (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5)

# Probability of attempting to move at each time step
MOVE_PROBABILITY = 0.20

# Probability of correctly identifying the target's side
ACOUSTIC_ACCURACY = 0.80

# Default seed for reproducible experiments
RANDOM_SEED = 42