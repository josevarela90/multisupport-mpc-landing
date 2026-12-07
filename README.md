<h1 align="center">Landing on a Moving Deck</h1>

<p align="center">
  <b>Data and reproduction kit for multi-support contact-implicit MPC</b><br>
  <sub>Supplementary data of <i>Multi-Support Contact-Implicit MPC for Impact-Aware Multirotor Landing on Moving Platforms</i></sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tables-1077%2F1077%20cells%20reproduced-2ea44f" alt="tables reproduced">
  <img src="https://img.shields.io/badge/text%20claims-33%2F33%20checked-2ea44f" alt="claims checked">
  <img src="https://img.shields.io/badge/simulator-MuJoCo-555555" alt="MuJoCo">
  <a href="https://youtu.be/--L5lBMkGhA"><img src="https://img.shields.io/badge/video-YouTube-FF0000?logo=youtube&logoColor=white" alt="Video on YouTube"></a>
</p>

<p align="center">
  <img src="figures/fig1_overview.png" width="360" alt="Overview: support impulses on the moving deck and controller structure">
</p>

This repository contains the data and analysis scripts behind every quantitative result of the article: Tables 2 to 9,
Figures 2, 3, 5 and 6, and the numerical statements in the text. Each script compares its output with the printed
article, so a reader can check that the reported numbers follow from the data.

### Simulation video

<p align="center">
  <a href="https://youtu.be/--L5lBMkGhA" title="Watch the simulation video on YouTube">
    <img src="figures/video_thumbnail.png" width="720" alt="Simulation video on YouTube: multirotor landing on a moving deck">
  </a><br>
  <sub>Click the image to watch the MuJoCo simulations on YouTube: <a href="https://youtu.be/--L5lBMkGhA">youtu.be/--L5lBMkGhA</a></sub>
</p>

