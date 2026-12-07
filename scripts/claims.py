#!/usr/bin/env python3
"""Recomputes the quantitative statements of the manuscript text that are not printed in a table, and checks each
against the statement. Every claim prints the manuscript wording (abridged), the recomputed values and OK / BAD.

    python3 scripts/claims.py
"""
import math
import sys
from collections import defaultdict

import numpy as np

import common as K

E1, E2, HW, LT = K.load("exp1_free_approach.csv"), K.load("exp2_planned_approach.csv"), K.load("exp3_hard_separation.csv"), K.load("exp3_latency_loop.csv")
E4, DEV, MM = K.load("exp4_delay_compensation.csv"), K.load("exp4_development_cases.csv"), K.load("robustness_contact_mismatch.csv")
CAL, BEN, CONV = K.load("solve_time_calibration.csv"), K.load("solve_time_benchmark.csv"), K.load("convergence_iteration_limit.csv")
ROLL, EN, IE = K.load("feasibility_rollout.csv"), K.load("energy_audit.csv"), K.load("impact_energy_single_step.csv")[0]
fails = 0


def claim(where, text, values, ok):
    global fails
    fails += not ok
    print(f"{'OK ' if ok else 'BAD'} [{where}] {text}\n      recomputed: {values}")


e1 = lambda mo, info, c: K.by_case(E1, motion=mo, information=info, controller=c)
e2 = lambda sw, vc, va, c: K.by_case(E2, sweep=sw, cruise_speed_mps=vc, arrival_speed_mps=va, controller=c)
lt = lambda mo, info, loop, c: K.by_case(LT, motion=mo, information=info, loop=loop, controller=c)
e4 = lambda mo, info, c, loop="modeled": K.by_case(E4, motion=mo, information=info, controller=c, solve_time="paused" if c == "MULTI-CI-paused" else loop)
ns = lambda D: sum(K.success(r) for r in D.values())
SIN, IRR = ("sinusoidal", "noisy_estimate"), ("irregular", "measured_velocity")
fmt = lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"

# ------------------------------------------------------------------ abstract
paused = {(mo, i): K.paired_success(e1(mo, i, "MULTI-CI"), e1(mo, i, "MULTI-LCP"))
          for mo in ("sinusoidal", "irregular") for i in ("measured_velocity", "noisy_estimate", "frozen_pose")}
claim("abstract", "MULTI-CI achieves more successful landings than MULTI-LCP at all three imperfect-information levels under both motions",
      {f"{k[0]}/{k[1]}": v[:2] for k, v in paused.items()}, all(v[0] > v[1] for v in paused.values()))
w = {a: np.array([float(r["solve_time_ms"]) for r in BEN if r["controller"] == a and r["cold_start"] == "False"]) for a in ("TRACK", "POINT-LCP", "MULTI-LCP", "MULTI-CI")}
claim("abstract, results", "about half of the benchmarked warm-started MULTI-CI solves exceed the 20 ms control period; TRACK and POINT-LCP finished every one within it, MULTI-LCP most of them",
      {a: f"{100 * np.mean(v > 20):.1f} %" for a, v in w.items()}, 40 <= 100 * np.mean(w["MULTI-CI"] > 20) <= 60 and max(w["TRACK"]) <= 20 and max(w["POINT-LCP"]) <= 20 and np.mean(w["MULTI-LCP"] > 20) < 0.5)
cold = {a: float(np.median([float(r["solve_time_ms"]) for r in BEN if r["controller"] == a and r["cold_start"] == "True"])) for a in w}
claim("results", "a cold start of MULTI-CI took more than ten times as long as that of any other controller (median cold-start ms)",
      {a: round(v, 1) for a, v in cold.items()}, cold["MULTI-CI"] > 10 * max(v for a, v in cold.items() if a != "MULTI-CI"))
