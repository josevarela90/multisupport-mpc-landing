"""Shared definitions for the analysis scripts of the research data package.

Outcome definitions (Section IV of the manuscript):
  successful landing  the run settled (all four supports in contact, relative tilt below 5 deg and relative angular rate
                      below 0.5 rad/s for 0.5 s, no failure) and its rebound after first contact was below 2 cm.
  settling time       time from first contact to settling; a run that did not settle never settles (+inf).
Statistics: exact two-sided McNemar / sign test on paired cases (ties and concordant pairs dropped), Holm step-down
correction within each family, Wilson score interval for proportions, Newcombe (method 10) interval for paired
differences of proportions. Only the Python standard library and NumPy are needed.
"""
import csv
import math
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
REBOUND_LIMIT_M = 0.02


def load(name):
    with open(os.path.join(DATA, name), newline="") as f:
        return list(csv.DictReader(f))


def num(v):
    return None if v in ("", None) else float(v)


def success(r, limit=REBOUND_LIMIT_M):
    """successful landing; with limit=0.02 m this equals the column successful_landing"""
    reb = num(r["rebound_m"])
    return r["settled"] == "True" and reb is not None and reb < limit


def settle(r):
    v = num(r["settle_after_contact_s"])
    return v if (r["settled"] == "True" and v is not None) else math.inf


def by_case(rows, **match):
    """{case: row} of the rows whose columns equal the given values; asserts 64 paired cases"""
    out = {int(r["case"]): r for r in rows if all(r[k] == str(v) for k, v in match.items())}
    assert sorted(out) == list(range(64)), (match, len(out))
    return out


def binom2(b, c):
    """exact two-sided binomial test of b successes in b + c trials at p = 1/2 (McNemar / sign test)"""
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def holm(ps):
    """Holm step-down adjusted p-values"""
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); adj = [0.0] * m; run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i])); adj[i] = run
    return adj


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; m = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return m - h, m + h


def newcombe_paired(a, b, c, d, z=1.959963984540054):
    """95 % interval of p1 - p2 for paired binary outcomes (p1 = (a+b)/n, p2 = (a+c)/n), Newcombe method 10"""
    n = a + b + c + d; p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n, z); l2, u2 = wilson(a + c, n, z)
    den = (a + b) * (c + d) * (a + c) * (b + d); nm = a * d - b * c
    if nm > 0:
        nm = max(nm - n / 2, 0)
    phi = nm / math.sqrt(den) if den > 0 else 0.0
    dl = math.sqrt(max((p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2, 0))
    du = math.sqrt(max((u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2, 0))
    return p1 - p2 - dl, p1 - p2 + du


def paired_success(X, Y, limit=REBOUND_LIMIT_M):
    """successes of X and Y, and the discordant counts (only X, only Y), over the same 64 cases"""
    keys = sorted(X)
    sx = {k: success(X[k], limit) for k in keys}; sy = {k: success(Y[k], limit) for k in keys}
    return (sum(sx.values()), sum(sy.values()), sum(sx[k] and not sy[k] for k in keys), sum(sy[k] and not sx[k] for k in keys))


def paired_settle(X, Y):
    keys = sorted(X)
    return sum(settle(X[k]) < settle(Y[k]) for k in keys), sum(settle(X[k]) > settle(Y[k]) for k in keys)


def paired_impact(X, Y):
    pr = [(num(X[k]["impact_speed_mps"]), num(Y[k]["impact_speed_mps"])) for k in sorted(X)]
    pr = [(x, y) for x, y in pr if x is not None and y is not None]
    return sum(x < y for x, y in pr), sum(x > y for x, y in pr), pr


def median(v):
    v = sorted(v); n = len(v)
    return (v[n // 2] + v[(n - 1) // 2]) / 2
