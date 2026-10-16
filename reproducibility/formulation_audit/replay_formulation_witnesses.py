#!/usr/bin/env python3
"""Supplement S1: standard-library replay of the formulation witnesses.

Uses only fractions, gzip, json, math.isqrt, hashlib (plus os/sys/time).
No SymPy, no mpmath.  Every check of audit_formulation.py is recomputed from
the stored exact data (parameters, reference brackets, dyadic centers M and
vectors V) and from this script's own exact construction of the polynomials:

  * P_n^(alpha,beta) from the generalized-binomial expansion, normalized to
    monic, against the monic recurrence (32) with coefficients (30)/(31);
  * the Euclidean Sturm sequence of q_n and the two endpoint counts of every
    reference bracket;
  * integer bounds (40), residual rows (41), rho (42), bracket containment,
    disjointness and order of the residual intervals;
  * node rounding (46) at d = 30 from residual and reference endpoints;
  * normalized reference weights, computed here by a different route than
    the audit (synthetic division of q_n by x - xi_j and the interval
    derivative q_n'(xi_j)), tested against the product enclosure (51)-(55)
    and the selected-eigenvector enclosure (56)-(59);
  * all normalized moments through degree 2n - 1;
  * the exact examples.

Every recomputed canonical datum is also compared with the stored value,
including every field of the stored exact examples, the largest-rho case, the
number of times a (54) bound was active and the stored failure list.
Run:  python -X utf8 -P replay_formulation_witnesses.py [witness.json.gz]
Prints the counts and exits non-zero on any failure or count mismatch.
"""

import gzip
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as F
from math import comb, isqrt

ORDERS = [2, 3, 5, 8]
PAIRS = [
    ("0", "0"), ("-1/2", "-1/2"), ("1/2", "1/2"), ("3", "1"), ("0", "6"),
    ("7/3", "-1/4"), ("-99/100", "1/2"), ("7/10", "-1/2"), ("-1/2", "7/10"),
    ("-3/4", "-1/4"), ("1/3", "-1/3"), ("20", "0"),
]
B = 256
S = 1 << B
EPS_SPEC = F(1, 10 ** 90)
D_ROUND = 30


def fr(s):
    return F(s)


def fstr(q):
    q = F(q)
    return f"{q.numerator}/{q.denominator}"


# ---------------------------------------------------------------------------
# Polynomials as ascending lists of Fractions
# ---------------------------------------------------------------------------
def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    m = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(m)])


def pscale(c, p):
    return trim([c * x for x in p])


