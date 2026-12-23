# Does Maximizing Mutual Information Always Lead to Better Tracking Accuracy?

A computational study of sensor selection in discrete-state target tracking.

## Overview

This project investigates whether selecting the sensor with the highest
expected information gain at each time step leads to the best overall
tracking accuracy.

The target is modeled as a Hidden Markov Model (HMM), and its position
is estimated using Bayesian filtering.

## Tracking Example

The following figure compares three sensor selection strategies
on the same simulated target trajectory.

![Tracking comparison](results/figures/single_run.png)

The complete experimental setup and interpretation are available
in the [Experiments README](experiments/README.md).

## Problem Setup

A target moves along a one-dimensional discrete space consisting of
ten possible positions around a central reference point.

The state space is

$$
\mathcal{X} = \{-5,-4,-3,-2,-1,1,2,3,4,5\}.
$$

At each time step, only one of two sensors can be selected.

| Sensor | Measurement | Limitation |
|--------|-------------|------------|
| Distance | Exact absolute position | Cannot distinguish symmetric positions |
| Acoustic | Side of the reference point | Correct with probability 0.8 |

The sensor must be selected before observing its measurement.

## Target Motion Model

The target follows a discrete-time symmetric random walk.
At each time step, it attempts to move with probability $p$,
choosing either direction with equal probability.

| Transition | Probability |
|------------|-------------|
| Move left | $p/2$ |
| Remain stationary | $1-p$ |
| Move right | $p/2$ |

The positions $-1$ and $+1$ are treated as adjacent states,
allowing the target to cross the reference point in one time step.

At the boundaries, an attempted movement outside the state space
leaves the target at its current position.

The transition matrix is defined as

$$
P_{ij} = P(X_{t+1} = s_j \mid X_t = s_i)
$$

The default movement probability is $p = 0.2$.
This parameter is varied in the experiments to investigate
the effect of target mobility on sensor selection.

## Sensor Observation Models

Each sensor is described by an observation matrix. Rows represent
target states, and columns represent possible sensor measurements.

For a selected sensor $a$, the observation probabilities are defined as

$$
B^{(a)}_{ij} = P(Y_t = y_j \mid X_t = s_i, A_t = a)
$$

### Distance Sensor

The distance sensor provides an exact measurement of the absolute
position of the target.

$$
Y_D = |X_t|
$$

The possible measurements are $\{1, 2, 3, 4, 5\}$, resulting in a
$10 \times 5$ observation matrix.

Although the measurement is noise-free, symmetric positions produce
identical observations. Consequently, the sensor cannot directly
determine which side of the reference point the target occupies.

### Acoustic Sensor

The acoustic sensor reports the side of the reference point occupied
by the target. Its possible measurements are $-1$ (left) and $+1$ (right).

The probability of reporting the correct side is denoted by $q$.

$$
P(Y_A = y \mid X_t = x) =
\begin{cases}
q & \text{if } y = \operatorname{sign}(x) \\
1-q & \text{otherwise}
\end{cases}
$$

The observation matrix has dimensions $10 \times 2$.
The default sensor accuracy is $q = 0.8$.

Measurement errors are assumed to be conditionally independent
across time steps given the target states.

## Bayesian Filtering

The target position is estimated using a discrete Bayesian filter.
The filter maintains a probability distribution over all possible
target positions, referred to as the belief.

At each time step, the belief is updated in two stages.

### Prediction

The previous belief is propagated through the transition model.

$$
\bar{b}_t = b_{t-1}P
$$

The resulting distribution represents the predicted target position
before receiving a new measurement.

### Measurement Update

After selecting a sensor and receiving a measurement $y_t$,
the predicted belief is updated using Bayes' rule.

