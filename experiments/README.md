# Experiments

This directory contains the experiments used to investigate the
relationship between information gain and tracking accuracy.

Run all experiments from the repository root.

## 1. Sensor Comparison

```bash
python -m experiments.sensor_comparison
```

### Objective

Compare the mutual information and expected MAP accuracy of the
two sensors under different predicted belief distributions.

### Experimental Setup

The experiment starts with a uniform distribution over the ten
possible target positions.

For each possible distance measurement, the belief is updated and
propagated through the transition model. Both sensors are then
evaluated using the resulting predicted belief.

The calculations are deterministic and require no random sampling.

| Parameter | Value |
|---|---:|
| Number of states | 10 |
| Movement probability | 0.2 |
| Acoustic sensor accuracy | 0.8 |

### Results

All entropy and mutual information values are expressed in bits.

| Case | H(X) | MI(D) | MI(A) | Acc(D) | Acc(A) |
|---|---:|---:|---:|---:|---:|
| Initial | 3.3219 | 2.3219 | 0.2781 | 50% | 16% |
| d = 1 | 1.4690 | 0.4690 | 0.2781 | 50% | 72% |
| d = 2 | 1.9219 | 0.9219 | 0.2781 | 50% | 64% |
| d = 3 | 1.9219 | 0.9219 | 0.2781 | 50% | 64% |
| d = 4 | 1.9219 | 0.9219 | 0.2781 | 50% | 64% |
| d = 5 | 1.4690 | 0.4690 | 0.2781 | 50% | 72% |

### Interpretation

The distance sensor provides higher mutual information in every
evaluated case. However, after the initial distance measurement,
the acoustic sensor consistently provides higher expected MAP accuracy.

The symmetric motion model preserves the symmetry of the belief
whenever only distance measurements are available. Each distance
measurement therefore produces two equally probable positions.

Under the default parameters, greedy mutual information maximization
continues to select the distance sensor at every time step.
Consequently, its expected MAP accuracy remains at 50%.

### Two-Step Comparison

Starting from a uniform belief, all five initial distance measurements
are equally likely.

The expected accuracy of an acoustic measurement at the second step is

$$
\frac{0.72 + 0.64 + 0.64 + 0.64 + 0.72}{5} = 0.672
$$

| Strategy | Step 1 | Step 2 | Mean accuracy |
|---|---:|---:|---:|
| Greedy MI | 50% | 50% | 50% |
| Alternating | 50% | 67.2% | 58.6% |

This example demonstrates that maximizing immediate mutual information
does not necessarily maximize mean tracking accuracy over a finite
time horizon.