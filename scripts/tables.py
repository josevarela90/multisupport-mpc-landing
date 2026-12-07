#!/usr/bin/env python3
"""Recomputes Tables 2-9 of the manuscript from data/*.csv and writes them to results/tables/*.csv.

    python3 scripts/tables.py
"""
import csv
import math
import os

import numpy as np

import common as K

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "tables")
CONDS = (("sinusoidal", "noisy_estimate", "sin."), ("irregular", "measured_velocity", "irr."))


def save(name, rows):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


# ------------------------------------------------------------------ Table 2: paired success comparisons of MULTI-CI
def table2():
    E1, E2, HW, LT = K.load("exp1_free_approach.csv"), K.load("exp2_planned_approach.csv"), K.load("exp3_hard_separation.csv"), K.load("exp3_latency_loop.csv")
    e1 = lambda mo, info, c: K.by_case(E1, motion=mo, information=info, controller=c)
    fams = []
    # H1-H4 (one family; H3 settling and H4 impact speed are reported in the text)
    X, T = e1("sinusoidal", "noisy_estimate", "MULTI-CI"), e1("sinusoidal", "noisy_estimate", "TRACK")
    h3 = K.paired_settle(X, T); h4 = K.paired_impact(X, T)[:2]
    fams.append([("H1", "sinusoidal, noisy est.", "MULTI-LCP", X, e1("sinusoidal", "noisy_estimate", "MULTI-LCP")),
                 ("H2", "sinusoidal, noisy est.", "POINT-LCP", X, e1("sinusoidal", "noisy_estimate", "POINT-LCP")),
                 ("H3", "settling", "TRACK", h3), ("H4", "impact speed", "TRACK", h4)])
    fams.append([("I1", "irregular, meas. vel.", "MULTI-LCP", e1("irregular", "measured_velocity", "MULTI-CI"), e1("irregular", "measured_velocity", "MULTI-LCP")),
                 ("I2", "irregular, noisy est.", "MULTI-LCP", e1("irregular", "noisy_estimate", "MULTI-CI"), e1("irregular", "noisy_estimate", "MULTI-LCP")),
                 ("I3", "irregular, meas. vel.", "TRACK", e1("irregular", "measured_velocity", "MULTI-CI"), e1("irregular", "measured_velocity", "TRACK"))])
    fams.append([("E1", "irregular, exact", "MULTI-LCP", e1("irregular", "exact", "MULTI-CI"), e1("irregular", "exact", "MULTI-LCP"))])
    e2 = lambda sw, vc, va, c: K.by_case(E2, sweep=sw, cruise_speed_mps=vc, arrival_speed_mps=va, controller=c)
    P = [(f"P1", f"2, {va}", "MULTI-LCP", e2("arrival", "2.0", va, "MULTI-CI"), e2("arrival", "2.0", va, "MULTI-LCP")) for va in ("0.25", "0.5", "1.0")]
    P += [(f"P2", f"2, {va} (settling)", "TRACK", K.paired_settle(e2("arrival", "2.0", va, "MULTI-CI"), e2("arrival", "2.0", va, "TRACK"))) for va in ("0.25", "0.5", "1.0")]
    fams.append(P)
    Cf = [("C1", f"{vc[0]}, {va}", "MULTI-LCP", e2("cruise", vc, va, "MULTI-CI"), e2("cruise", vc, va, "MULTI-LCP")) for vc in ("2.0", "4.0", "6.0") for va in ("0.25", "1.0")]
    Cf += [("C2", f"6, {va}", "TRACK", e2("cruise", "6.0", va, "MULTI-CI"), e2("cruise", "6.0", va, "TRACK")) for va in ("0.25", "1.0")]
    fams.append(Cf)
    hw = lambda c, sep, lim: K.by_case(HW, controller=c, separation=sep, sqp_warm_iteration_limit=lim)
    fams.append([("HW1", "limit 40", "MULTI-LCP", hw("MULTI-CI", "hard", 40), hw("MULTI-LCP", "none", 40)),
                 ("HW2", "limit 4", "MULTI-LCP", hw("MULTI-CI", "hard", 4), hw("MULTI-LCP", "none", 4))])
    lt = lambda mo, info, c: K.by_case(LT, motion=mo, information=info, loop="modeled_solve_time", controller=c)
    fams.append([("L1", "sin., noisy", "MULTI-LCP", lt("sinusoidal", "noisy_estimate", "MULTI-CI"), lt("sinusoidal", "noisy_estimate", "MULTI-LCP")),
                 ("L2", "irr., meas.", "MULTI-LCP", lt("irregular", "measured_velocity", "MULTI-CI"), lt("irregular", "measured_velocity", "MULTI-LCP")),
                 ("L3", "irr., meas.", "TRACK", lt("irregular", "measured_velocity", "MULTI-CI"), lt("irregular", "measured_velocity", "TRACK"))])
    rows = []
    for fam in fams:
        stats = []
        for t in fam:
            if len(t) == 5:
                n1, n2, b, c = K.paired_success(t[3], t[4]); a = sum(K.success(t[3][k]) and K.success(t[4][k]) for k in range(64))
                lo, hi = K.newcombe_paired(a, b, c, 64 - a - b - c)
                stats.append(dict(test=t[0], condition=t[1], versus=t[2], outcome="success", multi_ci=n1, other=n2, only_multi_ci=b, only_other=c,
                                  diff_pp=100 * (b - c) / 64, diff_lo_pp=100 * lo, diff_hi_pp=100 * hi, p=K.binom2(b, c)))
            else:
                b, c = t[3]
                stats.append(dict(test=t[0], condition=t[1], versus=t[2], outcome="settling" if "settl" in t[1] or t[0] in ("H3", "P2") else "impact",
                                  multi_ci="", other="", only_multi_ci=b, only_other=c, diff_pp="", diff_lo_pp="", diff_hi_pp="", p=K.binom2(b, c)))
        for s, pa in zip(stats, K.holm([s["p"] for s in stats])):
            s["holm_p"] = pa; rows.append(s)
    return save("table2_paired_tests.csv", rows)