def pmul(p, q):
    r = [F(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(q):
                r[i + j] += x * y
    return trim(r)


def ppow(p, e):
    r = [F(1)]
    for _ in range(e):
        r = pmul(r, p)
    return r


def pderiv(p):
    return trim([i * p[i] for i in range(1, len(p))]) if len(p) > 1 else [F(0)]


def prem(p, q):
    p = trim(p)
    dq = len(q) - 1
    while len(p) - 1 >= dq and any(p):
        c = p[-1] / q[-1]
        sh = len(p) - 1 - dq
        for i in range(len(q)):
            p[sh + i] -= c * q[i]
        p.pop()
        p = trim(p) if p else [F(0)]
    return trim(p) if p else [F(0)]


def peval(p, t):
    v = F(0)
    for c in reversed(p):
        v = v * t + c
    return v


def pinteg(p, lo, hi):
    return sum(c * (hi ** (i + 1) - lo ** (i + 1)) / (i + 1) for i, c in enumerate(p))


# ---------------------------------------------------------------------------
# Coefficients (30)/(31), binomial expansion, recurrence (32)
# ---------------------------------------------------------------------------
def coeffs(al, be, n):
    s = al + be
    a, b2 = [], []
    if al == be:
        a = [F(0)] * n
        for k in range(1, n + 1):
            b2.append(1 / (2 * al + 3) if k == 1 else
                      F(k) * (k + 2 * al) / ((2 * k + 2 * al - 1) * (2 * k + 2 * al + 1)))
        return a, b2
    for k in range(n):
        a.append((be - al) / (s + 2) if k == 0 else
                 (be * be - al * al) / ((2 * k + s) * (2 * k + s + 2)))
    for k in range(1, n + 1):
        if k == 1:
            b2.append(4 * (1 + al) * (1 + be) / ((s + 2) ** 2 * (s + 3)))
        else:
            b2.append(4 * k * (k + al) * (k + be) * (k + s)
                      / ((2 * k + s) ** 2 * (2 * k + s + 1) * (2 * k + s - 1)))
    return a, b2  # b2[i-1] = b_i^2, i = 1..n


def gbinom(z, k):
    r = F(1)
    for i in range(k):
        r = r * (z - i) / (i + 1)
    return r


def jacobi_binomial(al, be, n):
    xm = [F(-1, 2), F(1, 2)]  # (x - 1)/2
    xp = [F(1, 2), F(1, 2)]   # (x + 1)/2
    P = [F(0)]
    for s_ in range(n + 1):
        term = pmul(ppow(xm, s_), ppow(xp, n - s_))
        P = padd(P, pscale(gbinom(n + al, n - s_) * gbinom(n + be, s_), term))
    return P


def monic_recurrence(a, b2, n):
    q_prev, q = [F(1)], [-a[0], F(1)]
    for i in range(2, n + 1):
        q, q_prev = padd(pmul([-a[i - 1], F(1)], q), pscale(-b2[i - 2], q_prev)), q
    return q


# ---------------------------------------------------------------------------
# Euclidean Sturm sequence and counts
# ---------------------------------------------------------------------------
class Sturm:
    def __init__(self, p):
        seq = [trim(p), pderiv(p)]
        while len(seq[-1]) > 1:
            seq.append(pscale(-1, prem(seq[-2], seq[-1])))
        if seq[-1] == [0] or len(seq[-1]) != 1:
            raise ValueError("not square-free")
        self.p, self.seq = seq[0], seq
        self.var_inf = self._var([s[-1] for s in seq])

    @staticmethod
    def _var(vals):
        sg = [v > 0 for v in vals if v != 0]
        return sum(1 for i in range(1, len(sg)) if sg[i] != sg[i - 1])

    def above(self, t):
        return self._var([peval(s, t) for s in self.seq]) - self.var_inf

    def is_root(self, t):
        return peval(self.p, t) == 0

    def at_least(self, t):
        return self.above(t) + (1 if self.is_root(t) else 0)


# ---------------------------------------------------------------------------
# Interval arithmetic
# ---------------------------------------------------------------------------
def iadd(u, v):
    return (u[0] + v[0], u[1] + v[1])


def isub(u, v):
    return (u[0] - v[1], u[1] - v[0])


def imul(u, v):
    p = (u[0] * v[0], u[0] * v[1], u[1] * v[0], u[1] * v[1])
    return (min(p), max(p))


def iscale(c, u):
    return (c * u[0], c * u[1]) if c >= 0 else (c * u[1], c * u[0])


def idiv(u, v):
    if v[0] <= 0 <= v[1]:
        raise ZeroDivisionError
    return imul(u, (1 / v[1], 1 / v[0]))


def ipow(u, r):
    if r == 0:
        return (F(1), F(1))
    lo, hi = u
    if r % 2 == 1 or lo >= 0:
        return (lo ** r, hi ** r)
    if hi <= 0:
        return (hi ** r, lo ** r)
    return (F(0), max(lo ** r, hi ** r))


def inside(outer, inner):
    return outer[0] <= inner[0] and inner[1] <= outer[1]


# ---------------------------------------------------------------------------
# Rounding (46), moments
# ---------------------------------------------------------------------------
def round_dec(x, d):
    if x == 0:
        return 0
    t = abs(x) * 10 ** d
    z = (2 * t.numerator + t.denominator) // (2 * t.denominator)
    return z if x > 0 else -z


def decide(lo, hi, d, k, st):
    zl, zh = round_dec(lo, d), round_dec(hi, d)
    if zl == zh:
        return zl, "endpoints"
    if zh - zl != 1:
        return None, "crosses two or more midpoints"
    t = F(2 * zl + 1, 2 * 10 ** d)
    if not (lo <= t <= hi):
        return None, "midpoint outside interval"
    nt = st.above(t)
    if st.is_root(t):
        return (round_dec(t, d), "exact midpoint zero") if nt == k else (None, "midpoint is a different zero")
    return (zh, "midpoint count") if nt >= k + 1 else (zl, "midpoint count")


def poch(z, k):
    r = F(1)
    for i in range(k):
        r *= z + i
    return r


def moments(al, be, rmax):
    return [sum(comb(r, i) * F(2) ** i * (-1) ** (r - i) * poch(be + 1, i) / poch(al + be + 2, i)
                for i in range(r + 1)) for r in range(rmax + 1)]


# ---------------------------------------------------------------------------
# Residual (40)-(42)
# ---------------------------------------------------------------------------
def bounds(a, b2, n):
    A = []
    for i in range(n):
        y = S * a[i]
        fl = y.numerator // y.denominator
        A.append((fl, fl if y.denominator == 1 else fl + 1))
    LU = []
    for i in range(1, n):
        num, den = b2[i - 1].numerator, b2[i - 1].denominator
        z, rem = divmod(S * S * num, den)
        L = isqrt(z)
        LU.append((L, L if rem == 0 and L * L == z else L + 1))
    return A, LU  # LU[i-1] bounds S*b_i


def vscale(iv, v):
    return (iv[0] * v, iv[1] * v) if v >= 0 else (iv[1] * v, iv[0] * v)


def residual(A, LU, M, V, n):
    E = []
    for i in range(n):
        r = vscale((A[i][0] - M, A[i][1] - M), V[i])
        if i >= 1:
            r = iadd(r, vscale(LU[i - 1], V[i - 1]))
        if i + 1 <= n - 1:
            r = iadd(r, vscale(LU[i], V[i + 1]))
        E.append(max(abs(r[0]), abs(r[1])))
    Sr = sum(e * e for e in E)
    Sv = sum(v * v for v in V)
    return Sr, Sv, F(isqrt(Sr) + 1, S * isqrt(Sv))


# ---------------------------------------------------------------------------
def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "formulation_witnesses.json.gz")
    t0 = time.perf_counter()
    raw_gz = open(path, "rb").read()
    wit_sha = hashlib.sha256(raw_gz).hexdigest()
    doc = json.loads(gzip.decompress(raw_gz).decode("utf-8"))

    counts = dict(cases=0, nodes=0, monic_identities=0, equal_parameter_31_vs_30=0,
                  residual_enclosures=0, residual_disjoint_ordered_cases=0,
                  reference_endpoint_counts=0, rounding_decisions_d30=0,
                  rounding_decisions_by_midpoint=0,
                  product_weight_enclosures=0, selected_weight_enclosures=0,
                  moment_inclusions=0, failures=0)
    mismatches = []
    failures = []

    def fail(msg):
        counts["failures"] += 1
        failures.append(msg)
        print("FAIL:", msg, flush=True)

    def same(label, mine, stored):
        if mine != stored:
            mismatches.append(label)
            print("MISMATCH:", label, flush=True)

    e_txt = doc["parameters"]["bracket_eps"]  # "1/10^k"
    eps = F(1, 10 ** int(e_txt.split("^")[1]))
    if eps > EPS_SPEC:
        fail("stored bracket eps exceeds 10^-90")

    largest_rho, max_width = F(0), F(0)
    largest_rho_case, bound54_active = None, 0
    expected = [(F(a_), F(b_), n) for (a_, b_) in PAIRS for n in ORDERS]
    got = [(fr(c["alpha"]), fr(c["beta"]), c["n"]) for c in doc["cases"]]
    if got != expected:
        fail("case grid differs from the specified 48 parameter-order cases")

    cases_by_key = {}
    ref_by_key = {}  # this replay's own reference weight intervals per case
    for c in doc["cases"]:
        al, be, n = fr(c["alpha"]), fr(c["beta"]), c["n"]
        s = al + be
        tag = f"({c['alpha']},{c['beta']}) n={n}"
        cases_by_key[(al, be, n)] = c
        counts["cases"] += 1
        counts["nodes"] += n
        a, b2 = coeffs(al, be, n)
        same(tag + " a", [fstr(v) for v in a], c["a"])
        same(tag + " b2", [fstr(v) for v in b2], c["b2"])
        if al == be:
            # (30) evaluated at alpha = beta must coincide with (31)
            a30 = [(be - al) / (s + 2) if k == 0 else (be * be - al * al) / ((2 * k + s) * (2 * k + s + 2))
                   for k in range(n)]
            b230 = [4 * (1 + al) * (1 + be) / ((s + 2) ** 2 * (s + 3)) if k == 1 else
                    4 * k * (k + al) * (k + be) * (k + s) / ((2 * k + s) ** 2 * (2 * k + s + 1) * (2 * k + s - 1))
                    for k in range(1, n + 1)]
            if a30 == a and b230 == b2:
                counts["equal_parameter_31_vs_30"] += 1
            else:
                fail(tag + " (31) vs (30)")
        # monic identity
        P = jacobi_binomial(al, be, n)
        q = monic_recurrence(a, b2, n)
        if len(P) == n + 1 and P[-1] != 0 and pscale(1 / P[-1], P) == q and len(q) == n + 1:
            counts["monic_identities"] += 1
        else:
            fail(tag + " monic identity")
        same(tag + " monic", [fstr(v) for v in q], c["monic_coefficients_ascending"])
        # brackets and endpoint counts
        br = [(fr(lo), fr(hi)) for lo, hi in c["brackets"]]
        if len(br) != n:
            fail(tag + " bracket count")
        st = Sturm(q)
        sc = []
        for k, (lo, hi) in enumerate(br):
            w = hi - lo
            max_width = max(max_width, w)
            if not (0 <= w <= eps and w <= EPS_SPEC):
                fail(f"{tag} bracket {k} width")
            if k + 1 < n and not (br[k + 1][1] < lo):
                fail(f"{tag} brackets {k},{k + 1} not disjoint/ordered")
            nh, nl = st.above(hi), st.at_least(lo)
            sc.append([nh, nl])
            counts["reference_endpoint_counts"] += (nh == k) + (nl == k + 1)
            if nh != k or nl != k + 1:
                fail(f"{tag} endpoint counts node {k}: {nh},{nl}")
        same(tag + " sturm counts", sc, c["sturm_counts"])
        # residual certificates
        A, LU = bounds(a, b2, n)
        same(tag + " A", [[str(x), str(y)] for x, y in A], c["A_bounds"])
        same(tag + " LU", [[str(x), str(y)] for x, y in LU], c["LU_bounds"])
        Ms = [int(m) for m in c["M"]]
        Vs = [[int(v) for v in Vk] for Vk in c["V"]]
        cen, rho, ivs, Svs = [], [], [], []
        for k in range(n):
            if len(Vs[k]) != n or Vs[k][0] != S:
                fail(f"{tag} vector {k} malformed (V_0 must equal S)")
            Sr, Sv, r = residual(A, LU, Ms[k], Vs[k], n)
            same(f"{tag} S_r {k}", str(Sr), c["S_r"][k])
            same(f"{tag} S_v {k}", str(Sv), c["S_v"][k])
            same(f"{tag} rho {k}", fstr(r), c["rho"][k])
            cc = F(Ms[k], S)
            cen.append(cc)
            rho.append(r)
            Svs.append(Sv)
            ivs.append((cc - r, cc + r))
            if r > largest_rho:
                largest_rho = r
                sa, sb = next((x, y) for x, y in PAIRS if F(x) == al and F(y) == be)
                largest_rho_case = f"(alpha,beta)=({sa},{sb}) n={n} k={k}"
            if inside(ivs[k], br[k]):
                counts["residual_enclosures"] += 1
            else:
                fail(f"{tag} bracket {k} not inside residual interval")
        if all(ivs[k + 1][1] < ivs[k][0] for k in range(n - 1)):
            counts["residual_disjoint_ordered_cases"] += 1
        else:
            fail(tag + " residual intervals not disjoint/ordered")
        # rounding d = 30
        for k in range(n):
            zr, mr = decide(ivs[k][0], ivs[k][1], D_ROUND, k, st)
            zb, mb = decide(br[k][0], br[k][1], D_ROUND, k, st)
            stored = c["rounding_d30"][k]
            same(f"{tag} rounding {k}", [None if zr is None else str(zr), mr, None if zb is None else str(zb), mb],
                 [stored["residual"], stored["residual_method"], stored["reference"], stored["reference_method"]])
            if zr is not None and zr == zb:
                counts["rounding_decisions_d30"] += 1
                counts["rounding_decisions_by_midpoint"] += (mr != "endpoints")
            else:
                fail(f"{tag} rounding node {k}")
        # reference weights by synthetic division (independent route)
        mom = moments(al, be, 2 * n - 1)
        same(tag + " moments", [fstr(v) for v in mom], c["moments"])
        dq = pderiv(q)
        ref = []
        for j in range(n):
            X = br[j]
            # q(x)/(x - xi_j) = sum_m c_m x^m, c_{n-1} = 1, c_{m-1} = q_m + xi_j c_m
            cf = [None] * n
            cf[n - 1] = (F(1), F(1))
            for m_ in range(n - 1, 0, -1):
                cf[m_ - 1] = iadd((q[m_], q[m_]), imul(X, cf[m_]))
            integ = (F(0), F(0))
            for r_ in range(n):
                integ = iadd(integ, iscale(mom[r_], cf[r_]))
            den = (F(0), F(0))
            for coef in reversed(dq):  # interval Horner for q'(xi_j)
                den = iadd(imul(den, X), (coef, coef))
            w = idiv(integ, den)
            ref.append(w)
            ref_by_key[(al, be, n)] = ref
            sw =(fr(c["reference_weights"][j][0]), fr(c["reference_weights"][j][1]))
            if max(w[0], sw[0]) > min(w[1], sw[1]):
                fail(f"{tag} replay and audit reference weights {j} do not intersect")
        # product enclosure (51)-(55)
        Kn = F(2 * n) + s + 1
        for v in b2:
            Kn *= v
        b54a = 2 * (al + 1) / (n * (n + s + 1))
        b54b = 2 * (be + 1) / (n * (n + s + 1))
        for j in range(n):
            om_lo, om_hi = 1 - cen[j] - rho[j], 1 - cen[j] + rho[j]
            op_lo, op_hi = 1 + cen[j] - rho[j], 1 + cen[j] + rho[j]
            if j == 0 and b54a > om_lo:
                om_lo = b54a
                bound54_active += 1
            if j == n - 1 and b54b > op_lo:
                op_lo = b54b
                bound54_active += 1
            Dlo, Dhi, ok = om_lo * op_lo, om_hi * op_hi, om_lo > 0 and op_lo > 0
            for i in range(n):
                if i != j:
                    g = abs(cen[j] - cen[i])
                    lo_, hi_ = g - rho[j] - rho[i], g + rho[j] + rho[i]
                    ok = ok and lo_ > 0
                    Dlo *= lo_ * lo_
                    Dhi *= hi_ * hi_
            stored = c["product_weights"][j]
            if not ok:
                fail(f"{tag} product denominator not positive {j}")
                continue
            enc = (Kn / Dhi, Kn / Dlo)
            same(f"{tag} product {j}", [fstr(enc[0]), fstr(enc[1])], stored)
            if inside(enc, ref[j]):
                counts["product_weight_enclosures"] += 1
            else:
                fail(f"{tag} product enclosure {j}")
        # selected enclosure (56)-(59)
        for k in range(n):
            delta = min([ivs[j][0] - cen[k] for j in range(k)] + [cen[k] - ivs[j][1] for j in range(k + 1, n)])
            same(f"{tag} delta {k}", fstr(delta), c["delta"][k])
            eta_lo, eta_hi = F(S, isqrt(Svs[k]) + 1), F(S, isqrt(Svs[k]))
            if not delta > rho[k]:
                fail(f"{tag} delta <= rho {k}")
                continue
            sig = rho[k] / delta
            if not sig < eta_lo:
                fail(f"{tag} sigma >= eta^- {k}")
                continue
            enc = ((eta_lo - sig) ** 2, (eta_hi + sig) ** 2 / (1 - sig * sig))
            same(f"{tag} selected {k}", [fstr(enc[0]), fstr(enc[1])], c["selected_weights"][k])
            if inside(enc, ref[k]):
                counts["selected_weight_enclosures"] += 1
            else:
                fail(f"{tag} selected enclosure {k}")
        # moments
        for r_ in range(2 * n):
            tot = (F(0), F(0))
            for j in range(n):
                tot = iadd(tot, imul(ref[j], ipow(br[j], r_)))
            if tot[0] <= mom[r_] <= tot[1]:
                counts["moment_inclusions"] += 1
            else:
                fail(f"{tag} moment {r_}")

    # exact examples
    ex_ok = True
    stored_ex = doc.get("exact_examples", {})
    P = jacobi_binomial(F(7, 10), F(-1, 2), 2)
    target = pscale(F(3, 200), pmul([F(-1), F(4)], [F(23), F(28)]))
    ex_ok &= (P == target)
    same("example eq47", P == target, stored_ex.get("eq47_binomial_factorization"))
    for (key, al, be, root, expect) in [("(7/10,-1/2) n=2", F(7, 10), F(-1, 2), F(1, 4), 3),
                                        ("(-1/2,7/10) n=2", F(-1, 2), F(7, 10), F(-1, 4), -3)]:
        a, b2 = coeffs(al, be, 2)
        q = monic_recurrence(a, b2, 2)
        st = Sturm(q)
        k = st.above(root)
        c = cases_by_key[(al, be, 2)]
        A, LU = bounds(a, b2, 2)
        _, _, r = residual(A, LU, int(c["M"][k]), [int(v) for v in c["V"][k]], 2)
        cc = F(int(c["M"][k]), S)
        z, how = decide(cc - r, cc + r, 1, k, st)
        ok = st.is_root(root) and round_dec(root, 1) == expect and z == expect and cc - r <= root <= cc + r
        ex_ok &= ok
        sx = stored_ex.get(key, {})
        same(f"example ({fstr(al)},{fstr(be)}) n=2",
             [fstr(root), k, st.is_root(root), f"{round_dec(root, 1)}/10", fstr(cc), fstr(r),
              [str(round_dec(cc - r, 1)), str(round_dec(cc + r, 1))],
              None if z is None else f"{z}/10", how, ok],
             [sx.get("zero"), sx.get("index"), sx.get("is_exact_zero"), sx.get("R1_direct"),
              sx.get("residual_center"), sx.get("residual_rho"), sx.get("residual_endpoint_R1"),
              sx.get("R1_decision"), sx.get("decision_method"), sx.get("ok")])
        print(f"  example ({fstr(al)},{fstr(be)}) n=2: zero {fstr(root)} index {k}, "
              f"R_1 endpoints {round_dec(cc - r, 1)}/10,{round_dec(cc + r, 1)}/10 -> {z}/10 by {how}: "
              f"{'ok' if ok else 'FAILED'}")
    al, be = F(0), F(6)
    a, b2 = coeffs(al, be, 2)
    q = monic_recurrence(a, b2, 2)
    st = Sturm(q)
    nodes = [F(13, 15), F(1, 3)]
    nodes_ok = all(st.is_root(t) for t in nodes) and st.above(nodes[0]) == 0 and st.above(nodes[1]) == 1
    wt = ppow([F(1), F(1)], 6)
    ws = []
    for j in range(2):
        o = nodes[1 - j]
        ell = [-o / (nodes[j] - o), 1 / (nodes[j] - o)]
        ws.append(pinteg(pmul(ell, wt), F(-1), F(1)))
    w_ok = ws == [F(100, 7), F(4)]
    ok = nodes_ok and w_ok
    # The exact nodes and weights must also lie inside the Sturm-verified
    # brackets and inside this replay's own reference weight intervals scaled
    # by mu0 (the same consistency check the audit makes).
    mu0 = pinteg(wt, F(-1), F(1))
    c = cases_by_key[(al, be, 2)]
    rw = ref_by_key[(al, be, 2)]
    in_br = all(fr(c["brackets"][j][0]) <= nodes[j] <= fr(c["brackets"][j][1]) for j in range(2))
    in_ref = all(rw[j][0] * mu0 <= ws[j] <= rw[j][1] * mu0 for j in range(2))
    ok = ok and mu0 == F(128, 7) and in_br and in_ref
    ex_ok &= ok
    sx = stored_ex.get("(0,6) n=2", {})
    same("example (0,6) n=2",
         [[fstr(t) for t in nodes], [fstr(w) for w in ws], fstr(mu0), nodes_ok, w_ok, in_br and in_ref, ok],
         [sx.get("nodes"), sx.get("weights"), sx.get("mu0"), sx.get("nodes_are_indexed_zeros"),
          sx.get("weights_by_direct_integration"), sx.get("inside_reference_brackets_and_weights"), sx.get("ok")])
    print(f"  example (0,6) n=2: nodes 13/15, 1/3; weights {fstr(ws[0])}, {fstr(ws[1])}; mu0 {fstr(mu0)}; "
          f"inside brackets and reference weights {in_br and in_ref}: {'ok' if ok else 'FAILED'}")
    if not ex_ok:
        fail("exact examples")
    if bool(ex_ok) != bool(doc.get("exact_examples_ok")):
        mismatches.append("exact_examples_ok")

    # stored summary values
    same("largest_rho", fstr(largest_rho), doc["largest_rho"])
    same("largest_rho_case", largest_rho_case, doc.get("largest_rho_case"))
    same("max_bracket_width", fstr(max_width), doc["max_bracket_width"])
    same("bound54_active", bound54_active, doc.get("bound54_active"))
    same("stored failure list", [], doc.get("failures"))
    stored_counts = doc["counts"]
    counts_match = all(stored_counts.get(k) == v for k, v in counts.items())

    # manifest (optional): verify SHA256SUMS next to the witness file
    manifest = os.path.join(os.path.dirname(os.path.abspath(path)), "SHA256SUMS")
    manifest_status = "absent"
    if os.path.exists(manifest):
        manifest_status = "ok"
        for line in open(manifest, encoding="utf-8"):
            if not line.strip():
                continue
            h, name = line.split(None, 1)
            name = name.strip().lstrip("*")
            fp = os.path.join(os.path.dirname(manifest), name)
            if not os.path.exists(fp) or hashlib.sha256(open(fp, "rb").read()).hexdigest() != h:
                manifest_status = "MISMATCH"
                fail(f"SHA256SUMS entry {name}")

    wall = time.perf_counter() - t0

    def sci(qv):
        if qv == 0:
            return "0"
        e = len(str(qv.numerator)) - len(str(qv.denominator))
        while qv / F(10) ** e >= 10:
            e += 1
        while qv / F(10) ** e < 1:
            e -= 1
        return f"{float(qv / F(10) ** e):.4f}e{e}"

    print()
    print("Supplement S1 witness replay (Python standard library only)")
    print(f"  witness file sha256                {wit_sha}")
    for k, v in counts.items():
        print(f"  {k:34s} {v}")
    print(f"  largest rho                        {sci(largest_rho)}  [{largest_rho_case}]")
    print(f"  max reference bracket width        {sci(max_width)}")
    print(f"  (54) bound active                  {bound54_active}")
    print(f"  exact examples                     {'ok' if ex_ok else 'FAILED'}")
    print(f"  stored-data mismatches             {len(mismatches)}")
    print(f"  counts match the audit             {counts_match}")
    print(f"  SHA256SUMS                         {manifest_status}")
    print(f"  wall time                          {wall:.2f} s")
    bad = counts["failures"] or mismatches or not counts_match
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