$$
b_t(x) =
\frac{P(y_t \mid x, a_t)\bar{b}_t(x)}
{\sum_{x'} P(y_t \mid x', a_t)\bar{b}_t(x')}
$$

The likelihood is obtained from the observation matrix of the
selected sensor. The denominator normalizes the resulting distribution
so that its probabilities sum to one.

The same filtering procedure is used for all sensor selection
strategies, allowing their performance to be compared under
identical estimation conditions.

## Information-Theoretic Sensor Selection

### Shannon Entropy

The uncertainty of a probability distribution is quantified using
Shannon entropy.

$$
H(X) = -\sum_x p(x)\log_2 p(x)
$$

Entropy is measured in bits. For the ten-state tracking problem,
the maximum entropy is $\log_2(10) \approx 3.322$ bits.

### Mutual Information

Mutual information measures the expected reduction in uncertainty
about the target state after receiving a sensor measurement.

$$
I(X;Y) = H(X) - H(X \mid Y)
$$

An equivalent formulation is used for computation.

$$
I(X;Y) = H(Y) - H(Y \mid X)
$$

Given a predicted belief and a sensor observation matrix, both
quantities can be computed before acquiring a measurement.

### Expected MAP Accuracy

The maximum a posteriori (MAP) estimator selects the state with
the highest posterior probability.

The expected probability of correctly identifying the target
position after a measurement is

$$
A = \sum_y \max_x \left[ p(x)p(y \mid x) \right].
$$

Comparing this quantity with mutual information allows us to
investigate whether maximizing expected uncertainty reduction
also maximizes expected tracking accuracy.

## Research Questions

- Does maximizing expected information gain improve tracking accuracy?
- How does sensor reliability affect the performance of each strategy?
- How does target mobility influence sensor selection?
- Can a simple uncertainty-based strategy outperform greedy mutual information maximization?

## Sensor Selection Strategies

Three sensor selection strategies are implemented. Each strategy
selects a single sensor before receiving the current measurement.

### Greedy Mutual Information

The sensor with the highest expected information gain is selected
at each time step.

$$
a_t^* = \arg\max_a I(X_t; Y_t^{(a)})
$$

This strategy minimizes the expected posterior entropy for the
current time step.

### Alternating

The sensors are selected according to a fixed periodic schedule.
The distance sensor is used at even time steps and the acoustic
sensor at odd time steps.

This strategy provides a simple baseline that does not depend
on the current belief.

### Greedy MAP

The sensor with the highest expected probability of correctly
identifying the target position is selected.

$$
a_t^* = \arg\max_a \sum_y \max_x
\left[ \bar{b}_t(x) P(y \mid x,a) \right]
$$

This strategy minimizes the expected classification error after
the next measurement.

Both greedy strategies optimize an immediate objective.
Neither explicitly accounts for the effect of the current
decision on future sensor selections.

Ties between sensor scores are resolved in favor of the
distance sensor.

## Evaluation

The sensor selection strategies are evaluated using Monte Carlo
simulations with shared target trajectories.

The evaluation considers tracking accuracy, mutual information,
posterior entropy and the duration of consecutive side estimation
errors.

### Main Results

Under the default parameters, 1,000 independent tracking
trajectories were simulated.

| Strategy | Mean accuracy | Mean MI (bits) |
|---|---:|---:|
| Greedy MI | 50.10% | 0.7567 |
| Alternating | 85.29% | 0.5959 |
| Greedy MAP | 80.02% | 0.7534 |

![Monte Carlo comparison](results/figures/monte_carlo.png)

Alternating achieved higher tracking accuracy and lower mean
mutual information than Greedy MI on every simulated trajectory
under the default parameters.

The mean accuracy improvement was 35.19 percentage points,
with an approximate 95% confidence interval of [34.68, 35.70]
percentage points.

## Experiments

Detailed experimental setups, execution instructions, results,
and interpretations are available in the
[Experiments README](experiments/README.md).

## Installation

The project uses Conda to manage its Python environment.
All direct dependencies are specified in `environment.yml`
with pinned versions.

### Create the environment

Run the following commands from the repository root.

```bash
conda env create -f environment.yml
conda activate mi-tracking
```

### Register the Jupyter kernel

```bash
python -m ipykernel install --user \
    --name mi-tracking \
    --display-name "Python (mi-tracking)"
```

### Launch JupyterLab

```bash
jupyter lab
```

Select the `Python (mi-tracking)` kernel when opening a notebook.

### Update the environment

After modifying `environment.yml`, update the existing environment.

```bash
conda env update -n mi-tracking -f environment.yml --prune
```

## Reproducibility

Experiments will use explicit random seeds and shared simulation
scenarios to ensure reproducible and fair comparisons.

## Academic Context

**Course:** Multimodal Sensor Fusion and Navigation