# ------------------------------------------------------------------ Table 3: experiment 1 success and impact speed
def table3():
    E1 = K.load("exp1_free_approach.csv"); rows = []
    for info in ("exact", "measured_velocity", "noisy_estimate", "frozen_pose"):
        for c in ("TRACK-NOM", "TRACK", "POINT-LCP", "MULTI-LCP", "MULTI-CI"):
            row = dict(information=info, controller=c)
            for mo in ("sinusoidal", "irregular"):
                D = list(K.by_case(E1, motion=mo, information=info, controller=c).values())
                k = sum(K.success(r) for r in D); lo, hi = K.wilson(k, 64)
                v = [K.num(r["impact_speed_mps"]) for r in D if r["impact_speed_mps"] != ""]
                row.update({f"{mo}_success_pct": 100 * k / 64, f"{mo}_wilson_lo_pct": 100 * lo, f"{mo}_wilson_hi_pct": 100 * hi,
                            f"{mo}_median_impact_mps": float(np.median(v))})
            rows.append(row)
    return save("table3_exp1_success.csv", rows)


# ------------------------------------------------------------------ Table 4: plans near contact, hard separation
EPS_W = 0.01      # tolerance epsilon_w of the hard separation constraints [m/s]


def table4():
    HW = K.load("exp3_hard_separation.csv"); rows = []
    for c, sep, lim in (("MULTI-LCP", "none", "4"), ("MULTI-LCP", "none", "40"), ("MULTI-CI", "soft", "4"), ("MULTI-CI", "hard", "4"), ("MULTI-CI", "hard", "40")):
        D = list(K.by_case(HW, controller=c, separation=sep, sqp_warm_iteration_limit=lim).values())
        Cw = [r for r in D if r["t_first_contact_s"] != ""]
        w = np.array([float(r["min_separation_residual_near_contact_mps"]) for r in Cw])
        rows.append(dict(controller=c, separation=sep, iteration_limit=lim, successes=sum(K.success(r) for r in D), runs_reaching_deck=len(Cw),
                         w_median=float(np.median(w)), w_p10=float(np.percentile(w, 10)), w_worst=float(w.min()), runs_within_eps=int(np.sum(w >= -EPS_W)),
                         complementarity_excess_median=max(float(np.median([float(r["max_complementarity_excess_near_contact"]) for r in Cw])), 0.0),
                         defect_median=float(np.median([float(r["max_defect_near_contact"]) for r in Cw]))))
    return save("table4_feasibility.csv", rows)