| | |
|---|---|
| Article | *Multi-Support Contact-Implicit MPC for Impact-Aware Multirotor Landing on Moving Platforms* |
| Video | [youtu.be/--L5lBMkGhA](https://youtu.be/--L5lBMkGhA) (MuJoCo simulations) |
| Contents | 15 CSV files (per-run outcomes and solve-time measurements), 5 Python scripts, documentation |
| Size | about 8 MB |
| Requirements | Python 3.9 or later, NumPy, Matplotlib |
| License | data and figures: CC BY 4.0 (`LICENSE-DATA`); scripts: MIT (`LICENSE`) |

---

## Contents

1. [Study summary](#1-study-summary)
2. [Quick start](#2-quick-start)
3. [Repository structure](#3-repository-structure)
   - [3a. Figures](#3a-figures)
4. [Controllers and conditions](#4-controllers-and-conditions)
5. [Outcome definitions](#5-outcome-definitions)
6. [Statistical methods](#6-statistical-methods)
7. [Data files](#7-data-files)
8. [Scripts](#8-scripts)
9. [Reproduction status](#9-reproduction-status)
10. [What is not included](#10-what-is-not-included)
11. [How the data were produced](#11-how-the-data-were-produced)
12. [License](#12-license)

---

## 1. Study summary

Impact-aware model predictive control (MPC) for multirotor landing has so far modeled a single frictionless contact
at the center of mass. The article extends it to four landing supports with friction on a moving deck. It compares two
formulations of the contact law:

- **bilevel (MULTI-LCP):** a linear complementarity problem (LCP) is solved inside the prediction model;
- **direct contact-implicit (MULTI-CI):** the contact impulses are decision variables under relaxed complementarity.

Both are compared with each other and with reduced-contact baselines in paired MuJoCo simulations. The deck moves
sinusoidally or irregularly, and the controller gets one of four levels of deck information. The study has four
experiments and several robustness checks:

| experiment | question | cases |
|---|---|---|
| 1, free approach | Which formulation lands more often when each controller chooses its own approach? | 64 per condition, 2 motions x 4 information levels |
| 2, common planned approach | Does the result hold when every controller tracks the same approach reference? | 64 per condition, 3 arrival speeds plus 3 cruise speeds x 2 arrival speeds |
| 3, separation and computation | Does it hold with hard separation constraints, and with the solve time in the loop? | 64 per condition |
| 4, delay compensation | Does delay compensation recover the landings lost to the solve time? | 64 new cases per motion |
| checks | contact mismatch, rebound limit, convergence, feasibility rollout, energy audit | as stated in the article |

Every comparison is paired: all controllers fly the same 64 cases of a condition, so a case number identifies the same
scenario across controllers.

## 2. Quick start

```bash
git clone https://github.com/bryansgue/moving-deck-landing.git
cd moving-deck-landing
pip install numpy matplotlib        # if not installed
bash run_all.sh
```

`run_all.sh` runs four steps, which can also be run one at a time from the repository root:

```bash
python3 scripts/tables.py     # recompute Tables 2-9                  -> results/tables/*.csv
python3 scripts/verify.py     # compare every printed cell with the recomputed value
python3 scripts/figures.py    # recompute Figures 2, 3, 5 and 6       -> results/figures/*.pdf
python3 scripts/claims.py     # recompute and check the numerical statements of the text
```

Expected end of the output:

```
1077 cells compared, 0 mismatches
0 of the claims above failed
```

`verify.py` and `claims.py` exit with status 1 if any value disagrees with the article. Figures use Liberation Serif when it is installed (as in the article); otherwise Matplotlib falls
back to another serif font. Only the glyphs change, not the data.

## 3. Repository structure

```
.
├── README.md               this file
├── LICENSE               MIT License (scripts)
├── LICENSE-DATA          CC BY 4.0 (data and figures)
├── TRACEABILITY.md         every figure, table and statement -> data file, columns, script
├── LIMITATIONS.md          what is not included, why, and alternatives
├── run_all.sh              runs the four scripts
├── data/                   15 CSV files (Section 7)
├── scripts/
│   ├── common.py           outcome definitions and statistical tests shared by all scripts
│   ├── tables.py           Tables 2-9
│   ├── verify.py           cell-by-cell comparison with expected/
│   ├── figures.py          Figures 2, 3, 5, 6
│   └── claims.py           numerical statements of the text
├── expected/               numeric cells of Tables 2-9 as printed in the article
├── figures/                PNG images of Figures 1-6 (Section 3a) and the video thumbnail
└── results/                created by the scripts (not versioned)
```

## 3a. Figures

Figures 2, 3, 5 and 6 are produced by `scripts/figures.py` from the data in this repository; Figures 1 and 4 are
copied from the article. Click an image to open it at full size.

<table>
  <tr>
    <td align="center" width="33%"><a href="figures/fig2_information.png"><img src="figures/fig2_information.png" width="100%"></a><br><sub><b>Fig. 2</b> Experiment 1: successful landings vs deck information (sinusoidal, irregular)</sub></td>
    <td align="center" width="33%"><a href="figures/fig5_solve_time.png"><img src="figures/fig5_solve_time.png" width="100%"></a><br><sub><b>Fig. 5</b> Solve rate of every warm-started solve and interior-point iterations per QP</sub></td>
    <td align="center" width="33%"><a href="figures/fig6_two_rate.png"><img src="figures/fig6_two_rate.png" width="100%"></a><br><sub><b>Fig. 6</b> Experiment 4: successful landings with the solve time in the loop</sub></td>
  </tr>
</table>

<p align="center">
  <a href="figures/fig3_all_runs.png"><img src="figures/fig3_all_runs.png" width="80%"></a><br>
  <sub><b>Fig. 3</b> Experiment 1, every run that reached the deck: lowest support height after first contact (thin: each run, dark: did not settle; thick: median)</sub>
</p>

<p align="center">
  <a href="figures/fig4_case_frames.png"><img src="figures/fig4_case_frames.png" width="80%"></a><br>
  <sub><b>Fig. 4</b> Experiment 1, case 50 (sinusoidal, noisy estimate): frames aligned on first contact; MULTI-LCP rebounds 8 cm, the others land</sub>
</p>

<sub><b>Fig. 1</b> (top of this page): support impulses and gap on the moving deck, and controller structure.
Data behind each figure: <code>TRACEABILITY.md</code>.</sub>

## 4. Controllers and conditions

### Controllers

All controllers share the reference, the landing cost and the supervisor. They differ in the contact model inside the
prediction.

| name | contact model in the prediction | role |
|---|---|---|
| `TRACK-NOM` | none (free flight), no impact cost | auxiliary baseline: platform-tracking MPC |
| `TRACK` | none (free flight), with impact cost | baseline: tracking MPC with impact cost |
| `POINT-LCP` | single frictionless contact point at the center of mass, closed-form impulse (bilevel) | single-point model |
| `MULTI-LCP` | four supports with friction, LCP solved inside the prediction (bilevel) | multi-support bilevel formulation |
| `MULTI-CI` | four supports with friction, impulses as decision variables under relaxed complementarity (direct) | multi-support direct formulation |
| `MULTI-CI-DC` | MULTI-CI at one rate with delay compensation and an interior-point iteration limit | experiment 4 |
| `MULTI-CI-2R` | MULTI-CI as planner plus a short-horizon controller at a second rate (two-rate) | experiment 4 |

Experiment 4 variants in the data:

| label | meaning |
|---|---|
| `MULTI-CI-paused` | MULTI-CI with the simulation paused during solves (reference) |
| `TRACK-comp`, `POINT-LCP-comp` | the same controller with the 10 ms delay compensation of the MULTI-CI-2R short-horizon controller (descriptive) |
| `MULTI-LCP-comp` | MULTI-LCP with the delay compensation and iteration limit of MULTI-CI-DC (test M1) |
| `MULTI-CI-limit-only` | ablation: iteration limit without delay compensation |
| `MULTI-CI-comp-only` | ablation: delay compensation without iteration limit |

### Deck motion (`motion`)

- `sinusoidal`: heave, roll and pitch each follow one sinusoid (two synthetic motion levels, random phases).
- `irregular`: each axis follows a sum of eight sinusoids drawn per case from a Pierson-Moskowitz spectral shape.

### Deck information (`information`)

| value | what the controller receives |
|---|---|
| `exact` | the true future deck motion |
| `measured_velocity` | the current deck pose and velocity (true values), extrapolated at constant velocity |
| `noisy_estimate` | pose samples at 30 Hz with 30 ms delay and Gaussian noise, filtered by constant-velocity Kalman filters and extrapolated at constant velocity |
| `frozen_pose` | the current deck pose, held constant over the horizon |

### Solve time in the loop (`loop`, `solve_time`)

| value | meaning |
|---|---|
| `paused` | simulation time stops during each solve (experiments 1, 2 and the checks) |
| `modeled` / `modeled_solve_time` | the plant advances during each solve by the time predicted by the solve-time model (Table 5) |
| `measured` | the plant advances by the measured wall-clock time of each solve |

## 5. Outcome definitions

These follow Section IV of the article and are implemented in `scripts/common.py`.

- **Settled** (`settled`): for 0.5 s, all four supports touch the deck (absolute gap below 5 mm). The speed of the
  vehicle center relative to the deck point beneath it stays below 0.1 m/s, the relative inclination below 5 deg and
  the relative angular rate below 0.5 rad/s.
- **Rebound** (`rebound_m`): largest height of the lowest support above the deck between first contact and the end of
  the run.
- **Successful landing** (`successful_landing`): settled with a rebound below 2 cm. The scripts recompute it from
  `settled` and `rebound_m`, so the rebound limit can be changed (used by the rebound-limit check).
- **Failure** (`fail_phase`, `failure`): the run ends at the first of these events:
  - deck contact by any part other than a support;
  - relative inclination above 35 deg while a support touches;
  - the vehicle center leaving the deck footprint after first contact;
  - 8 s without settling (never reached).

  `fail_phase` is `before_contact` or `after_contact` (relative to the first support contact). An unsuccessful
  run that settled with a rebound of 2 cm or more is counted as *Rebound* in Table 7.
- **Impact speed** (`impact_speed_mps`): largest deck-relative normal closing speed of the supports in the simulation
  step before first contact.
- **Settling time** (`settle_after_contact_s`): time from first contact to the start of the 0.5 s settled interval.
  For the settling metric, a run that did not settle counts as never settled (infinite time).

## 6. Statistical methods

Implemented in `scripts/common.py`, without external statistics packages.

- **Paired success comparisons:** exact two-sided McNemar test (binomial sign test on the discordant cases).
- **Settling and impact speed:** sign test on the paired cases, ties excluded.
- **Multiple comparisons:** Holm step-down correction within each prespecified family: H1-H4, I1-I3, E1, P1-P2, C1-C2,
  HW1-HW2, L1-L3, the four contact-mismatch tests, R1-R3, D1-D3, M1, S1-S2, and A1-A4 for the ablation. Table 8 uses
  one family per solve-time condition.
- **Intervals:** Wilson score interval (95 %) for proportions (Table 3); Newcombe method-10 interval for paired
  differences of proportions (Table 2).
- **Solve-time model (Table 5):** ordinary least squares,
  `t = g0 + g_SQP n_SQP + g_IP n_IP + g_GS n_GS + g_cold [cold start]`, fitted per controller on the recorded
  development solves.

Which comparisons are prespecified, which are post hoc and which are descriptive is stated in the article.

## 7. Data files

All files are UTF-8, comma separated, with a header row. Booleans are `True`/`False`; missing values are empty.
Units are in the column names (`_m`, `_s`, `_mps`, `_ms`, `_deg`, `_rad`).

### Common outcome columns

Files marked * contain these columns, one row per simulated run.

| column | type | description |
|---|---|---|
| `controller` | text | controller label (Section 4) |
| `case` | integer 0-63 | case number, the pairing key within a condition |
| `settled` | bool | run settled (Section 5) |
| `rebound_m` | float, m | rebound height |
| `successful_landing` | bool | settled and rebound below 0.02 m |
| `fail_phase` | text | `before_contact`, `after_contact` or empty |
| `failure` | text | failure event in words, or empty |
| `t_first_contact_s` | float, s | time of first support contact from the start of the run; empty if no contact |
| `impact_speed_mps` | float, m/s | impact speed; empty if no contact |
| `settle_after_contact_s` | float, s | settling time; empty if not settled |

### Files

**`exp1_free_approach.csv`** * (2560 rows). Experiment 1: 2 motions x 4 information levels x 5 controllers
(TRACK-NOM, TRACK, POINT-LCP, MULTI-LCP, MULTI-CI) x 64 cases. Supports Tables 2 and 3, Figures 2 and 3, and the
rebound-limit check.

| extra column | description |
|---|---|
| `motion`, `information` | condition |
| `deck_peak_roll_deg` | peak roll of the deck realization (irregular motion only) |

**`exp1_lowest_support_timeseries.csv`** (76657 rows). Figure 3: lowest support height above the deck every 20 ms
for all runs in both rows of the figure (sinusoidal motion with the noisy estimate, irregular motion with measured
velocity; 5 controllers x 64 cases each).

| column | description |
|---|---|
| `motion`, `information`, `controller`, `case` | run identifier, matches `exp1_free_approach.csv` |
| `t_s` | time from the start of the run, s |
| `lowest_support_height_m` | height of the lowest support above the deck, m (negative: inside the deck surface) |

**`exp2_planned_approach.csv`** * (2880 rows). Experiment 2, sinusoidal motion and noisy estimate. Supports Table 2
(P1, C1, C2), the P2 settling tests and the rebound-limit check.

| extra column | description |
|---|---|
| `sweep` | `arrival` (cruise 2 m/s, arrival speed varied) or `cruise` (cruise speed varied) |
| `cruise_speed_mps`, `arrival_speed_mps` | condition |

**`exp3_hard_separation.csv`** * (320 rows). Experiment 3, hard separation (sinusoidal, noisy estimate). Supports
Table 4 and tests HW1-HW2. The columns ending in `near_contact` are computed over the plans returned within 0.1 s
before or after first contact.

| extra column | description |
|---|---|
| `separation` | `none` (MULTI-LCP), `soft` (MULTI-CI), `hard` (MULTI-CI with hard separation constraints) |
| `sqp_warm_iteration_limit` | SQP iteration limit after a warm start (4 or 40) |
| `min_separation_residual_near_contact_mps` | worst separation residual w, m/s |
| `max_complementarity_excess_near_contact` | largest relaxed-complementarity excess |
| `max_defect_near_contact` | largest multiple-shooting defect |
| `solves_at_iteration_limit`, `solves` | number of solves that reached the iteration limit, and total |

**`exp3_latency_loop.csv`** * (768 rows). Experiment 3, latency campaign. Supports Table 2 (L1-L3) and the latency
statements.

| extra column | description |
|---|---|
| `motion`, `information` | sinusoidal with noisy estimate, or irregular with measured velocity |
| `loop` | `paused` or `modeled_solve_time` |
| `solve_time_median_ms`, `solve_time_p95_ms`, `solve_time_max_ms` | per-run statistics of the modeled solve time |
| `share_solves_over_20ms`, `solves` | share of solves exceeding the 20 ms period, and number of solves |

**`exp4_delay_compensation.csv`** * (2176 rows). Experiment 4 and its post hoc checks (measured solve time, ablation,
compensated baselines, POINT-LCP). Supports Tables 6 to 9 and Figure 6.

| extra column | description |
|---|---|
| `motion`, `information` | as in the latency campaign |
| `solve_time` | `paused`, `modeled` or `measured` |
| `solve_time_median_ms`, `solve_time_p95_ms`, `solve_time_max_ms` | per-run solve-time statistics (for MULTI-CI-2R: planner) |
| `short_horizon_solve_time_median_ms`, `short_horizon_solve_time_max_ms` | MULTI-CI-2R short-horizon controller |

**`exp4_development_cases.csv`** * (576 rows). The 64 development cases of experiment 4, separate from the reported
cases. They support only the Discussion statements on tuning (delay value, state prediction).

| extra column | description |
|---|---|
| `variant` | controller and setting, e.g. `MULTI-CI-2R, t_d=10 ms, LCP prediction` |

**`robustness_contact_mismatch.csv`** * (768 rows). Contact-mismatch check: plant restitution or friction changed,
prediction model unchanged (sinusoidal, noisy estimate, paused).

| extra column | description |
|---|---|
| `plant_parameter` | `restitution` or `friction` |
| `plant_value` | value in the plant (nominal 0.5 for both) |

**`solve_time_benchmark.csv`** (3964 rows). Figure 5(a) and the benchmark statements: every solve of eight sequential
cases of experiment 1 (noisy estimate) per controller, on an otherwise idle machine.

| column | description |
|---|---|
| `controller`, `case` | run |
| `solve_time_ms` | measured wall-clock solve time |
| `cold_start` | True for the first solve of a run (no warm start) |

**`solve_time_profile.csv`** (32 rows). Figure 5(b): `controller`, `case`, `qps` (number of QPs solved) and
`ip_iterations_per_qp` (mean interior-point iterations per QP) for the same runs.

**`solve_time_calibration.csv`** (4778 rows). Table 5: development solves used to fit the solve-time model of each
controller (TRACK, MULTI-LCP, MULTI-CI, POINT-LCP, and the MULTI-CI-2R short-horizon controller).

| column | description |
|---|---|
| `controller`, `case` | run (development cases) |
| `solve_time_ms` | measured solve time |
| `sqp_iterations`, `ip_iterations`, `gs_sweeps` | regressors of the model |
| `cold_start` | regressor of the model |

**`convergence_iteration_limit.csv`** (256 rows). Convergence check: `solves` and `solves_at_iteration_limit` per run
of experiment 1 (sinusoidal, noisy estimate) for TRACK, POINT-LCP, MULTI-LCP and MULTI-CI.

**`feasibility_rollout.csv`** (128 rows). Feasibility rollout for MULTI-LCP and MULTI-CI in experiment 1 (sinusoidal,
noisy estimate). Each plan returned near contact was rolled out under the unrelaxed contact law. For each run, the
file gives the median over those plans of the maximum deviation over the horizon.

| column | description |
|---|---|
| `controller`, `case` | run |
| `plans_near_contact` | number of plans returned within 0.1 s of first contact (0: the run did not reach the deck) |
| `median_position_deviation_m`, `median_velocity_deviation_mps`, `median_attitude_deviation_rad` | deviations |

**`energy_audit.csv`** (1536 rows). Energy audit of the predicted trajectories of every solve of experiment 1 (POINT-LCP,
MULTI-LCP, MULTI-CI; both motions; four information levels).

| column | description |
|---|---|
| `motion`, `information`, `controller`, `case` | run |
| `impacts` | predicted impacts (a support with normal impulse above 1e-9 N s and pre-impulse closing speed above 0.1 m/s) |
| `gains_all_supports_above_deck` | impacts that gained deck-relative kinetic energy with every impulse-carrying support above the deck |
| `gains_with_support_below_deck` | impacts that gained energy with an impulse-carrying support below the deck |
| `replay_reproduced_run` | True if replaying the run reproduced its logged outcome |

**`impact_energy_single_step.csv`** (1 row). Single-step evaluation of the MULTI-LCP contact model on a static deck:
`oblique_impacts` (number of random oblique impacts), `impacts_gaining_energy`, `max_energy_ratio` (largest ratio of
post- to pre-impact kinetic energy).

## 8. Scripts

| script | reads | writes | purpose |
|---|---|---|---|
| `common.py` | `data/` | nothing | loading, outcome definitions, tests and intervals |
| `tables.py` | `data/` | `results/tables/table2..9_*.csv` | recompute Tables 2-9 at full precision |
| `verify.py` | `results/tables/`, `expected/` | nothing | format each value at the printed precision and compare it with the article |
| `figures.py` | `data/` | `results/figures/fig2,3,5,6_*.pdf` | recompute the data figures with the article's layout |
| `claims.py` | `data/` | nothing | recompute the numerical statements of the text and check each against its wording |

The scripts use only the Python standard library, NumPy and Matplotlib. They do not depend on the controller or
simulator code. `TRACEABILITY.md` maps every result of the article to its data, columns and script.

## 9. Reproduction status

Checked on the released version, starting from a fresh copy of the repository:

| result | status |
|---|---|
| Tables 2-9 | 1077 of 1077 printed cells reproduced exactly |
| Figures 2, 3, 5, 6 | identical pixel by pixel to the article figures at 300 dpi (with Liberation Serif) |
| Numerical statements of the text | 33 of 33 reproduced (`claims.py`) |
| Figure 1 | schematic, not a data figure (image in `figures/`) |
| Figure 4 | simulator render (image in `figures/`); its first-contact times and outcomes match `exp1_free_approach.csv`, case 50 |
| Table 1 | parameters of the method, not a result |

## 10. What is not included

- **Controller, solver and simulation code.** The data were produced with it, but it is not part of this release
  (see `LIMITATIONS.md`). Without it the runs cannot be re-simulated. Every result computed from the
  runs can still be recomputed and checked.
- **Scenario definitions** (deck motion realizations, random seeds, initial perturbations), which only the simulation
  needs. The sampling distributions are given in the article.
- **Full per-step logs.** Only the lowest-support height used by Figure 3 is included.
- **Figure 4** cannot be regenerated: it is a render of experiment 1, case 50 (sinusoidal motion, noisy estimate).
  The image is in `figures/`, and its first-contact times and outcomes are in `exp1_free_approach.csv`: MULTI-LCP
  settles with an 8 cm rebound, and the other controllers land successfully.
- **Plant drop-test values** (restitution 0.43 to 0.53), a property of the simulated plant described in the article.

## 11. How the data were produced

The runs were simulated in MuJoCo with a 2 ms step. Each controller ran at 50 Hz. Each condition used 64 randomized
cases, drawn from fixed seeds as specified before each campaign. The CSV files here were exported from the per-run
result files of those campaigns. The export only selected the columns used by the article, renamed the columns and
labels to the terms of the article, and translated internal failure codes into words; no values were changed.
`verify.py` and `claims.py` confirm that the exported data reproduce the article.

## 12. License

- Data (`data/`, `expected/`) and figures (`figures/`): [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/), see `LICENSE-DATA`.
- Scripts (`scripts/`, `run_all.sh`): MIT License, see `LICENSE`.
