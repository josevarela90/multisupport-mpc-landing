# Limitations

## Not included

| item | effect on reproducibility |
|---|---|
| Controller, solver and simulation code (MPC formulations, contact solvers, simulation harness and scene) | The runs cannot be re-simulated from this repository. Every statistic, table, figure and text value computed from the runs can be recomputed and checked. The article describes the formulations, parameters (Table 1) and protocol. |
| Per-case scenario definitions (deck motion realizations, random seeds, initial perturbations) | Only needed to re-simulate. The sampling distributions are stated in the article. |
| Full per-step logs (state, inputs, impulses, solver status of every control step) | None for the reported analyses; only the lowest-support height is used by a figure and is included. |
| Fig. 4 (rendered frames of one case) | A simulator render; it cannot be regenerated from the data. The image is in `figures/`, and its first-contact times and outcomes (MULTI-LCP rebound of 8 cm, the others land successfully) are in `exp1_free_approach.csv` (sinusoidal, noisy_estimate, case 50). |
| Fig. 1 (overview) | A schematic, not a data figure; the image is in `figures/`. |
| Plant drop-test restitution values | A property of the simulated plant, stated in the article with the scene parameters (`solref`, `solimp`, `condim`). |

## Other limitations

- Solve times depend on the processor; the measured values belong to the benchmark machine described in the article.
  The solve-time model coefficients (Table 5) are refitted here from the recorded solves, not remeasured.
- The tables of the article round values; `verify.py` compares at the printed precision.
- The 64 development cases (`exp4_development_cases.csv`) are separate from the reported cases and support only the
  Discussion statements about tuning; they are not part of any test.
- Column names were made self-explanatory for this release and differ from the internal names used during the study.
  Values were not modified; the export only selected columns and renamed labels.