lat = {(mo, c): ns(lt(mo, i, "modeled_solve_time", c)) for mo, i in (SIN, IRR) for c in ("MULTI-CI", "MULTI-LCP", "TRACK")}
claim("abstract", "with its modeled solve time in the loop, MULTI-CI achieves fewer successful landings than MULTI-LCP and TRACK in both latency campaigns",
      lat, all(lat[(mo, "MULTI-CI")] < min(lat[(mo, "MULTI-LCP")], lat[(mo, "TRACK")]) for mo in ("sinusoidal", "irregular")))
x4 = {(mo, c): ns(e4(mo, i, c)) for mo, i in (SIN, IRR) for c in ("MULTI-CI-DC", "MULTI-CI-2R", "MULTI-CI-paused")}
claim("abstract, results", "single-rate (MULTI-CI-DC) and two-rate (MULTI-CI-2R) implementations come within four successful landings of the paused result",
      x4, all(abs(x4[(mo, c)] - x4[(mo, "MULTI-CI-paused")]) <= 4 for mo in ("sinusoidal", "irregular") for c in ("MULTI-CI-DC", "MULTI-CI-2R")))

# ------------------------------------------------------------------ experiment 1
X, T = e1(*SIN, "MULTI-CI"), e1(*SIN, "TRACK")
h = [K.paired_success(X, e1(*SIN, "MULTI-LCP"))[2:], K.paired_success(X, e1(*SIN, "POINT-LCP"))[2:], K.paired_settle(X, T), K.paired_impact(X, T)[:2]]
hp = K.holm([K.binom2(*v) for v in h])
claim("results", "against TRACK, MULTI-CI significantly better on the settling metric (Holm p=0.007); impact speed not significant (Holm p=0.073)",
      f"H3 discordant {h[2]}, Holm p={fmt(hp[2])}; H4 {h[3]}, Holm p={fmt(hp[3])}", fmt(hp[2]) == "0.007" and fmt(hp[3]) == "0.073")
N = e1(*SIN, "TRACK-NOM"); lo_, hi_, _ = K.paired_impact(T, N)
claim("discussion", "the impact cost lowered the impact speed of tracking MPC (TRACK vs TRACK-NOM) in nearly every pair (p<0.001)",
      f"lower in {lo_}, higher in {hi_}, p={fmt(K.binom2(lo_, hi_))}", lo_ > 10 * hi_ and K.binom2(lo_, hi_) < 0.001)
tfc = {c: float(np.median([float(r["t_first_contact_s"]) for r in e1(*SIN, c).values() if r["t_first_contact_s"]])) for c in ("MULTI-LCP", "POINT-LCP", "TRACK", "MULTI-CI")}
fac = {c: sum(r["fail_phase"] == "after_contact" for r in e1(*SIN, c).values()) for c in ("MULTI-LCP", "TRACK", "MULTI-CI")}
claim("discussion", "bilevel controllers' median first-contact times a quarter to a third of a second earlier than TRACK and MULTI-CI; MULTI-LCP at least four times as many failures after contact",
      f"median first contact [s] {({c: round(v, 3) for c, v in tfc.items()})}; failures after contact {fac}",
      all(0.2 <= tfc[b] - tfc[a] <= 0.35 for a in ("MULTI-LCP", "POINT-LCP") for b in ("TRACK", "MULTI-CI")) and fac["MULTI-LCP"] >= 4 * max(fac["TRACK"], fac["MULTI-CI"]))
roll = [float(r["deck_peak_roll_deg"]) for r in E1 if r["motion"] == "irregular" and r.get("deck_peak_roll_deg")]
roll_case = {int(r["case"]): float(r["deck_peak_roll_deg"]) for r in E1 if r["motion"] == "irregular" and r.get("deck_peak_roll_deg")}
claim("protocol", "the peak roll of the irregular deck ranges from 4.8 to 21.3 deg", f"{min(roll):.1f} to {max(roll):.1f} deg over {len(roll_case)} cases",
      f"{min(roll):.1f}" == "4.8" and f"{max(roll):.1f}" == "21.3")

