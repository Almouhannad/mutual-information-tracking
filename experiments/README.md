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

## 3. Monte Carlo simulation

We compared the three policies on 1,000 trajectories of 100 steps each.
The initial belief was uniform. The movement attempt probability was
$p=0.2$ and the acoustic sensor accuracy was $q=0.8$.

### Reproduce the results

Run these commands from the repository root.

```bash
python -m experiments.monte_carlo
python -m experiments.analyze_monte_carlo
```

The second command reads the saved results. It can be run separately
to regenerate the statistics and the figure.

### How the policies were compared

Each seed from 43 through 1042 defines one scenario. Within a scenario,
all three policies share the target trajectory, potential acoustic
observations and random numbers used to break MAP ties. Each policy
only receives the measurements it selects.

When estimating the position, states whose posterior probabilities
are within $10^{-12}$ of the maximum are treated as tied. A shared
uniform random draw selects among the tied states. For sensor selection,
equal scores favor the distance sensor.

Accuracy is the fraction of time steps at which the estimated position
equals the true position. Each trajectory contributes one accuracy
value per policy. The longest side error is the largest number of
consecutive steps for which the estimated and true positions have
opposite signs.

### Results

| Metric | Greedy MI | Alternating | Greedy MAP |
|---|---:|---:|---:|
| Mean accuracy | 50.10% | 85.29% | 80.02% |
| Standard deviation of accuracy (percentage points) | 4.87 | 6.82 | 28.55 |
| Median accuracy | 50% | 87% | 94% |
| Mean expected accuracy | 50.00% | 85.13% | 80.13% |
| Mean mutual information (bits per step) | 0.7567 | 0.5959 | 0.7534 |
| Mean posterior entropy (bits) | 1.0000 | 0.5997 | 0.7303 |
| Distance sensor usage | 100.00% | 50.00% | 90.94% |
| Mean longest side error (steps) | 5.92 | 3.25 | 15.71 |

![Accuracy distributions and paired differences](../results/figures/monte_carlo.png)

The left panel shows the distribution of trajectory accuracy. In the
right panel, each point gives the differences between Alternating and
Greedy MI on one shared trajectory. The red marker shows the mean.

Alternating achieved higher accuracy and lower mean mutual information
than Greedy MI on all 1,000 trajectories. Each policy evaluates mutual
information under its own predicted belief, which depends on its past
sensor choices. These results show that maximizing immediate information
gain does not guarantee the highest tracking accuracy.

### Paired comparisons

For each trajectory, we subtracted the accuracy of the second policy
from that of the first. We used the sample standard deviation of these
differences, $s_D$, to estimate a 95% confidence interval for the mean
difference.

$$
\bar D \pm 1.96 \frac{s_D}{\sqrt{1000}}
$$

Differences and intervals are in percentage points. The intervals
describe Monte Carlo uncertainty in the mean for each comparison.

| Comparison | Mean difference | Approx. 95% interval | Wins | Ties | Losses |
|---|---:|---:|---:|---:|---:|
| Alternating − Greedy MI | +35.191 | [34.683, 35.699] | 1,000 | 0 | 0 |
| Greedy MAP − Greedy MI | +29.926 | [28.134, 31.718] | 857 | 2 | 141 |
| Alternating − Greedy MAP | +5.265 | [3.550, 6.980] | 277 | 10 | 713 |

### Tracking reliability

| Number of trajectories | Greedy MI | Alternating | Greedy MAP |
|---|---:|---:|---:|
| Perfect tracking | 0 | 0 | 104 |
| Zero accuracy | 0 | 0 | 23 |
| Accuracy below 50% | 448 | 0 | 143 |
| At least 50 consecutive side errors | 0 | 0 | 116 |
| At least 90 consecutive side errors | 0 | 0 | 62 |

Greedy MAP beat Alternating on 713 trajectories by an average of
8.38 percentage points. Alternating won on 277 trajectories by an
average of 40.57 points. These larger margins explain why Alternating
achieved higher mean accuracy even though Greedy MAP won more often.

### Data

