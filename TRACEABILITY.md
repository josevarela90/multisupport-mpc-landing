# Traceability matrix

Each quantitative result of the manuscript, the data that support it and the script that recomputes it. "Checked"
says how the recomputed value is compared with the manuscript.

## Figures

| result | data file (columns) | script, function | checked |
|---|---|---|---|
| Fig. 1, overview schematic | none (diagram); image `figures/fig1_overview.png` | not applicable | not applicable |
| Fig. 2, success vs deck information | `exp1_free_approach.csv` (motion, information, controller, case, settled, rebound_m) | `figures.py`, `fig2_information` | identical pixels at 300 dpi |
| Fig. 3, lowest support after first contact | `exp1_lowest_support_timeseries.csv` (all); `exp1_free_approach.csv` (t_first_contact_s, settled, rebound_m) | `figures.py`, `fig3_all_runs` | identical pixels at 300 dpi |
| Fig. 4, rendered frames of experiment 1, case 50 | image `figures/fig4_case_frames.png`; outcomes in `exp1_free_approach.csv` (case 50) | not reproducible (simulator render), see LIMITATIONS.md | first-contact times and outcomes match the data |
| Fig. 5, solve rate and IP iterations | `solve_time_benchmark.csv` (controller, solve_time_ms, cold_start); `solve_time_profile.csv` (controller, qps, ip_iterations_per_qp) | `figures.py`, `fig5_solve_time` | identical pixels at 300 dpi |
| Fig. 6, experiment 4 success | `exp4_delay_compensation.csv` (motion, information, controller, solve_time, case, settled, rebound_m) | `figures.py`, `fig6_two_rate` | identical pixels at 300 dpi |

## Tables

| result | data file | script, function | checked |
|---|---|---|---|
| Table 1, parameters | none (inputs of the method) | not applicable | not applicable |
| Table 2, paired success tests H1, H2, I1-I3, E1, P1, C1, C2, HW1, HW2, L1-L3 (counts, Newcombe interval, Holm p) | `exp1_free_approach.csv`, `exp2_planned_approach.csv`, `exp3_hard_separation.csv`, `exp3_latency_loop.csv` | `tables.py`, `table2` | `verify.py`, every cell |
| Table 3, experiment 1 success (Wilson interval) and median impact speed | `exp1_free_approach.csv` | `tables.py`, `table3` | `verify.py`, every cell |
| Table 4, plans near contact (separation residual, complementarity excess, defect) | `exp3_hard_separation.csv` | `tables.py`, `table4` | `verify.py`, every cell |
| Table 5, solve-time model (fit statistics and coefficients) | `solve_time_calibration.csv` | `tables.py`, `table5` (least-squares refit) | `verify.py`, every cell |
| Table 6, experiment 4 tests R1-R3, D1-D3, M1, S1, S2 and descriptive pairs | `exp4_delay_compensation.csv` | `tables.py`, `table6` | `verify.py`, every cell |
| Table 7, experiment 4 outcomes and modeled solve time | `exp4_delay_compensation.csv` | `tables.py`, `table7` | `verify.py`, every cell |
| Table 8, post hoc settling and impact-speed comparisons | `exp4_delay_compensation.csv` | `tables.py`, `table8` | `verify.py`, every cell |
| Table 9, measured solve time and ablation A1-A4 | `exp4_delay_compensation.csv` | `tables.py`, `table9` | `verify.py`, every cell |

## Statements in the text (`claims.py`, each checked against its wording)