# ------------------------------------------------------------------ Table 5: solve-time model (least squares refit)
def table5():
    CAL = K.load("solve_time_calibration.csv"); rows = []
    for c, lab in (("TRACK", "TRACK"), ("MULTI-LCP", "MULTI-LCP"), ("MULTI-CI", "MULTI-CI"), ("MULTI-CI-2R short-horizon controller", "2R controller"), ("POINT-LCP", "POINT-LCP")):
        R = [r for r in CAL if r["controller"] == c]
        X = np.array([[1.0, float(r["sqp_iterations"]), float(r["ip_iterations"]), float(r["cold_start"] == "True"), float(r["gs_sweeps"])] for r in R])
        y = np.array([float(r["solve_time_ms"]) for r in R])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None); pred = X @ coef; warm = X[:, 3] == 0
        q = lambda v: (float(np.median(v)), float(np.percentile(v, 95)), 100 * float(np.mean(v > 20.0)))
        me, mo = q(y[warm]), q(pred[warm])
        rows.append(dict(controller=lab, solves=len(R), measured_median_ms=me[0], measured_p95_ms=me[1], modeled_median_ms=mo[0], modeled_p95_ms=mo[1],
                         measured_late_pct=me[2], modeled_late_pct=mo[2], r2=float(1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)),
                         gamma_0=coef[0], gamma_sqp=coef[1], gamma_ip=coef[2], gamma_cold=coef[3], gamma_gs_per_1000=1e3 * coef[4]))
    return save("table5_solve_time_model.csv", rows)


# ------------------------------------------------------------------ Tables 6-9: experiment 4
def _e4():
    E4 = K.load("exp4_delay_compensation.csv")
    def g(mo, info, c, loop="modeled"):
        loop = "paused" if c == "MULTI-CI-paused" else loop
        return K.by_case(E4, motion=mo, information=info, controller=c, solve_time=loop)
    return E4, g


def table6():
    _, g = _e4(); rows = []
    def add(fam_tests, holm=True):
        prs = [K.paired_success(g(*cd[:2], a), g(*cd[:2], b)) for _, cd, a, b in fam_tests]
        adj = K.holm([K.binom2(*p[2:]) for p in prs]) if holm else [""] * len(prs)
        for (lab, cd, a, b), p, pa in zip(fam_tests, prs, adj):
            rows.append(dict(test=lab, motion=cd[2], A=a, B=b, A_successes=p[0], B_successes=p[1], A_only=p[2], B_only=p[3], holm_p=pa))
    for fam, arm in (("R", "MULTI-CI-2R"), ("D", "MULTI-CI-DC")):
        add([(f"{fam}{i + 1}", cd, arm, o) for i, o in enumerate(("MULTI-CI", "MULTI-LCP", "TRACK")) for cd in CONDS])
    add([("M1", cd, "MULTI-CI-DC", "MULTI-LCP-comp") for cd in CONDS])
    st = [(lab, cd, a, "POINT-LCP") for cd in CONDS for lab, a in (("S1", "MULTI-CI-DC"), ("S2", "MULTI-CI-2R"))]
    before = len(rows); add(st); rows[before:] = sorted(rows[before:], key=lambda r: r["test"])
    desc = [("", cd, a, b) for a, b in (("MULTI-CI-2R", "MULTI-CI-paused"), ("MULTI-CI-DC", "MULTI-CI-paused"), ("MULTI-CI-DC", "MULTI-CI-2R"),
                                        ("TRACK-comp", "TRACK"), ("MULTI-LCP-comp", "MULTI-LCP"), ("POINT-LCP-comp", "POINT-LCP")) for cd in CONDS]
    add(desc, holm=False)
    return save("table6_exp4_tests.csv", rows)


def table7():
    _, g = _e4(); rows = []
    for c in ("MULTI-CI-paused", "MULTI-CI", "MULTI-CI-DC", "MULTI-CI-2R", "MULTI-LCP", "TRACK", "TRACK-comp"):
        for mo, info, lab in CONDS:
            D = list(g(mo, info, c).values())
            ok = sum(K.success(r) for r in D); reb = sum(r["settled"] == "True" and not K.success(r) for r in D)
            fa = sum(r["fail_phase"] == "before_contact" for r in D); fc = sum(r["fail_phase"] == "after_contact" for r in D)
            assert ok + reb + fa + fc == 64
            row = dict(controller=c, motion=lab, successes=ok, rebound=reb, failed_before=fa, failed_after=fc, solve_time_median_ms="", solve_time_max_ms="",
                       short_horizon_median_ms="", short_horizon_max_ms="")
            if D[0]["solve_time_median_ms"]:
                row.update(solve_time_median_ms=float(np.median([float(r["solve_time_median_ms"]) for r in D])), solve_time_max_ms=max(float(r["solve_time_max_ms"]) for r in D))
            if D[0]["short_horizon_solve_time_median_ms"]:
                row.update(short_horizon_median_ms=float(np.median([float(r["short_horizon_solve_time_median_ms"]) for r in D])),
                           short_horizon_max_ms=max(float(r["short_horizon_solve_time_max_ms"]) for r in D))
            rows.append(row)
    return save("table7_exp4_outcomes.csv", rows)