- [Per-trajectory metrics](../results/tables/monte_carlo_runs.csv)
- [Summary statistics](../results/tables/monte_carlo_summary.csv)
- [Paired comparisons](../results/tables/paired_comparisons.csv)
- [Trajectory statistics](../results/tables/trajectory_statistics.csv)

## 4. Sensitivity analysis

We varied the movement attempt probability $p$ and acoustic accuracy
$q$ to see when the preferred sensor and the ranking of policies change.

| Parameter | Values |
|---|---|
| Movement probability | 0.05, 0.10, 0.20, 0.40, 0.60 |
| Acoustic accuracy | 0.50, 0.60, 0.70, 0.80, 0.87, 0.88, 0.90, 0.95, 0.99, 1.00 |
| Trajectories per setting | 1,000 |
| Steps per trajectory | 100 |
| Seeds | 1043–2042 |

The same 1,000 seeds were reused across the 50 settings. This gives
50,000 scenario evaluations and 150,000 policy results. Changing the
movement probability can change the trajectory generated from a given
seed. The default setting also appears in this grid, with a different
set of seeds from Section 3.

### Reproduce the results

```bash
python -m experiments.sensitivity
python -m experiments.plot_sensitivity
```

The plotting command only reads the saved sensitivity summary.

### Tracking accuracy

![Mean tracking accuracy across the parameter grid](../results/figures/sensitivity_accuracy.png)

Each cell gives the mean tracking accuracy in percent. All three
panels use the same color scale. The columns represent the tested
values of $q$, which are unevenly spaced.

At $q=0.80$, Alternating achieved 85.07% accuracy at $p=0.20$, compared
with 78.18% for Greedy MAP. At $p=0.60$, Greedy MAP achieved 74.49%
and Alternating achieved 66.90%. The ranking therefore depends on
target mobility.

### Sensor selection and policy ranking

![Highest observed mean accuracy and Greedy MI sensor usage](../results/figures/sensitivity_policies.png)

The upper panel identifies the highest observed mean accuracy using
unrounded values. MI denotes Greedy MI, ALT denotes Alternating, and
MAP denotes Greedy MAP. The nine ties are between the two greedy
policies.

| Highest observed mean accuracy | Settings |
|---|---:|
| Alternating | 24 |
| Greedy MAP | 15 |
| Greedy MI | 2 |
| Tie | 9 |

The ranking is descriptive. In the two settings where Greedy MI ranked
first alone, its margins over Greedy MAP were only 0.009 and 0.010
percentage points. Such small differences should be interpreted with
caution.

### When does Greedy MI use only distance measurements?

Let $H_2$ denote binary entropy in bits. With a uniform initial belief,
Greedy MI selects distance first. As long as only distances have been
observed, the belief remains symmetric and the acoustic sensor provides
$1-H_2(q)$ bits.

After a distance measurement, the smallest entropy of the next distance
occurs at distance 1 or 5. At either boundary the probabilities of the
two possible distances are $1-p/2$ and $p/2$. Because the distance sensor
is deterministic, this entropy is also its mutual information.

Greedy MI therefore continues to select distance whenever

$$
H_2(p/2) \geq 1-H_2(q).
$$

The red line in the lower panel separates the tested settings that
satisfy this condition on the left from those in which an acoustic
measurement can be selected on the right. Greedy MI used only distance
measurements in all 28 settings satisfying the condition. Acoustic
measurements were observed in each of the other 22 settings.

At $p=0.20$, increasing $q$ from 0.87 to 0.88 crossed the theoretical
threshold of approximately 0.8794. Acoustic usage rose from 0% to
2.292% of time steps, and mean Greedy MI accuracy rose from 49.671%
to 71.896%. Occasional side measurements can influence later estimates
because the filter retains information from previous observations.

### Symmetry check

At $q=0.50$, the acoustic measurement is independent of the target's
side. Across all five movement probabilities and 1,000 seeds, the three
policies agreed on the length of the longest wrong-side interval for
every matched scenario. Their position accuracies can still differ
because the policies observe distance at different times.

### Data

- [Per-trajectory sensitivity results](../results/tables/sensitivity_runs.csv)
- [Sensitivity summary](../results/tables/sensitivity_summary.csv)