# ------------------------------------------------------------------ experiment 2
nine = {f"{sw} {vc}/{va}": K.paired_success(e2(sw, vc, va, "MULTI-CI"), e2(sw, vc, va, "MULTI-LCP"))[:2]
        for sw, vc, va in [("arrival", "2.0", v) for v in ("0.25", "0.5", "1.0")] + [("cruise", c, a) for c in ("2.0", "4.0", "6.0") for a in ("0.25", "1.0")]}
claim("results", "with a common approach reference, MULTI-CI achieved more successful landings than MULTI-LCP in all nine conditions", nine,
      len(nine) == 9 and all(a > b for a, b in nine.values()))
P = [K.paired_success(e2("arrival", "2.0", v, "MULTI-CI"), e2("arrival", "2.0", v, "MULTI-LCP"))[2:] for v in ("0.25", "0.5", "1.0")]
P += [K.paired_settle(e2("arrival", "2.0", v, "MULTI-CI"), e2("arrival", "2.0", v, "TRACK")) for v in ("0.25", "0.5", "1.0")]
pp = K.holm([K.binom2(*v) for v in P])[3:]
claim("results", "settling metric vs TRACK at arrival 0.25 and 0.5 m/s Holm p=0.010 and 0.004, at 1.0 m/s p=0.056", [fmt(p) for p in pp],
      [fmt(p) for p in pp] == ["0.010", "0.004", "0.056"])
cr = {vc: (sum(ns(e2("cruise", vc, a, "MULTI-CI")) for a in ("0.25", "1.0")), sum(ns(e2("cruise", vc, a, "TRACK")) for a in ("0.25", "1.0"))) for vc in ("2.0", "4.0", "6.0")}
claim("results", "in the cruise sweep MULTI-CI had more successful landings than TRACK at 4 and 6 m/s (sum over both arrival speeds)", cr,
      cr["4.0"][0] > cr["4.0"][1] and cr["6.0"][0] > cr["6.0"][1] and cr["2.0"][0] <= cr["2.0"][1])

# ------------------------------------------------------------------ experiment 3
late = {}
for c in ("TRACK", "MULTI-LCP", "MULTI-CI"):
    R = [r for r in LT if r["loop"] == "modeled_solve_time" and r["controller"] == c]
    late[c] = 100 * sum(float(r["share_solves_over_20ms"]) * int(r["solves"]) for r in R) / sum(int(r["solves"]) for r in R)
claim("results", "the modeled solve time exceeded the 20 ms period in fewer than 0.1 % of the solves of TRACK and in 8 % of those of MULTI-LCP",
      {c: f"{v:.2f} %" for c, v in late.items()}, late["TRACK"] < 0.1 and round(late["MULTI-LCP"]) == 8)
loss = {(mo, c): ns(lt(mo, i, "paused", c)) - ns(lt(mo, i, "modeled_solve_time", c)) for mo, i in (SIN, IRR) for c in ("TRACK", "MULTI-LCP")}
claim("results", "TRACK and MULTI-LCP had at most five fewer successful landings with latency than without it", loss, max(loss.values()) <= 5)
med = [float(np.median([float(r["solve_time_median_ms"]) for r in lt(mo, i, "modeled_solve_time", "MULTI-CI").values()])) for mo, i in (SIN, IRR)]
p95 = [float(np.median([float(r["solve_time_p95_ms"]) for r in lt(mo, i, "modeled_solve_time", "MULTI-CI").values()])) for mo, i in (SIN, IRR)]
claim("results", "median modeled solve time of MULTI-CI close to the 20 ms period, its 95th percentile above twice that period (median over runs; sin., irr.)",
      f"median {[round(v, 1) for v in med]} ms, 95th percentile {[round(v, 1) for v in p95]} ms", all(15 <= v <= 20 for v in med) and all(v > 40 for v in p95))
