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

## 2. Single-Run Tracking Simulation

```bash
python -m experiments.single_run
```

### Objective

Investigate the behavior of different sensor selection strategies
along a shared target trajectory.

### Experimental Setup

All strategies are evaluated using the same target trajectory,
acoustic sensor noise samples and MAP tie-breaking samples.

Each strategy maintains its own belief distribution and selects
a sensor independently at each time step.

| Parameter | Value |
|---|---:|
| Time steps | 100 |
| Random seed | 42 |
| Movement probability | 0.2 |
| Acoustic sensor accuracy | 0.8 |
| Initial belief | Uniform |

### Results

| Metric | Greedy MI | Alternating | Greedy MAP |
|---|---:|---:|---:|
| Empirical accuracy | 49.00% | 89.00% | 42.00% |
| Mean expected accuracy | 50.00% | 86.24% | 84.73% |
| Mean mutual information (bits) | 0.7638 | 0.5929 | 0.7669 |
| Mean posterior entropy (bits) | 1.0000 | 0.5611 | 0.5958 |
| Distance sensor usage | 100% | 50% | 94% |

![Single-run tracking comparison](../results/figures/single_run.png)

### Discussion

Greedy MI selected the distance sensor at every time step.
The posterior entropy remained equal to one bit, consistent
with the theoretical analysis of symmetric ambiguity.

The alternating strategy achieved the highest accuracy in this
particular simulation, despite having the lowest mean mutual
information.

Greedy MAP exhibited two prolonged intervals of incorrect
side estimation.

| Start | End | Duration |
|---:|---:|---:|
| 36 | 60 | 25 steps |
| 67 | 99 | 33 steps |

Both intervals began when the target crossed the reference point.

An incorrect acoustic measurement at step 38 reinforced the
incorrect belief about the target's side. During the second
interval, the acoustic sensor was never selected.

All 58 position estimation errors made by Greedy MAP were
associated with incorrect side estimates.

This example illustrates how a sensor selection strategy that
optimizes immediate expected accuracy can fail to acquire
information needed to correct persistent estimation errors.

The results describe a single realization of the stochastic
process. Monte Carlo simulations are required to assess the
average performance and variability of each strategy.

## 3. Monte Carlo Simulation

### Objective

Evaluate the average performance and reliability of the three
sensor selection strategies across independent target trajectories.

### Execution

Generate the simulation results.

```bash
python -m experiments.monte_carlo
```

Compute paired statistics and generate the figures.

```bash
python -m experiments.analyze_monte_carlo
```

The statistical analysis uses the saved simulation results and
can be repeated without rerunning the simulations.

### Experimental Setup

| Parameter | Value |
|---|---:|
| Independent trajectories | 1,000 |
| Time steps per trajectory | 100 |
| Movement probability | 0.2 |
| Acoustic sensor accuracy | 0.8 |
| Random seeds | 43-1042 |
| Initial belief | Uniform |

Each policy is evaluated on the same set of target trajectories,
acoustic noise samples and MAP tie-breaking samples.

### Results

| Metric | Greedy MI | Alternating | Greedy MAP |
|---|---:|---:|---:|
| Mean accuracy | 50.10% | 85.30% | 80.02% |
| Standard deviation | 4.87% | 6.89% | 28.55% |
| Median accuracy | 50.00% | 87.00% | 94.00% |
| Mean expected accuracy | 50.00% | 85.13% | 80.13% |
| Mean MI (bits) | 0.7567 | 0.5959 | 0.7534 |
| Mean posterior entropy (bits) | 1.0000 | 0.5997 | 0.7303 |
| Distance sensor usage | 100.00% | 50.00% | 90.94% |
| Mean longest side error (steps) | 5.92 | 3.50 | 15.71 |

![Monte Carlo results](../results/figures/monte_carlo.png)

The left panel shows the empirical cumulative distribution of
tracking accuracy across trajectories.

The right panel compares Alternating with Greedy MI on each
shared trajectory. Each point represents one simulation scenario.
The red marker indicates the mean paired difference.

### Paired Statistical Comparison

Accuracy differences were computed separately for each shared
trajectory. Approximate 95% confidence intervals were calculated
using the standard error of the paired differences.

$$
\bar{D} \pm 1.96 \frac{s_D}{\sqrt{N}}
$$

Here, $D$ represents the difference in tracking accuracy between
two policies, and $N$ is the number of independent trajectories.

All differences are expressed in percentage points.

| Comparison | Mean difference | 95% confidence interval |
|---|---:|---:|
| Alternating - Greedy MI | +35.20 | [34.69, 35.72] |
| Greedy MAP - Greedy MI | +29.93 | [28.13, 31.72] |
| Alternating - Greedy MAP | +5.28 | [3.59, 6.96] |

### Tracking Reliability

| Event | Greedy MI | Alternating | Greedy MAP |
|---|---:|---:|---:|
| Perfect tracking | 0 | 0 | 104 |
| Zero accuracy | 0 | 0 | 23 |
| Accuracy below 50% | 448 | 0 | 143 |
| At least 50 consecutive side errors | 0 | 0 | 116 |
| At least 90 consecutive side errors | 0 | 0 | 62 |

Greedy MAP achieved the highest median accuracy and outperformed
Alternating on 714 of the 1,000 trajectories.

However, its occasional prolonged estimation errors substantially
reduced its mean accuracy. Alternating achieved higher average
accuracy with considerably lower variability.

### Key Findings

- Greedy MI achieved the highest mean mutual information and the
  lowest mean tracking accuracy.

- Alternating achieved higher accuracy and lower mean mutual
  information than Greedy MI on all 1,000 simulated trajectories.

- Greedy MAP frequently achieved excellent accuracy but was
  vulnerable to persistent errors in estimating the target's side.

- Mean expected accuracy closely matched empirical accuracy for
  all three policies across the complete set of simulations.

These results apply to the specified motion model and sensor
reliability. The influence of these parameters is investigated
through sensitivity analysis.

### Output Files

| File | Description |
|---|---|
| [monte_carlo_runs.csv](../results/tables/monte_carlo_runs.csv) | Per-trajectory performance metrics |
| [monte_carlo_summary.csv](../results/tables/monte_carlo_summary.csv) | Aggregate performance statistics |
| [paired_comparisons.csv](../results/tables/paired_comparisons.csv) | Paired accuracy differences and confidence intervals |
| [trajectory_statistics.csv](../results/tables/trajectory_statistics.csv) | Tracking reliability statistics |