| section | statement | data file |
|---|---|---|
| Abstract | MULTI-CI more successful than MULTI-LCP at all three imperfect-information levels, both motions | `exp1_free_approach.csv` |
| Abstract, Results | about half of the warm-started MULTI-CI solves exceed 20 ms; TRACK and POINT-LCP none; MULTI-LCP a minority | `solve_time_benchmark.csv` |
| Results | MULTI-CI cold start more than ten times longer than any other controller | `solve_time_benchmark.csv` |
| Abstract | with modeled solve time, MULTI-CI fewer successes than MULTI-LCP and TRACK in both latency campaigns | `exp3_latency_loop.csv` |
| Abstract, Results | MULTI-CI-DC and MULTI-CI-2R within four landings of the paused result | `exp4_delay_compensation.csv` |
| Results, exp. 1 | H3 Holm p = 0.007, H4 Holm p = 0.073 | `exp1_free_approach.csv` |
| Discussion | impact cost lowered TRACK impact speed in nearly every pair (p < 0.001) | `exp1_free_approach.csv` |
| Discussion | bilevel controllers reach the deck a quarter to a third of a second earlier; MULTI-LCP at least 4x failures after contact | `exp1_free_approach.csv` |
| Experimental setup | irregular deck peak roll 4.8 to 21.3 deg | `exp1_free_approach.csv` (deck_peak_roll_deg) |
| Results, exp. 2 | MULTI-CI more successes than MULTI-LCP in all nine conditions | `exp2_planned_approach.csv` |
| Results, exp. 2 | P2 Holm p = 0.010, 0.004, 0.056 | `exp2_planned_approach.csv` |
| Results, exp. 2 | more successes than TRACK at 4 and 6 m/s cruise | `exp2_planned_approach.csv` |
| Results, exp. 3 | late solves below 0.1 % (TRACK) and 8 % (MULTI-LCP) | `exp3_latency_loop.csv` |
| Results, exp. 3 | TRACK and MULTI-LCP lose at most five landings to latency | `exp3_latency_loop.csv` |
| Results, exp. 3 | MULTI-CI median modeled solve time near 20 ms, 95th percentile above 40 ms | `exp3_latency_loop.csv` |
| Results, exp. 3 | solve-time model within 1 ms (within 6 ms for MULTI-CI) | `solve_time_calibration.csv` |
| Discussion | MULTI-CI model RMSE 33 ms; three solves of 0.5 to 0.9 s; 3 ms without them | `solve_time_calibration.csv` |
| Results, checks | most solves reach the SQP iteration limit | `convergence_iteration_limit.csv` |
| Results, exp. 4 | compensated MULTI-LCP gains 1 and 8 landings; TRACK does not gain | `exp4_delay_compensation.csv` |
| Results, exp. 4 | POINT-LCP 31 and 40 successes | `exp4_delay_compensation.csv` |
| Results, exp. 4 | MULTI-CI-DC modeled solve time at most 22 ms; measured at most 29 ms | `exp4_delay_compensation.csv` |
| Results, exp. 4 | most unsuccessful runs of compensated controllers and TRACK settled with a rebound | `exp4_delay_compensation.csv` |
| Results, exp. 4 | median settling gain 0.08 to 0.30 s; impact-speed increase at most 0.02 and 0.08 to 0.10 m/s | `exp4_delay_compensation.csv` |
| Results, exp. 4 | vs POINT-LCP at least 48 of 64 pairs; reductions 0.29 to 0.42 m/s | `exp4_delay_compensation.csv` |
| Results, exp. 4 | measured solve time changes every success count by at most five | `exp4_delay_compensation.csv` |
| Results, exp. 4 | ablation counts 21/17, 31/43, 39/48, 9/11 | `exp4_delay_compensation.csv` |
| Discussion | development cases: t_d 8/10/12 within three; contact-free and t_d 10 ms about a quarter fewer | `exp4_development_cases.csv` |
| Results, checks | contact mismatch: MULTI-CI 43 to 51, MULTI-LCP 17 to 31, all Holm p < 0.001 | `robustness_contact_mismatch.csv` |
| Results, checks | rebound limit 0.5, 1, 3 cm: conclusions of H1, P1, C1, C2 unchanged; H2 and H4 significant only at 1 cm | `exp1_free_approach.csv`, `exp2_planned_approach.csv` |
| Results, checks | feasibility rollout deviations (0.6 cm, 0.02 m/s, 0.010 rad; 3.5 cm, 0.12 m/s, 0.075 rad; by outcome) | `feasibility_rollout.csv`, `exp1_free_approach.csv` |
| Discussion | energy gains: bilevel only below the deck, well under 1 %; MULTI-CI about 1 % above; replays reproduced | `energy_audit.csv` |
| Discussion | single-step model: energy gain in 4 of 1230 impacts, up to 19 % | `impact_energy_single_step.csv` |

## Statements not reproduced from data in this package

| statement | reason |
|---|---|
| Plant restitution 0.50 at 0.5, 1.0, 1.5 m/s and 0.43 to 0.53 over the grid (Experimental setup) | characterization of the simulated plant contact, obtained by drop tests in the simulator; a property of the simulation model, not of the experiments |
| Simulation and solver parameters (Table 1 and the method sections) | inputs of the method, stated in the manuscript |
| The paused rerun of the feasibility diagnostic reproduced the outcomes of experiment 1 | requires the simulator; the rollout deviations themselves are in `feasibility_rollout.csv` |