fit = {}
for c in ("TRACK", "MULTI-LCP", "MULTI-CI", "MULTI-CI-2R short-horizon controller", "POINT-LCP"):
    R = [r for r in CAL if r["controller"] == c]
    Xm = np.array([[1.0, float(r["sqp_iterations"]), float(r["ip_iterations"]), float(r["cold_start"] == "True"), float(r["gs_sweeps"])] for r in R])
    y = np.array([float(r["solve_time_ms"]) for r in R]); coef, *_ = np.linalg.lstsq(Xm, y, rcond=None); pred = Xm @ coef
    fit[c] = (R, y, pred, Xm[:, 3] == 0)
dev = {c: max(abs(np.median(y[wm]) - np.median(p[wm])), abs(np.percentile(y[wm], 95) - np.percentile(p[wm], 95))) for c, (_, y, p, wm) in fit.items()}
claim("results", "the model reproduced the measured medians and 95th percentiles within 1 ms for TRACK, MULTI-LCP, POINT-LCP and the short-horizon controller, within 6 ms for MULTI-CI",
      {c: round(v, 2) for c, v in dev.items()}, dev["MULTI-CI"] <= 6 and all(v <= 1 for c, v in dev.items() if c != "MULTI-CI"))
R, y, p, wm = fit["MULTI-CI"]; rm = math.sqrt(np.mean((y - p) ** 2))
big = [i for i in range(len(y)) if wm[i] and y[i] > 500]; keep = np.array([i not in big for i in range(len(y))])
rm2 = math.sqrt(np.mean((y[keep] - p[keep]) ** 2))
claim("discussion", "for MULTI-CI the RMS prediction error was 33 ms; three warm-started solves of one case took 0.5 to 0.9 s; without them 3 ms",
      f"RMSE {rm:.1f} ms; warm solves above 0.5 s: {len(big)} in case(s) {sorted({R[i]['case'] for i in big})}, {min(y[big]) / 1e3:.2f} to {max(y[big]) / 1e3:.2f} s; RMSE without them {rm2:.1f} ms",
      round(rm) == 33 and len(big) == 3 and len({R[i]["case"] for i in big}) == 1 and round(rm2) == 3)
cp = {c: 100 * float(np.median([int(r["solves_at_iteration_limit"]) / int(r["solves"]) for r in CONV if r["controller"] == c])) for c in ("TRACK", "POINT-LCP", "MULTI-LCP", "MULTI-CI")}
claim("results", "on the cases of experiment 1, most solves of every controller reached the SQP iteration limit (median share over runs)", {c: f"{v:.0f} %" for c, v in cp.items()}, min(cp.values()) > 50)

# ------------------------------------------------------------------ experiment 4
gain = {mo: ns(e4(mo, i, "MULTI-LCP-comp")) - ns(e4(mo, i, "MULTI-LCP")) for mo, i in (SIN, IRR)}
claim("results", "with the same compensation, MULTI-LCP gained one landing under sinusoidal motion and eight under irregular motion", gain, gain == {"sinusoidal": 1, "irregular": 8})
tc = {mo: (ns(e4(mo, i, "TRACK")), ns(e4(mo, i, "TRACK-comp"))) for mo, i in (SIN, IRR)}
claim("results", "the 10 ms compensation did not increase the success count of TRACK", tc, all(b <= a for a, b in tc.values()))
pt = [ns(e4(*SIN, "POINT-LCP")), ns(e4(*IRR, "POINT-LCP"))]
claim("results", "POINT-LCP achieved 31 and 40 successful landings under sinusoidal and irregular motion", pt, pt == [31, 40])
dmax = max(float(r["solve_time_max_ms"]) for r in E4 if r["controller"] == "MULTI-CI-DC" and r["solve_time"] == "modeled")
claim("results", "MULTI-CI-DC: modeled solve time never exceeded 22 ms", f"{dmax:.2f} ms", dmax <= 22)
nos = {(mo, c): (sum(r["settled"] == "True" and not K.success(r) for r in e4(mo, i, c).values()), sum(not K.success(r) for r in e4(mo, i, c).values()))
       for mo, i in (SIN, IRR) for c in ("MULTI-CI-DC", "MULTI-CI-2R", "TRACK")}
