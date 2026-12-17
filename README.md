# Does Maximizing Mutual Information Always Lead to Better Tracking Accuracy?

A computational study of sensor selection in discrete-state target tracking.

## Overview

This project investigates whether selecting the sensor with the highest
expected information gain at each time step leads to the best overall
tracking accuracy.

The target is modeled as a Hidden Markov Model (HMM), and its position
is estimated using Bayesian filtering.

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

## Research Questions

- Does maximizing expected information gain improve tracking accuracy?
- How does sensor reliability affect the performance of each strategy?
- How does target mobility influence sensor selection?
- Can a simple uncertainty-based strategy outperform greedy mutual information maximization?

## Planned Sensor Selection Strategies

- Greedy mutual information maximization
- Periodic sensor alternation
- Uncertainty-based adaptive selection

## Evaluation

The strategies will be evaluated through Monte Carlo simulations
under different sensor reliabilities and target transition probabilities.

The analysis will consider both estimation accuracy and posterior
uncertainty.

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