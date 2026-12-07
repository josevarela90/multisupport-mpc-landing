#!/usr/bin/env python3
"""Checks that the tables recomputed by tables.py match the printed tables of the manuscript cell by cell.

expected/table*.csv hold the numeric cells of Tables 2-9 as printed in the manuscript (LaTeX markup removed). Every
recomputed value is formatted with the precision of the manuscript and compared as text.

    python3 scripts/tables.py && python3 scripts/verify.py
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results", "tables")
EXP = os.path.join(HERE, "..", "expected")
NAME = {"MULTI-CI": "MULTI-CI, uncomp.", "MULTI-CI-paused": "MULTI-CI, paused", "TRACK-comp": "TRACK, comp.",
        "MULTI-LCP-comp": "MULTI-LCP, comp.", "POINT-LCP-comp": "POINT-LCP, comp."}
nm = lambda c: NAME.get(c, c)
rd = lambda d, n: list(csv.reader(open(os.path.join(d, n)))) if d == EXP else list(csv.DictReader(open(os.path.join(d, n))))
fails = checked = 0


def cmp(table, got, exp):
    global fails, checked
    if len(got) != len(exp):
        print(f"BAD {table}: {len(got)} rows recomputed, {len(exp)} in the manuscript"); fails += 1; return
    for i, (g, e) in enumerate(zip(got, exp)):
        for j, (a, b) in ((j, x) for j, x in enumerate(zip(g, e)) if x[0] is not None):
            checked += 1
            if a != b:
                fails += 1; print(f"BAD {table} row {i + 1} cell {j + 1}: recomputed {a!r}, manuscript {b!r}")
    print(f"{'OK ' if not fails else '...'} {table}: {len(got)} rows")


def p3(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def p_exp4(p, le=False):
    if p == "":
        return "-"
    p = float(p)
    return "<0.001" if p < 0.001 else (f"{p:.3f}" if (p <= 0.05 if le else p < 0.05) else f"{p:.2f}")


F = float
# Table 2: paired success comparisons
T = [r for r in rd(RES, "table2_paired_tests.csv") if r["outcome"] == "success"]
cmp("Table 2", [[r["test"], None, r["versus"], r["multi_ci"], r["other"],
                 f"{F(r['diff_pp']):+.0f} [{F(r['diff_lo_pp']):.0f}, {F(r['diff_hi_pp']):.0f}]", p3(F(r["holm_p"]))] for r in T],
    [[e[0].replace("^\\dagger", "")] + e[1:] for e in rd(EXP, "table2.csv")])
# Table 3
cmp("Table 3", [[None, r["controller"]] + [x for mo in ("sinusoidal", "irregular") for x in (
    f"{F(r[mo + '_success_pct']):.0f} ({F(r[mo + '_wilson_lo_pct']):.0f}-{F(r[mo + '_wilson_hi_pct']):.0f})", f"{F(r[mo + '_median_impact_mps']):.2f}")]
    for r in rd(RES, "table3_exp1_success.csv")], rd(EXP, "table3.csv"))
# Table 4
f2 = lambda v: "0.00" if abs(v) < 5e-3 else f"{v:.2f}"
f3 = lambda v: "0" if v == 0 else f"{v:#.3g}".rstrip(".")
cmp("Table 4", [[r["controller"], None, r["iteration_limit"], r["successes"], r["runs_reaching_deck"], f2(F(r["w_median"])), f2(F(r["w_p10"])),
                 f2(F(r["w_worst"])), r["runs_within_eps"], f3(F(r["complementarity_excess_median"])), f3(F(r["defect_median"]))]
                for r in rd(RES, "table4_feasibility.csv")], rd(EXP, "table4.csv"))
# Table 5
R5 = rd(RES, "table5_solve_time_model.csv")
cmp("Table 5", [[r["controller"], r["solves"]] + [f"{F(r[k]):.1f}" for k in ("measured_median_ms", "measured_p95_ms", "modeled_median_ms", "modeled_p95_ms")]
                + [f"{F(r['measured_late_pct']):.0f}", f"{F(r['modeled_late_pct']):.0f}", f"{F(r['r2']):.3f}"] for r in R5]
    + [[r["controller"], f"{F(r['gamma_0']):.3f}", f"{F(r['gamma_sqp']):.3f}", f"{F(r['gamma_ip']):.4f}", f"{F(r['gamma_cold']):.2f}",
        f"{F(r['gamma_gs_per_1000']):.3f}"] for r in R5], rd(EXP, "table5.csv"))
# Table 6 (rows grouped by controller A as printed)
R6 = rd(RES, "table6_exp4_tests.csv")
order = [r for a in ("MULTI-CI-2R", "MULTI-CI-DC", "TRACK-comp", "MULTI-LCP-comp", "POINT-LCP-comp") for r in R6 if r["A"] == a]
cmp("Table 6", [[r["test"], r["motion"], nm(r["B"]), r["A_successes"], r["B_successes"], r["A_only"], r["B_only"], p_exp4(r["holm_p"], r["test"].startswith("S"))]
                for r in order], rd(EXP, "table6.csv"))
# Table 7


def t7(r, a, b):
    if r[a] == "":
        return "-"
    return f"{F(r[a]):.0f}" + (f" ({F(r[b]):.0f})" if r[b] != "" else "")


cmp("Table 7", [[nm(r["controller"]), r["motion"], r["successes"], r["rebound"], r["failed_before"], r["failed_after"],
                 t7(r, "solve_time_median_ms", "short_horizon_median_ms"), t7(r, "solve_time_max_ms", "short_horizon_max_ms")]
                for r in rd(RES, "table7_exp4_outcomes.csv")], rd(EXP, "table7.csv"))
# Table 8
p8 = lambda p: "-" if p == "" else ("<0.001" if F(p) < 0.001 else f"{F(p):.3f}")
cmp("Table 8", [[r["motion"], r["A"], nm(r["B"]), r["n_A"], r["n_B"], f"{F(r['median_diff_s']):+.2f}", p8(r["holm_p"]), f"{r['impact_lower']}:{r['impact_higher']}"]
                for r in rd(RES, "table8_exp4_settling.csv")], rd(EXP, "table8.csv"))
# Table 9 (sections in printed order)
R9 = rd(RES, "table9_exp4_posthoc.csv")
sec = [r for r in R9 if r["section"] == "measured vs modeled"] + [r for a in ("MULTI-CI-2R", "MULTI-CI-DC") for r in R9 if r["section"] == "measured solve time" and r["A"] == a]
ab = sorted([r for r in R9 if r["section"] == "ablation"], key=lambda r: (r["A"] != "MULTI-CI-limit-only", r["test"], r["motion"] != "sin."))
cmp("Table 9", [[r["test"], r["motion"], nm(r["B"].split(",")[0]), r["A_successes"], r["B_successes"],
                 r["A_only"], r["B_only"], p_exp4(r["holm_p"])] for r in sec + ab], rd(EXP, "table9.csv"))
print(f"{checked} cells compared, {fails} mismatches")
sys.exit(1 if fails else 0)
