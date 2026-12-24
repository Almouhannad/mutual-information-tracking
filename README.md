# Does Maximizing Mutual Information Always Lead to Better Tracking Accuracy?

This project compares three sensor selection policies in a ten-state hidden Markov model. A perfect distance sensor leaves the target's side ambiguous. A noisy acoustic sensor helps resolve that ambiguity.

At the default settings, alternating between the two sensors achieved **85.29%** mean tracking accuracy. Selecting the sensor with the highest immediate mutual information achieved **50.10%**. Alternating was more accurate and had lower mean mutual information on all 1,000 paired trajectories.

[Read the report (PDF)](report/main.pdf) | [LaTeX source](report/main.tex) | [Experiments and data](experiments/README.md) | [Reproduction instructions](#reproduce-the-results)

## Tracking model

A target moves among ten ordered positions.

$$
\mathcal{X} = \{-5,-4,-3,-2,-1,1,2,3,4,5\}
$$

The origin is a reference point. The target can cross directly between $-1$ and $+1$. At each time step, it attempts to move with probability $p$ and chooses either direction with equal probability. An attempted move beyond a boundary leaves it in place.

Only one measurement is available at each step. The policy has to choose the sensor before it sees the reading.

| Sensor | What it measures | What remains uncertain |
|---|---|---|
| Distance | Exact distance from the origin | Which side of the origin the target occupies |
| Acoustic | Left or right, correct with probability $q$ | Distance and whether the reported sign is correct |

All policies use the same discrete Bayesian filter. It predicts the current position from the previous belief, then updates that prediction using the selected measurement. The estimate is a maximum a posteriori (MAP) position. A step counts as correct only if the estimate matches the true position, including its sign.

## Sensor selection criteria

For the current position $X$ and a candidate reading $Y$, mutual information is the expected reduction in uncertainty about the position.

$$
I(X;Y)=H(X)-H(X\mid Y)=H(Y)-H(Y\mid X)
$$

The [implementation of mutual information](tracking/information.py) uses the last expression. If $b$ is the predicted belief and $B_a$ is the observation matrix of sensor $a$, then $bB_a$ is the distribution of readings. The conditional entropy is the average entropy of the rows of $B_a$, weighted by $b$.

$$
I_a(b)=H(bB_a)-\sum_x b(x)H\bigl(B_a(x,\cdot)\bigr)
$$

Expected MAP accuracy is the probability of estimating the exact position correctly. The [calculation](tracking/metrics.py) forms the joint distribution of positions and readings. It then sums the largest entry in each reading column.

$$
C_a(b)=\sum_y\max_x \bigl[b(x)B_a(x,y)\bigr]
$$

## A one-step counterexample

With a uniform prior, an initial distance reading of 1 leaves equal probability on $-1$ and $+1$. After one prediction with $p=0.20$, the probabilities at positions $(-2,-1,+1,+2)$ are $(0.05,0.45,0.45,0.05)$. At $q=0.80$, the criteria select different sensors.

| Next measurement | Expected information gain | Expected exact-position accuracy |
|---|---:|---:|
| Distance | **0.469 bits** | 50% |
| Acoustic | 0.278 bits | **72%** |

Distance leaves two equally likely positions. The acoustic reading gives a side, and the target has a 90% chance of still being one unit from the origin. Combining those two pieces of information gives $0.8 \times 0.9 = 0.72$.

## Policies and results

The default experiment uses $p=0.20$, $q=0.80$, a uniform initial distribution and 100 steps per trajectory. Each policy receives the same underlying trajectory and potential sensor noise for a given seed.

| Policy | How it chooses | Mean accuracy | Mean MI per step | Distance usage |
|---|---|---:|---:|---:|
| Greedy MI | Largest expected reduction in entropy | 50.10% | 0.7567 bits | 100.00% |
| Alternating | Distance on even steps and acoustic on odd steps | **85.29%** | 0.5959 bits | 50.00% |
| Greedy MAP | Highest expected probability of a correct position estimate | 80.02% | 0.7534 bits | 90.94% |

![Accuracy distributions and paired differences between Alternating and Greedy MI](results/figures/monte_carlo.png)

Alternating improved accuracy over Greedy MI by **35.19 percentage points** on average. The approximate paired 95% confidence interval was **[34.68, 35.70]** percentage points. Each point in the right panel represents one shared trajectory. The policies evaluate information gain under their own predicted beliefs.

Greedy MAP beat Alternating on 713 trajectories, yet its mean accuracy was lower. It sometimes estimated the wrong side for long periods. In 116 of the 1,000 runs, at least 50 consecutive side estimates were wrong.

[See one trajectory with persistent side errors](results/figures/single_run.png)

## Sensitivity to motion and acoustic accuracy

The sensitivity experiment varies $p$ and $q$ over 50 settings. Greedy MI selected only the distance sensor in 28 settings. Under a uniform initial belief, the following condition guarantees this behavior, where $H_2$ is binary entropy in bits.

$$
H_2(p/2) \geq 1-H_2(q)
$$

At $p=0.20$, increasing $q$ from 0.87 to 0.88 crossed the theoretical threshold. Mean Greedy MI accuracy rose from 49.67% to 71.90%.

![Highest observed mean accuracy and Greedy MI acoustic usage](results/figures/sensitivity_policies.png)

MI, ALT and MAP denote Greedy MI, Alternating and Greedy MAP. The upper panel ranks unrounded sample means. A tie indicates equal highest means. The red line in the lower panel separates the tested settings where the condition holds on the left from those where acoustic selection is possible on the right. The grid uses equally spaced columns for unevenly spaced values of $q$.

[Compare all three accuracy maps](results/figures/sensitivity_accuracy.png)

## Reproduce the results

Run the following commands from the repository root with Conda installed. The direct dependency versions are listed in [environment.yml](environment.yml).

```bash
conda env create -f environment.yml
conda activate mi-tracking
```

For an existing environment, run `conda env update -n mi-tracking -f environment.yml` and activate it.

### Explore the saved results

These commands read the committed CSV files and regenerate the Monte Carlo analysis and sensitivity figures. They do not simulate new trajectories.

```bash
python -m experiments.analyze_monte_carlo
python -m experiments.plot_sensitivity
```

### Run all experiments

```bash
python -m experiments.sensor_comparison
python -m experiments.single_run
python -m experiments.monte_carlo
python -m experiments.analyze_monte_carlo
python -m experiments.sensitivity
python -m experiments.plot_sensitivity
```

The simulation commands write to `results/tables/` and `results/figures/`. The final sensitivity sweep evaluates 50,000 combinations of a seed and a parameter setting.

| Experiment | Seeds | Purpose |
|---|---|---|
| Sensor comparison | No random sampling | Compare the two objectives exactly |
| Single run | 42 | Inspect a 100-step trajectory |
| Monte Carlo | 43-1042 | Compare policies on 1,000 shared trajectories |
| Sensitivity | 1043-2042 | Reuse the same 1,000 seeds at each of 50 settings |

Motion, acoustic noise and MAP tie-breaking use separate random streams. Posterior probabilities within $10^{-12}$ of the maximum are treated as tied. Each policy uses the same random draw at a given step to break such ties. Equal sensor scores favor distance.

## Repository guide

| Location | Contents |
|---|---|
| [tracking/](tracking/) | Motion model, sensors, Bayesian filter, information measures, policies and simulation |
| [experiments/](experiments/) | Reusable experiment scripts and plotting code |
| [results/tables/](results/tables/) | Per-trajectory records, summaries and paired comparisons |
| [results/figures/](results/figures/) | PNG previews and vector PDF figures |
| [report/](report/) | LaTeX source and compiled PDF report |

## Disclosure of AI use

I formulated the core mathematical models largely by hand. I used ChatGPT to prototype and simplify the Python code, build reusable experiment and plotting scripts, check derivations and help draft and edit the report from my notes and conclusions. I ran the experiments locally, reviewed the mathematics and code for correctness, and verified the reported values and figures against the saved results. I take responsibility for the final work.

Multimodal Sensor Fusion and Navigation | Pázmány Péter Catholic University