claim("results", "for the compensated controllers and TRACK, most unsuccessful runs settled with a rebound of 2 cm or more (settled-with-rebound, unsuccessful)", nos,
      all(2 * a > b for a, b in nos.values()))
md, imp, pnt = [], {}, {}
for loop in ("modeled", "measured"):
    for mo, i in (SIN, IRR):
        for a in ("MULTI-CI-2R", "MULTI-CI-DC"):
            for b in (("TRACK", "TRACK-comp") if loop == "modeled" else ("TRACK",)):
                A, B = e4(mo, i, a, loop), e4(mo, i, b, loop)
                md.append(K.median([K.settle(A[k]) - K.settle(B[k]) for k in range(64) if math.isfinite(K.settle(A[k])) and math.isfinite(K.settle(B[k]))]))
                if b == "TRACK" and loop == "modeled":
                    imp[(mo, a)] = K.median([x - y for x, y in K.paired_impact(A, B)[2]])
            if loop == "modeled":
                A, B = e4(mo, i, a), e4(mo, i, "POINT-LCP")
                lo, hi, pr = K.paired_impact(A, B)
                pnt[(mo, a)] = (K.paired_settle(A, B)[0], lo, K.median([y - x for x, y in pr]))
claim("results", "over the cases in which both settled, the median settling gain against TRACK ranged from 0.08 to 0.30 s",
      f"{min(-v for v in md):.2f} to {max(-v for v in md):.2f} s", f"{min(-v for v in md):.2f}" == "0.08" and f"{max(-v for v in md):.2f}" == "0.30")
claim("results", "median paired increase in impact speed vs TRACK at most 0.02 m/s for MULTI-CI-2R, 0.08 to 0.10 m/s for MULTI-CI-DC",
      {k: round(v, 3) for k, v in imp.items()},
      max(imp[(m, "MULTI-CI-2R")] for m in ("sinusoidal", "irregular")) <= 0.02 + 5e-3
      and [f"{imp[(m, 'MULTI-CI-DC')]:.2f}" for m in ("sinusoidal", "irregular")] in (["0.08", "0.10"], ["0.10", "0.08"]))
claim("results", "vs POINT-LCP both compensated controllers better on settling in at least 48 of 64 pairs, lower impact speed in at least 48, median reductions 0.29 to 0.42 m/s",
      {k: (v[0], v[1], round(v[2], 3)) for k, v in pnt.items()},
      all(v[0] >= 48 and v[1] >= 48 for v in pnt.values()) and f"{min(v[2] for v in pnt.values()):.2f}" == "0.29" and f"{max(v[2] for v in pnt.values()):.2f}" == "0.42")
ch = {(mo, c): ns(e4(mo, i, c, "measured")) - ns(e4(mo, i, c)) for mo, i in (SIN, IRR) for c in ("MULTI-CI-2R", "MULTI-CI-DC", "MULTI-CI", "MULTI-LCP", "TRACK")}
claim("results", "with measured solve times the success count of every controller changed by at most five landings", ch, max(abs(v) for v in ch.values()) <= 5)
mmax = max(float(r["solve_time_max_ms"]) for r in E4 if r["controller"] == "MULTI-CI-DC" and r["solve_time"] == "measured")
claim("results", "no measured solve of MULTI-CI-DC exceeded 29 ms", f"{mmax:.2f} ms", mmax <= 29)
ab = {c: [ns(e4(mo, i, c)) for mo, i in (SIN, IRR)] for c in ("MULTI-CI-limit-only", "MULTI-CI-comp-only", "MULTI-CI-DC", "MULTI-CI")}
claim("results", "iteration limit alone 21 and 17; compensation alone 31 and 43; both 39 and 48; neither 9 and 11", ab,
      ab == {"MULTI-CI-limit-only": [21, 17], "MULTI-CI-comp-only": [31, 43], "MULTI-CI-DC": [39, 48], "MULTI-CI": [9, 11]})
dv = defaultdict(int)
for r in DEV:
    dv[r["variant"]] += K.success(r)