def table8():
    _, g = _e4(); rows = []
    for loop in ("modeled", "measured"):
        refs = ("TRACK", "TRACK-comp", "POINT-LCP") if loop == "modeled" else ("TRACK",)
        block = []
        for mo, info, lab in CONDS:
            for a in ("MULTI-CI-2R", "MULTI-CI-DC"):
                for b in refs:
                    A, B = g(mo, info, a, loop), g(mo, info, b, loop)
                    e, l = K.paired_settle(A, B); lo, hi, _ = K.paired_impact(A, B)
                    d = [K.settle(A[k]) - K.settle(B[k]) for k in range(64) if math.isfinite(K.settle(A[k])) and math.isfinite(K.settle(B[k]))]
                    block.append(dict(solve_time=loop, motion=lab, A=a, B=b, n_A=e, n_B=l, median_diff_s=K.median(d), p=K.binom2(e, l),
                                      impact_lower=lo, impact_higher=hi, tested=b != "POINT-LCP"))
        T = [r for r in block if r["tested"]]
        for r, pa in zip(T, K.holm([r["p"] for r in T])):
            r["holm_p"] = pa
        for r in block:
            r.setdefault("holm_p", ""); r.pop("tested"); rows.append(r)
    return save("table8_exp4_settling.csv", rows)


def table9():
    E4, g = _e4(); rows = []
    for c in ("MULTI-CI-2R", "MULTI-CI-DC", "MULTI-CI", "MULTI-LCP", "TRACK"):
        for mo, info, lab in CONDS:
            p = K.paired_success(g(mo, info, c, "measured"), g(mo, info, c, "modeled"))
            rows.append(dict(section="measured vs modeled", test="", motion=lab, A=f"{c}, measured", B=f"{c}, modeled", A_successes=p[0], B_successes=p[1], A_only=p[2], B_only=p[3], holm_p=""))
    for fam, arm in (("R", "MULTI-CI-2R"), ("D", "MULTI-CI-DC")):
        tests = [(f"{fam}{i + 1}", cd, arm, b) for i, b in enumerate(("MULTI-CI", "MULTI-LCP", "TRACK")) for cd in CONDS]
        prs = [K.paired_success(g(*cd[:2], a, "measured"), g(*cd[:2], b, "measured")) for _, cd, a, b in tests]
        for (lab, cd, a, b), p, pa in zip(tests, prs, K.holm([K.binom2(*p[2:]) for p in prs])):
            rows.append(dict(section="measured solve time", test=lab, motion=cd[2], A=a, B=b, A_successes=p[0], B_successes=p[1], A_only=p[2], B_only=p[3], holm_p=pa))
    tests = [(lab, cd, a, b) for cd in CONDS for lab, a, b in (("A1", "MULTI-CI-limit-only", "MULTI-CI"), ("A2", "MULTI-CI-limit-only", "MULTI-CI-DC"),
                                                               ("A3", "MULTI-CI-comp-only", "MULTI-CI"), ("A4", "MULTI-CI-comp-only", "MULTI-CI-DC"))]
    prs = [K.paired_success(g(*cd[:2], a), g(*cd[:2], b)) for _, cd, a, b in tests]
    for (lab, cd, a, b), p, pa in zip(tests, prs, K.holm([K.binom2(*p[2:]) for p in prs])):
        rows.append(dict(section="ablation", test=lab, motion=cd[2], A=a, B=b, A_successes=p[0], B_successes=p[1], A_only=p[2], B_only=p[3], holm_p=pa))
    return save("table9_exp4_posthoc.csv", rows)


if __name__ == "__main__":
    for t in (table2, table3, table4, table5, table6, table7, table8, table9):
        r = t(); print(f"{t.__name__}: {len(r)} rows")
    print("wrote", os.path.normpath(OUT))
