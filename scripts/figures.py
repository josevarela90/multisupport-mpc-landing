#!/usr/bin/env python3
"""Recomputes Figs. 2, 3, 5 and 6 of the manuscript from data/*.csv and writes them to results/figures/*.pdf.

    python3 scripts/figures.py

Figs. 1 (schematic) and 4 (rendered simulator frames) are not data plots and are not reproduced here; see README.
Typography as in the manuscript: Liberation Serif embedded as TrueType (falls back to the default serif font if
Liberation Serif is not installed, which changes the glyphs but not the data).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FixedFormatter, FixedLocator, NullLocator  # noqa: E402

import common as K  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "figures")
COL, WIDE = 3.5, 7.16                 # column and page width of the two-column article [in]
plt.rcParams.update({
    "pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "serif", "font.serif": ["Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "custom", "mathtext.rm": "Liberation Serif", "mathtext.it": "Liberation Serif:italic",
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "legend.fontsize": 7, "xtick.labelsize": 7,
    "ytick.labelsize": 7, "axes.linewidth": 0.6, "lines.linewidth": 1.0, "xtick.major.width": 0.5,
    "ytick.major.width": 0.5, "legend.frameon": False,
})
ARMS = ["TRACK", "POINT-LCP", "MULTI-LCP", "MULTI-CI"]
COLOR = {"TRACK-NOM": "#b0b0b0", "TRACK": "#555555", "POINT-LCP": "#e08214", "MULTI-LCP": "#2166ac", "MULTI-CI": "#1b9e3a"}
MARK = {"TRACK-NOM": "o", "TRACK": "o", "POINT-LCP": "s", "MULTI-LCP": "^", "MULTI-CI": "D"}
INFO = ["exact", "measured_velocity", "noisy_estimate", "frozen_pose"]
INFO_LABEL = {"exact": "exact", "measured_velocity": "measured\nvelocity", "noisy_estimate": "noisy\nestimate", "frozen_pose": "frozen\npose"}


def wilson(k, n):
    lo, hi = K.wilson(k, n)
    return lo, hi


def fig2_information():
    """Fig. 2: successful landings [%] against deck information, experiment 1."""
    E1 = K.load("exp1_free_approach.csv")
    fig, axs = plt.subplots(1, 2, figsize=(COL, 1.30), sharey=True)
    fig.subplots_adjust(left=0.115, right=0.99, bottom=0.265, top=0.78, wspace=0.07)
    for ax, mo, tt in ((axs[0], "sinusoidal", "(a) sinusoidal deck"), (axs[1], "irregular", "(b) irregular deck")):
        for arm in ["TRACK-NOM"] + ARMS:
            y = [100 * sum(K.success(r) for r in K.by_case(E1, motion=mo, information=i, controller=arm).values()) / 64 for i in INFO]
            ax.plot(range(len(INFO)), y, marker=MARK[arm], color="0.6" if arm == "TRACK-NOM" else COLOR[arm], ms=3,
                    lw=0.9, ls="--" if arm == "TRACK-NOM" else "-", label=arm)
        ax.set_xticks(range(len(INFO))); ax.set_xticklabels([INFO_LABEL[i] for i in INFO], fontsize=6.3)
        ax.set_xlim(-0.25, len(INFO) - 0.75); ax.set_title(tt, loc="left", fontsize=6.5, pad=2)
        ax.grid(lw=0.3, alpha=0.5)
    axs[0].set_ylabel("successful landings [%]", fontsize=7); axs[0].set_ylim(-4, 106); axs[0].set_yticks(range(0, 101, 20))
    h, _ = axs[0].get_legend_handles_labels()
    fig.legend(h, ["TRACK-NOM"] + ARMS, ncol=5, loc="upper center", bbox_to_anchor=(0.55, 1.0), fontsize=6.3,
               handletextpad=0.2, columnspacing=0.6, handlelength=1.5)
    fig.savefig(os.path.join(OUT, "fig2_information.pdf")); plt.close(fig)


def fig3_all_runs(H=1.45):
    """Fig. 3: lowest support height against time from first contact, every run of experiment 1 under the noisy
    estimate of sinusoidal motion (top) and the measured velocity of irregular motion (bottom). Thin: each run
    (dark: did not settle); thick: median over runs."""
    E1 = K.load("exp1_free_approach.csv"); TS = {}
    for r in K.load("exp1_lowest_support_timeseries.csv"):
        TS.setdefault((r["motion"], r["controller"], int(r["case"])), []).append((float(r["t_s"]), float(r["lowest_support_height_m"])))
    arms = ["TRACK-NOM"] + ARMS; grid = np.arange(0.0, 1.2001, 0.02)
    fig, axs = plt.subplots(2, 5, figsize=(WIDE, H), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.61 / WIDE, right=0.995, bottom=0.35 / H, top=1 - 0.15 / H, wspace=0.07, hspace=0.12)
    for row, (mo, info, lab) in enumerate((("sinusoidal", "noisy_estimate", "sinusoidal\nnoisy est."), ("irregular", "measured_velocity", "irregular\nmeas. vel."))):
        for col, arm in enumerate(arms):
            ax = axs[row, col]; curves = []; R = K.by_case(E1, motion=mo, information=info, controller=arm)
            for k in range(64):
                r = R[k]
                if r["t_first_contact_s"] == "":
                    continue
                L = np.array(TS[(mo, arm, k)])
                t = L[:, 0] - float(r["t_first_contact_s"]); g = 100 * np.clip(L[:, 1], 0, None)
                ok = r["settled"] == "True"
                ax.plot(t, g, lw=0.45, alpha=0.35 if ok else 0.6, color=(COLOR[arm] if arm != "TRACK-NOM" else "0.6") if ok else "0.15")
                curves.append(np.interp(grid, t, g, left=np.nan, right=0.0 if ok else np.nan))
            ax.plot(grid, np.nanmedian(np.array(curves), axis=0), color="k", lw=1.3)
            ax.text(0.97, 0.93, f"success {sum(K.success(R[k]) for k in range(64))} of 64", transform=ax.transAxes, ha="right", va="top", fontsize=6,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
            ax.set_xlim(-0.2, 1.2); ax.set_ylim(0, 40); ax.set_yticks([0, 20]); ax.grid(lw=0.3, alpha=0.5)
            ax.axvline(0, color="0.5", lw=0.5, ls=":")
            if row == 0:
                ax.set_title(arm, color="0.45" if arm == "TRACK-NOM" else COLOR[arm], fontsize=8, pad=2)
            if col == 0:
                ax.set_ylabel(lab, fontsize=7, labelpad=2)
    fig.text(0.535, 0.005, "time from first contact [s]", ha="center", va="bottom", fontsize=8)
    fig.text(0.03 / WIDE, 0.56, "lowest support [cm]", rotation=90, ha="left", va="center", fontsize=7)
    fig.savefig(os.path.join(OUT, "fig3_all_runs.pdf")); plt.close(fig)


def fig5_solve_time():
    """Fig. 5: (a) solve rate (1000 / solve time) of the warm-started solves, box 5th-95th percentile, bar at the
    median, share below the 50 Hz control rate; (b) mean interior-point iterations per QP."""
    raw, prof = K.load("solve_time_benchmark.csv"), K.load("solve_time_profile.csv")
    hz = {a: 1000.0 / np.array([float(r["solve_time_ms"]) for r in raw if r["controller"] == a and r["cold_start"] == "False"]) for a in ARMS}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(COL, 1.45), gridspec_kw=dict(width_ratios=[2.4, 1.0]))
    fig.subplots_adjust(left=0.20, right=0.98, bottom=0.27, top=0.86, wspace=0.30)
    for j, arm in enumerate(ARMS):
        y = 3 - j; f = hz[arm]; lo, med, hi = np.percentile(f, [5, 50, 95])
        a1.add_patch(plt.Rectangle((lo, y - 0.28), hi - lo, 0.56, fc=COLOR[arm], alpha=0.35, ec=COLOR[arm], lw=0.8))
        a1.plot([med, med], [y - 0.28, y + 0.28], color="k", lw=1.4)
        a1.text(1.03, y, f"{100 * np.mean(f < 50):.0f}%", transform=a1.get_yaxis_transform(), va="center", ha="left", fontsize=6.3)
    a1.axvline(50, color="#c0392b", ls="--", lw=0.9); a1.text(54, 3.55, "50 Hz", color="#c0392b", fontsize=6, va="center")
    TK = [10, 20, 50, 100, 200, 500, 1000]
    a1.set_xscale("log"); a1.set_xlim(7, 1800)
    a1.xaxis.set_major_locator(FixedLocator(TK)); a1.xaxis.set_major_formatter(FixedFormatter([str(t) for t in TK]))
    a1.xaxis.set_minor_locator(NullLocator()); a1.tick_params(axis="x", labelsize=6.3)
    a1.set_yticks(range(4)[::-1]); a1.set_yticklabels(ARMS, fontsize=6.5); a1.set_ylim(-0.6, 3.8)
    a1.set_xlabel("solve rate [Hz]", fontsize=7); a1.grid(axis="x", lw=0.3, alpha=0.5)
    a1.set_title("(a) solve rate", loc="center", fontsize=7, pad=3)
    its = []
    for arm in ARMS:
        D = [r for r in prof if r["controller"] == arm]
        its.append(sum(float(r["ip_iterations_per_qp"]) * int(r["qps"]) for r in D) / sum(int(r["qps"]) for r in D))
    a2.barh(range(4)[::-1], its, color=[COLOR[a] for a in ARMS], height=0.6)
    a2.set_yticks(range(4)[::-1]); a2.set_yticklabels([]); a2.set_ylim(-0.6, 3.8)
    a2.set_xlabel("iterations per QP", fontsize=7); a2.set_xticks([0, 20, 40, 60]); a2.tick_params(axis="x", labelsize=6.3)
    a2.grid(axis="x", lw=0.3, alpha=0.5); a2.set_title("(b) interior point", loc="center", fontsize=7, pad=3)
    fig.savefig(os.path.join(OUT, "fig5_solve_time.pdf")); plt.close(fig)


def fig6_two_rate():
    """Fig. 6: successful landings of experiment 4 (64 cases per deck motion), modeled solve time in the loop
    except for the paused MULTI-CI reference; bars with the 95 % Wilson interval."""
    E4 = K.load("exp4_delay_compensation.csv")
    arms = [("MULTI-CI-DC", "MULTI-CI-DC", COLOR["MULTI-CI"], COLOR["MULTI-CI"], None), ("MULTI-CI-2R", "MULTI-CI-2R", COLOR["MULTI-CI"], "0.15", ".."),
            ("TRACK", "TRACK", COLOR["TRACK"], COLOR["TRACK"], None), ("MULTI-LCP", "MULTI-LCP", COLOR["MULTI-LCP"], COLOR["MULTI-LCP"], None),
            ("MULTI-CI", "MULTI-CI, uncompensated", "white", COLOR["MULTI-CI"], "////"), ("MULTI-CI-paused", "MULTI-CI, paused", "white", "0.45", None)]
    fig = plt.figure(figsize=(COL, 1.30)); ax = fig.add_axes([0.115, 0.14, 0.875, 0.57]); bw = 0.13; NA = len(arms)
    for g, (mo, info) in enumerate((("sinusoidal", "noisy_estimate"), ("irregular", "measured_velocity"))):
        for j, (c, lab, fc, ec, hatch) in enumerate(arms):
            R = K.by_case(E4, motion=mo, information=info, controller=c, solve_time="paused" if c == "MULTI-CI-paused" else "modeled")
            k = sum(K.success(r) for r in R.values()); lo, hi = wilson(k, 64)
            x = g + (j - (NA - 1) / 2) * (bw + 0.012) + (0.03 if j == NA - 1 else 0.0)
            ax.bar(x, k, bw, fc=fc, ec=ec, lw=0.8, hatch=hatch, ls="--" if j == NA - 1 else "-", label=lab if g == 0 else None, zorder=2)
            ax.plot([x, x], [64 * lo, 64 * hi], color="0.15", lw=0.6, zorder=3)
            ax.text(x, 64 * hi + 1.2, str(k), ha="center", va="bottom", fontsize=6.3)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["sinusoidal deck, noisy estimate", "irregular deck, measured velocity"], fontsize=6.8)
    ax.set_xlim(-0.5, 1.5); ax.set_ylim(0, 64); ax.set_yticks(range(0, 65, 16))
    ax.set_ylabel("successful landings of 64", fontsize=7); ax.grid(axis="y", lw=0.3, alpha=0.5, zorder=0); ax.tick_params(axis="x", length=0)
    fig.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.55, 1.01), fontsize=6.3, handletextpad=0.4, columnspacing=0.9,
               handlelength=1.4, labelspacing=0.25)
    fig.savefig(os.path.join(OUT, "fig6_two_rate.pdf")); plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (fig2_information, fig3_all_runs, fig5_solve_time, fig6_two_rate):
        f(); print(f.__name__)
    print("wrote", os.path.normpath(OUT))