td = [dv[f"MULTI-CI-2R, t_d={t} ms, LCP prediction"] for t in (8, 10, 12)]; fr = dv["MULTI-CI-2R, t_d=10 ms, contact-free prediction"]
d20, d10 = dv["MULTI-CI-DC, t_d=20 ms"], dv["MULTI-CI-DC, t_d=10 ms"]
claim("discussion", "development cases: MULTI-CI-2R counts differ by at most three for t_d 8, 10, 12 ms; about a quarter fewer with contact-free prediction; MULTI-CI-DC about a quarter fewer with t_d 10 instead of 20 ms",
      f"t_d 8/10/12: {td}; contact-free {fr} vs {td[1]}; MULTI-CI-DC 20 ms {d20}, 10 ms {d10}",
      max(td) - min(td) <= 3 and 0.2 <= 1 - fr / td[1] <= 0.3 and 0.2 <= 1 - d10 / d20 <= 0.3)

# ------------------------------------------------------------------ robustness checks
mm = {}
for par, val in (("restitution", "0.3"), ("restitution", "0.6"), ("friction", "0.25"), ("friction", "0.75")):
    A = K.by_case(MM, plant_parameter=par, plant_value=val, controller="MULTI-CI"); B = K.by_case(MM, plant_parameter=par, plant_value=val, controller="MULTI-LCP")
    mm[f"{par} {val}"] = K.paired_success(A, B)
mp = K.holm([K.binom2(*v[2:]) for v in mm.values()])
claim("results", "contact mismatch: MULTI-CI 43 to 51, MULTI-LCP 17 to 31 successful landings, all four Holm p<0.001",
      {k: v[:2] for k, v in mm.items()} | {"Holm p": [fmt(p) for p in mp]},
      (min(v[0] for v in mm.values()), max(v[0] for v in mm.values()), min(v[1] for v in mm.values()), max(v[1] for v in mm.values())) == (43, 51, 17, 31) and max(mp) < 0.001)


def families(lim):
    """Holm-adjusted p of H1-H4, P1-P2 and C1-C2 with the rebound limit lim [m]"""
    ps = lambda X, Y: K.binom2(*K.paired_success(X, Y, lim)[2:])
    H = K.holm([ps(X, e1(*SIN, "MULTI-LCP")), ps(X, e1(*SIN, "POINT-LCP")), K.binom2(*h[2]), K.binom2(*h[3])])
    Pp = K.holm([ps(e2("arrival", "2.0", v, "MULTI-CI"), e2("arrival", "2.0", v, "MULTI-LCP")) for v in ("0.25", "0.5", "1.0")] + [K.binom2(*v) for v in P[3:]])
    Cc = K.holm([ps(e2("cruise", c, a, "MULTI-CI"), e2("cruise", c, a, "MULTI-LCP")) for c in ("2.0", "4.0", "6.0") for a in ("0.25", "1.0")]
                + [ps(e2("cruise", "6.0", a, "MULTI-CI"), e2("cruise", "6.0", a, "TRACK")) for a in ("0.25", "1.0")])
    return H, Pp[:3], Cc[:6], Cc[6:]


res = {lim: families(lim) for lim in (0.005, 0.01, 0.03)}
ok = all(H[0] < 0.05 and max(P1) < 0.05 and max(C1) < 0.05 and min(C2) >= 0.05 for H, P1, C1, C2 in res.values())
ok &= [H[1] < 0.05 for H, *_ in res.values()] == [False, True, False] and [H[3] < 0.05 for H, *_ in res.values()] == [False, True, False]
claim("results", "rebound limit 0.5, 1 or 3 cm: H1, every P1 and C1 significant, C2 nonsignificant; H2 (POINT-LCP) and the impact-speed test H4 significant only at 1 cm",
      {f"{100 * l:g} cm": dict(H1=fmt(H[0]), H2=fmt(H[1]), H4=fmt(H[3]), P1max=fmt(max(P1)), C1max=fmt(max(C1)), C2min=fmt(min(C2))) for l, (H, P1, C1, C2) in res.items()}, ok)

# ------------------------------------------------------------------ feasibility rollout
succ = {c: {k: K.success(r) for k, r in e1(*SIN, c).items()} for c in ("MULTI-LCP", "MULTI-CI")}
fr_ = {}
for c in ("MULTI-LCP", "MULTI-CI"):
    R = [r for r in ROLL if r["controller"] == c and int(r["plans_near_contact"]) > 0]
    q = lambda col, sel=lambda r: True: float(np.median([float(r[col]) for r in R if sel(r)]))
    fr_[c] = dict(runs=len(R), pos_cm=round(100 * q("median_position_deviation_m"), 1), vel=round(q("median_velocity_deviation_mps"), 2), att=round(q("median_attitude_deviation_rad"), 3),
                  pos_success_cm=(sum(succ[c][int(r["case"])] for r in R), round(100 * q("median_position_deviation_m", lambda r: succ[c][int(r["case"])]), 1)),
                  pos_fail_cm=(sum(not succ[c][int(r["case"])] for r in R), round(100 * q("median_position_deviation_m", lambda r: not succ[c][int(r["case"])]), 1)))
claim("results", "rollout deviations: MULTI-LCP 0.6 cm, 0.02 m/s, 0.010 rad; MULTI-CI 3.5 cm, 0.12 m/s, 0.075 rad; MULTI-CI 3.5 cm in 45 successful and 3.2 cm in 15 unsuccessful runs, MULTI-LCP 0.2 cm in 23 and 1.2 cm in 33",
      fr_, (fr_["MULTI-LCP"]["pos_cm"], fr_["MULTI-LCP"]["vel"], fr_["MULTI-LCP"]["att"], fr_["MULTI-CI"]["pos_cm"], fr_["MULTI-CI"]["vel"], fr_["MULTI-CI"]["att"]) == (0.6, 0.02, 0.010, 3.5, 0.12, 0.075)
      and fr_["MULTI-CI"]["pos_success_cm"] == (45, 3.5) and fr_["MULTI-CI"]["pos_fail_cm"] == (15, 3.2) and fr_["MULTI-LCP"]["pos_success_cm"] == (23, 0.2) and fr_["MULTI-LCP"]["pos_fail_cm"] == (33, 1.2))

# ------------------------------------------------------------------ energy
es = lambda c, col: sum(int(r[col]) for r in EN if r["controller"] == c)
eg = {c: dict(below_deck_pct=round(100 * es(c, "gains_with_support_below_deck") / es(c, "impacts"), 2), above_deck_pct=round(100 * es(c, "gains_all_supports_above_deck") / es(c, "impacts"), 2))
      for c in ("MULTI-LCP", "POINT-LCP", "MULTI-CI")}
claim("discussion", "bilevel controllers gained energy only with an impulse-carrying support below the deck, well under 1 % of impacts; MULTI-CI also above the deck, about 1 %; every replay reproduced its run",
      eg | {"replays reproduced": f"{sum(r['replay_reproduced_run'] == 'True' for r in EN)} of {len(EN)}"},
      eg["MULTI-LCP"]["above_deck_pct"] == 0 and eg["POINT-LCP"]["above_deck_pct"] == 0 and max(eg["MULTI-LCP"]["below_deck_pct"], eg["POINT-LCP"]["below_deck_pct"]) < 0.5
      and 1 <= eg["MULTI-CI"]["above_deck_pct"] < 1.5 and all(r["replay_reproduced_run"] == "True" for r in EN))
claim("discussion", "single-step MULTI-LCP contact model: kinetic energy increased in 4 of 1230 random oblique impacts, by up to 19 %",
      f"{IE['impacts_gaining_energy']} of {IE['oblique_impacts']}, max ratio {float(IE['max_energy_ratio']):.3f}",
      (IE["impacts_gaining_energy"], IE["oblique_impacts"]) == ("4", "1230") and round(100 * (float(IE["max_energy_ratio"]) - 1)) == 19)

print(f"\n{fails} of the claims above failed")
sys.exit(1 if fails else 0)
