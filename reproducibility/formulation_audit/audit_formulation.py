#!/usr/bin/env python3
"""Supplement S1: independent small-order formulation audit.

This script re-implements, from the formulas printed in the article only,
the certificate formulation for Gauss-Jacobi nodes and weights:

  (30)/(31)  monic Jacobi-matrix coefficients a_k, b_k^2
  (32)       monic determinant recurrence q_i
  (37)/(38)  dyadic center c = trunc(S x)/S and eigenvector recurrence p_i
  (40)-(42)  integer coefficient bounds, residual row, residual radius rho
  (46)       node rounding at d decimal places (half away from zero)
  (51)-(55)  product weight enclosure (normalized by mu0)
  (56)-(59)  selected-eigenvector weight enclosure (normalized by mu0)

It does not read or import any JacobiRoots source, test or reproducibility
code.  References are independent: P_n^(alpha,beta) from its finite
generalized-binomial expansion, exact real-root isolation by SymPy,
exact Sturm counts, cardinal-polynomial integration against exact moments.

Run:  python -X utf8 -P audit_formulation.py [output_dir]
Writes formulation_witnesses.json.gz (exact rationals as "p/q" strings)
and exits non-zero if any check fails.
"""

import gzip
import io
import json
import math
import os
import platform
import sys
import time
from fractions import Fraction as F

import mpmath
import sympy
from sympy import Poly, Rational, Symbol

# ----------------------------------------------------------------------------
# Fixed audit parameters
# ----------------------------------------------------------------------------
ORDERS = [2, 3, 5, 8]
PAIRS = [
    ("0", "0"), ("-1/2", "-1/2"), ("1/2", "1/2"), ("3", "1"), ("0", "6"),
    ("7/3", "-1/4"), ("-99/100", "1/2"), ("7/10", "-1/2"), ("-1/2", "7/10"),
    ("-3/4", "-1/4"), ("1/3", "-1/3"), ("20", "0"),
]
B = 256
S = 1 << B
# Reference bracket width.  The specification requires eps <= 10^-90.  We use
# 10^-200: with B = 256 a residual radius can be as small as about
# 1/(S * isqrt(S_v)) ~ 2^-513 (exactly zero residual row, e.g. the rational zero
# 1/2 of P_5^(1/2,1/2) with rational b_i = 1/2), so the selected-weight enclosure
# can be ~1e-155 wide.  A reference interval must be narrower than the
# enclosure it is tested against; at eps = 10^-90 two such references are
# wider than their (valid) enclosures and the containment test cannot pass.
EPS = F(1, 10 ** 200)
EPS_SPEC = F(1, 10 ** 90)
D_ROUND = 30
MP_DPS = 100

X = Symbol("x")


def fstr(q):
    q = F(q)
    return f"{q.numerator}/{q.denominator}"


def to_frac(r):
    r = Rational(r)
    return F(int(r.p), int(r.q))


def to_rat(q):
    q = F(q)
    return Rational(q.numerator, q.denominator)


# ----------------------------------------------------------------------------
# Coefficients (30) and (31)
# ----------------------------------------------------------------------------
def coeffs_30(al, be, n):
    """Return a[0..n-1] and b2[1..n] (b2[0] unused) from (30)."""
    s = al + be
    a = []
    for k in range(n):
        if k == 0:
            a.append((be - al) / (s + 2))
        else:
            a.append((be * be - al * al) / ((2 * k + s) * (2 * k + s + 2)))
    b2 = [None]
    for k in range(1, n + 1):
        if k == 1:
            b2.append(4 * (1 + al) * (1 + be) / ((s + 2) ** 2 * (s + 3)))
        else:
            b2.append(4 * k * (k + al) * (k + be) * (k + s)
                      / ((2 * k + s) ** 2 * (2 * k + s + 1) * (2 * k + s - 1)))
    return a, b2


def coeffs_31(aa, n):
    a = [F(0)] * n
    b2 = [None]
    for k in range(1, n + 1):
        if k == 1:
            b2.append(1 / (2 * aa + 3))
        else:
            b2.append(F(k) * (k + 2 * aa) / ((2 * k + 2 * aa - 1) * (2 * k + 2 * aa + 1)))
    return a, b2


def coeffs(al, be, n):
    if al == be:
        return coeffs_31(al, n)
    return coeffs_30(al, be, n)


# ----------------------------------------------------------------------------
# Polynomials (SymPy, exact QQ)
# ----------------------------------------------------------------------------
def gbinom(z, k):
    """Generalized binomial coefficient C(z, k) for rational z, integer k >= 0."""
    num = Rational(1)
    for i in range(k):
        num *= (z - i)
    return num / sympy.factorial(k)


def jacobi_binomial(al, be, n):
    """P_n^(al,be) from the finite generalized-binomial expansion (DLMF 18.5.8):
    P_n(x) = sum_s C(n+al, n-s) C(n+be, s) ((x-1)/2)^s ((x+1)/2)^(n-s)."""
    A, Bt = to_rat(al), to_rat(be)
    expr = 0
    for s_ in range(n + 1):
        expr += gbinom(n + A, n - s_) * gbinom(n + Bt, s_) \
            * ((X - 1) / 2) ** s_ * ((X + 1) / 2) ** (n - s_)
    return Poly(sympy.expand(expr), X, domain="QQ")


def monic_recurrence(a, b2, n):
    """q_n from (32)."""
    q_prev = Poly(1, X, domain="QQ")
    q = Poly(X - to_rat(a[0]), X, domain="QQ")
    for i in range(2, n + 1):
        q, q_prev = (Poly(X - to_rat(a[i - 1]), X, domain="QQ") * q
                     - to_rat(b2[i - 1]) * q_prev), q
    return q


# ----------------------------------------------------------------------------
# Sturm counts (SymPy Sturm sequence, exact rational evaluation)
# ----------------------------------------------------------------------------
class Sturm:
    def __init__(self, poly):
        # sympy.sturm starts from the monic square-free part of poly, so a
        # nonzero constant at the end of the sequence does not by itself show
        # that poly is square-free.  Check gcd(poly, poly') = 1 directly and
        # require the sequence to start from a positive multiple of poly.
        if sympy.gcd(poly, poly.diff(X)).degree() != 0:
            raise ValueError("polynomial is not square-free")
        self.seq = sympy.sturm(poly)
        s0 = self.seq[0]
        if not ((s0 * poly.LC() - poly * s0.LC()).is_zero and s0.LC() * poly.LC() > 0):
            raise ValueError("Sturm sequence does not start from a positive multiple of poly")
        last = self.seq[-1]
        if last.degree() != 0 or last.is_zero:
            raise ValueError("Sturm sequence does not end in a nonzero constant")
        self.var_inf = self._var([p.LC() for p in self.seq])
        self.poly = poly

    @staticmethod
    def _var(vals):
        signs = [1 if v > 0 else -1 for v in vals if v != 0]
        return sum(1 for i in range(1, len(signs)) if signs[i] != signs[i - 1])

    def above(self, t):
        """Number of real zeros strictly greater than t (zeros are skipped in
        the sign sequence; valid for a square-free polynomial)."""
        t = to_rat(t)
        return self._var([p.eval(t) for p in self.seq]) - self.var_inf

    def is_root(self, t):
        return self.poly.eval(to_rat(t)) == 0

    def at_least(self, t):
        """Number of real zeros >= t."""
        return self.above(t) + (1 if self.is_root(t) else 0)


# ----------------------------------------------------------------------------
# Exact rational interval arithmetic
# ----------------------------------------------------------------------------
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
        raise ZeroDivisionError("interval divisor contains zero")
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


def contains(outer, inner):
    return outer[0] <= inner[0] and inner[1] <= outer[1]


# ----------------------------------------------------------------------------
# Moments and rounding
# ----------------------------------------------------------------------------
def poch(z, k):
    r = F(1)
    for i in range(k):
        r *= (z + i)
    return r


def normalized_moments(al, be, rmax):
    m = []
    for r in range(rmax + 1):
        tot = F(0)
        for i in range(r + 1):
            tot += math.comb(r, i) * F(2) ** i * (-1) ** (r - i) \
                * poch(be + 1, i) / poch(al + be + 2, i)
        m.append(tot)
    return m


def round_dec(x, d):
    """Integer z with R_d(x) = z / 10^d, formula (46)."""
    x = F(x)
    if x == 0:
        return 0
    t = abs(x) * 10 ** d
    z = (2 * t.numerator + t.denominator) // (2 * t.denominator)
    return z if x > 0 else -z


def decide_rounding(lo, hi, d, k, sturm):
    """Rounding decision for the k-th zero known to lie in [lo, hi].
    Returns (z, method) or (None, reason)."""
    zl, zh = round_dec(lo, d), round_dec(hi, d)
    if zl == zh:
        return zl, "endpoints"
    if zh - zl != 1:
        return None, "crosses two or more midpoints"
    t = F(2 * zl + 1, 2 * 10 ** d)  # the single crossed midpoint
    if not (lo <= t <= hi):
        return None, "midpoint outside interval"
    nt = sturm.above(t)
    if sturm.is_root(t):
        if nt != k:
            return None, "midpoint is a different zero"
        return round_dec(t, d), "exact midpoint zero"
    if nt >= k + 1:
        return zh, "midpoint count"
    return zl, "midpoint count"


# ----------------------------------------------------------------------------
# Untrusted candidates (mpmath, 100 digits)
# ----------------------------------------------------------------------------
def mp_of(q):
    q = F(q)
    return mpmath.mpf(q.numerator) / q.denominator


def trunc_scaled(y):
    z = mpmath.ldexp(y, B)
    return int(mpmath.floor(z)) if z >= 0 else int(mpmath.ceil(z))


def candidates(a, b2, n):
    with mpmath.workdps(MP_DPS):
        am = [mp_of(a[i]) for i in range(n)]
        bm = [None] + [mpmath.sqrt(mp_of(b2[i])) for i in range(1, n + 1)]
        J = mpmath.matrix(n, n)
        for i in range(n):
            J[i, i] = am[i]
            if i + 1 < n:
                J[i, i + 1] = bm[i + 1]
                J[i + 1, i] = bm[i + 1]
        E, _ = mpmath.eigsy(J)
        xs = sorted([E[i] for i in range(n)], reverse=True)
        # Two Newton steps on R_n/R_n' from (33); untrusted polishing only.
        b2m = [None] + [mp_of(b2[i]) for i in range(1, n + 1)]
        out = []
        for x0 in xs:
            xv = x0
            for _ in range(2):
                R0, R1 = mpmath.mpf(1), 2 * (xv - am[0])
                D0, D1 = mpmath.mpf(0), mpmath.mpf(2)
                for i in range(2, n + 1):
                    R2 = 2 * (xv - am[i - 1]) * R1 - 4 * b2m[i - 1] * R0
                    D2 = 2 * R1 + 2 * (xv - am[i - 1]) * D1 - 4 * b2m[i - 1] * D0
                    R0, R1, D0, D1 = R1, R2, D1, D2
                if D1 != 0:
                    xv = xv - R1 / D1
            out.append(xv)
        Ms, Vs = [], []
        for xv in out:
            M = trunc_scaled(xv)
            c = mpmath.ldexp(mpmath.mpf(M), -B)  # exact at 100 digits
            p = [mpmath.mpf(1)]
            pm1 = mpmath.mpf(0)
            for i in range(n - 1):  # (38)
                bi = bm[i] if i > 0 else mpmath.mpf(0)
                nxt = ((c - am[i]) * p[i] - bi * pm1) / bm[i + 1]
                pm1 = p[i]
                p.append(nxt)
            Ms.append(M)
            Vs.append([trunc_scaled(pi) for pi in p])
    return Ms, Vs


# ----------------------------------------------------------------------------
# Residual certificate (40)-(42)
# ----------------------------------------------------------------------------
def coefficient_bounds(a, b2, n):
    A = []
    for i in range(n):
        y = S * a[i]
        A.append((math.floor(y), math.ceil(y)))
    LU = [None]
    for i in range(1, n):
        num, den = b2[i].numerator, b2[i].denominator
        zq, zr = divmod(S * S * num, den)
        L = math.isqrt(zq)
        U = L if (zr == 0 and L * L == zq) else L + 1
        LU.append((L, U))
    return A, LU


def ivscale(iv, v):
    return (iv[0] * v, iv[1] * v) if v >= 0 else (iv[1] * v, iv[0] * v)


def residual(A, LU, M, V, n):
    rows = []
    for i in range(n):
        r = ivscale((A[i][0] - M, A[i][1] - M), V[i])
        if i >= 1:
            r = iadd(r, ivscale(LU[i], V[i - 1]))
        if i + 1 <= n - 1:
            r = iadd(r, ivscale(LU[i + 1], V[i + 1]))
        rows.append(r)
    E = [max(abs(r[0]), abs(r[1])) for r in rows]
    Sr = sum(e * e for e in E)
    Sv = sum(v * v for v in V)
    rho = F(math.isqrt(Sr) + 1, S * math.isqrt(Sv))
    return rows, Sr, Sv, rho


# ----------------------------------------------------------------------------
# Main audit
# ----------------------------------------------------------------------------
def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    t_start = time.perf_counter()
    counts = dict(cases=0, nodes=0, monic_identities=0, equal_parameter_31_vs_30=0,
                  residual_enclosures=0, residual_disjoint_ordered_cases=0,
                  reference_endpoint_counts=0, rounding_decisions_d30=0,
                  rounding_decisions_by_midpoint=0,
                  product_weight_enclosures=0, selected_weight_enclosures=0,
                  moment_inclusions=0, failures=0)
    failures = []
    stats = dict(largest_rho=F(0), largest_rho_case=None, max_bracket_width=F(0),
                 bound54_active=0)

    def fail(msg):
        counts["failures"] += 1
        failures.append(msg)
        print("FAIL:", msg, flush=True)

    cases_out = []
    for (sa, sb) in PAIRS:
        al, be = F(sa), F(sb)
        s = al + be
        for n in ORDERS:
            tag = f"(alpha,beta)=({sa},{sb}) n={n}"
            counts["cases"] += 1
            counts["nodes"] += n
            a, b2 = coeffs(al, be, n)
            if al == be:
                a30, b230 = coeffs_30(al, be, n)
                if a30 == a and b230[1:] == b2[1:]:
                    counts["equal_parameter_31_vs_30"] += 1
                else:
                    fail(f"{tag}: (31) differs from (30)")
            # --- monic identity -------------------------------------------
            P = jacobi_binomial(al, be, n)
            if P.degree() != n or P.LC() == 0:
                fail(f"{tag}: binomial expansion has wrong degree")
            Pm = P.monic()
            q = monic_recurrence(a, b2, n)
            if Pm.all_coeffs() == q.all_coeffs() and q.degree() == n:
                counts["monic_identities"] += 1
            else:
                fail(f"{tag}: monic identity")
            mono = [to_frac(cf) for cf in reversed(q.all_coeffs())]  # ascending
            # --- reference brackets ---------------------------------------
            iv = q.intervals(eps=to_rat(EPS))
            if len(iv) != n or any(mult != 1 for (_, mult) in iv):
                fail(f"{tag}: root isolation returned {len(iv)} intervals")
            br = [(to_frac(lo), to_frac(hi)) for ((lo, hi), _) in iv]
            br.sort(key=lambda t: t[0], reverse=True)  # index 0 = largest zero
            for k in range(n):
                w = br[k][1] - br[k][0]
                if w < 0 or w > EPS or w > EPS_SPEC:
                    fail(f"{tag}: bracket {k} width {float(w)}")
                stats["max_bracket_width"] = max(stats["max_bracket_width"], w)
                if k + 1 < n and not (br[k + 1][1] < br[k][0]):
                    fail(f"{tag}: brackets {k},{k+1} not disjoint/ordered")
            # --- reference endpoint counts --------------------------------
            st = Sturm(q)
            sturm_counts = []
            for k in range(n):
                lo, hi = br[k]
                n_hi = st.above(hi)       # zeros strictly above hi
                n_lo = st.at_least(lo)    # zeros at or above lo
                sturm_counts.append([n_hi, n_lo])
                if n_hi == k:
                    counts["reference_endpoint_counts"] += 1
                else:
                    fail(f"{tag}: count above upper endpoint of bracket {k} is {n_hi}")
                if n_lo == k + 1:
                    counts["reference_endpoint_counts"] += 1
                else:
                    fail(f"{tag}: count at/above lower endpoint of bracket {k} is {n_lo}")
            # --- residual certificates ------------------------------------
            Ms, Vs = candidates(a, b2, n)
            A, LU = coefficient_bounds(a, b2, n)
            centers, rhos, ivs, Srs, Svs = [], [], [], [], []
            for k in range(n):
                if Vs[k][0] != S:
                    fail(f"{tag}: V_0 != S for node {k}")
                rows, Sr, Sv, rho = residual(A, LU, Ms[k], Vs[k], n)
                c = F(Ms[k], S)
                centers.append(c)
                rhos.append(rho)
                Srs.append(Sr)
                Svs.append(Sv)
                I = (c - rho, c + rho)
                ivs.append(I)
                if rho > stats["largest_rho"]:
                    stats["largest_rho"] = rho
                    stats["largest_rho_case"] = f"{tag} k={k}"
                if contains(I, br[k]):
                    counts["residual_enclosures"] += 1
                else:
                    fail(f"{tag}: bracket {k} not in residual interval")
            if all(ivs[k + 1][1] < ivs[k][0] for k in range(n - 1)):
                counts["residual_disjoint_ordered_cases"] += 1
            else:
                fail(f"{tag}: residual intervals not disjoint/ordered")
            # --- node rounding d = 30 -------------------------------------
            rounding = []
            for k in range(n):
                zr, mr = decide_rounding(ivs[k][0], ivs[k][1], D_ROUND, k, st)
                zb, mb = decide_rounding(br[k][0], br[k][1], D_ROUND, k, st)
                rounding.append({"residual": None if zr is None else str(zr),
                                 "residual_method": mr,
                                 "reference": None if zb is None else str(zb),
                                 "reference_method": mb})
                if zr is not None and zb is not None and zr == zb:
                    counts["rounding_decisions_d30"] += 1
                    if mr != "endpoints":
                        counts["rounding_decisions_by_midpoint"] += 1
                else:
                    fail(f"{tag}: rounding node {k}: residual {zr} ({mr}) vs reference {zb} ({mb})")
            # --- normalized weights: reference ----------------------------
            mom = normalized_moments(al, be, 2 * n - 1)
            ref_w = []
            for j in range(n):
                poly = [(F(1), F(1))]  # ascending interval coefficients
                den = (F(1), F(1))
                for i in range(n):
                    if i == j:
                        continue
                    new = [(F(0), F(0))] * (len(poly) + 1)
                    for m_, cf in enumerate(poly):
                        new[m_ + 1] = iadd(new[m_ + 1], cf)
                        new[m_] = isub(new[m_], imul(br[i], cf))
                    poly = new
                    den = imul(den, isub(br[j], br[i]))
                integ = (F(0), F(0))
                for r_, cf in enumerate(poly):
                    integ = iadd(integ, iscale(mom[r_], cf))
                ref_w.append(idiv(integ, den))
            # --- product enclosure (51)-(55), normalized -------------------
            Kn = F(2 * n) + s + 1
            for i in range(1, n + 1):
                Kn *= b2[i]
            b54_hi = 2 * (al + 1) / (n * (n + s + 1))
            b54_lo = 2 * (be + 1) / (n * (n + s + 1))
            prod_w = []
            for j in range(n):
                om_lo = 1 - centers[j] - rhos[j]
                om_hi = 1 - centers[j] + rhos[j]
                op_lo = 1 + centers[j] - rhos[j]
                op_hi = 1 + centers[j] + rhos[j]
                if j == 0 and b54_hi > om_lo:
                    om_lo = b54_hi
                    stats["bound54_active"] += 1
                if j == n - 1 and b54_lo > op_lo:
                    op_lo = b54_lo
                    stats["bound54_active"] += 1
                Dlo, Dhi = om_lo * op_lo, om_hi * op_hi
                ok = om_lo > 0 and op_lo > 0
                for i in range(n):
                    if i == j:
                        continue
                    g = abs(centers[j] - centers[i])
                    glo, ghi = g - rhos[j] - rhos[i], g + rhos[j] + rhos[i]
                    ok = ok and glo > 0
                    Dlo *= glo * glo
                    Dhi *= ghi * ghi
                if not ok:
                    fail(f"{tag}: product denominator lower bound not positive, node {j}")
                    prod_w.append(None)
                    continue
                encl = (Kn / Dhi, Kn / Dlo)
                prod_w.append(encl)
                if contains(encl, ref_w[j]):
                    counts["product_weight_enclosures"] += 1
                else:
                    fail(f"{tag}: product enclosure misses reference weight {j}")
            # --- selected-eigenvector enclosure (56)-(59), normalized ------
            sel_w, deltas = [], []
            for k in range(n):
                cands = []
                for j in range(n):
                    if j < k:
                        cands.append(ivs[j][0] - centers[k])
                    elif j > k:
                        cands.append(centers[k] - ivs[j][1])
                delta = min(cands)
                deltas.append(delta)
                rho = rhos[k]
                Sv = Svs[k]
                eta_lo = F(S, math.isqrt(Sv) + 1)
                eta_hi = F(S, math.isqrt(Sv))
                if not (delta > rho):
                    fail(f"{tag}: gap delta <= rho at node {k}")
                    sel_w.append(None)
                    continue
                sig = rho / delta
                if not (sig < eta_lo):
                    fail(f"{tag}: sigma >= eta^- at node {k}")
                    sel_w.append(None)
                    continue
                encl = ((eta_lo - sig) ** 2, (eta_hi + sig) ** 2 / (1 - sig * sig))
                sel_w.append(encl)
                if contains(encl, ref_w[k]):
                    counts["selected_weight_enclosures"] += 1
                else:
                    fail(f"{tag}: selected enclosure misses reference weight {k}")
            # --- moments ---------------------------------------------------
            for r_ in range(2 * n):
                tot = (F(0), F(0))
                for j in range(n):
                    tot = iadd(tot, imul(ref_w[j], ipow(br[j], r_)))
                if tot[0] <= mom[r_] <= tot[1]:
                    counts["moment_inclusions"] += 1
                else:
                    fail(f"{tag}: moment {r_} not enclosed")
            # --- witness record -------------------------------------------
            cases_out.append({
                "alpha": fstr(al), "beta": fstr(be), "n": n,
                "a": [fstr(v) for v in a],
                "b2": [fstr(v) for v in b2[1:]],
                "monic_coefficients_ascending": [fstr(v) for v in mono],
                "brackets": [[fstr(lo), fstr(hi)] for (lo, hi) in br],
                "sturm_counts": sturm_counts,
                "M": [str(m) for m in Ms],
                "V": [[str(v) for v in Vk] for Vk in Vs],
                "A_bounds": [[str(x0), str(x1)] for (x0, x1) in A],
                "LU_bounds": [[str(x0), str(x1)] for (x0, x1) in LU[1:]],
                "S_r": [str(v) for v in Srs],
                "S_v": [str(v) for v in Svs],
                "rho": [fstr(v) for v in rhos],
                "rounding_d30": rounding,
                "moments": [fstr(v) for v in mom],
                "reference_weights": [[fstr(w[0]), fstr(w[1])] for w in ref_w],
                "product_weights": [None if w is None else [fstr(w[0]), fstr(w[1])] for w in prod_w],
                "delta": [fstr(v) for v in deltas],
                "selected_weights": [None if w is None else [fstr(w[0]), fstr(w[1])] for w in sel_w],
            })
            print(f"done {tag}", flush=True)

    # ------------------------------------------------------------------------
    # Exact examples
    # ------------------------------------------------------------------------
    examples = {}
    ex_ok = True
    # (47): P_2^(7/10,-1/2) = 3/200 (4x-1)(28x+23); zero 1/4 -> 0.3 (d = 1)
    P = jacobi_binomial(F(7, 10), F(-1, 2), 2)
    target = Poly(Rational(3, 200) * (4 * X - 1) * (28 * X + 23), X, domain="QQ")
    eq47 = (P == target)
    ex_ok &= eq47
    for (sa, sb, root, expect) in [("7/10", "-1/2", F(1, 4), 3), ("-1/2", "7/10", F(-1, 4), -3)]:
        al, be = F(sa), F(sb)
        a, b2 = coeffs(al, be, 2)
        q = monic_recurrence(a, b2, 2)
        st = Sturm(q)
        is_root = st.is_root(root)
        k = st.above(root)
        direct = round_dec(root, 1)
        # Residual interval at B = 256 around this zero, then decision at d = 1.
        Ms, Vs = candidates(a, b2, 2)
        A, LU = coefficient_bounds(a, b2, 2)
        _, _, _, rho = residual(A, LU, Ms[k], Vs[k], 2)
        c = F(Ms[k], S)
        zr, mr = decide_rounding(c - rho, c + rho, 1, k, st)
        ok = is_root and direct == expect and zr == expect and (c - rho <= root <= c + rho)
        ex_ok &= ok
        examples[f"({sa},{sb}) n=2"] = {
            "zero": fstr(root), "index": k, "is_exact_zero": is_root,
            "R1_direct": f"{direct}/10", "residual_center": fstr(c), "residual_rho": fstr(rho),
            "residual_endpoint_R1": [str(round_dec(c - rho, 1)), str(round_dec(c + rho, 1))],
            "R1_decision": None if zr is None else f"{zr}/10", "decision_method": mr, "ok": ok}
    examples["eq47_binomial_factorization"] = eq47
    # (0,6), n = 2: nodes (13/15, 1/3), unnormalized weights (100/7, 4) by direct integration.
    al, be, n = F(0), F(6), 2
    a, b2 = coeffs(al, be, n)
    q = monic_recurrence(a, b2, n)
    nodes = [F(13, 15), F(1, 3)]
    st = Sturm(q)
    nodes_ok = all(st.is_root(t) for t in nodes) and st.above(nodes[0]) == 0 and st.above(nodes[1]) == 1
    weights = []
    for j in range(2):
        other = nodes[1 - j]
        ell = Poly((X - to_rat(other)) / (to_rat(nodes[j]) - to_rat(other)), X, domain="QQ")
        integrand = ell * Poly((1 + X) ** 6, X, domain="QQ")
        weights.append(to_frac(integrand.integrate().eval(1) - integrand.integrate().eval(-1)))
    w_ok = weights == [F(100, 7), F(4)]
    mu0 = to_frac(Poly((1 + X) ** 6, X, domain="QQ").integrate().eval(1)
                  - Poly((1 + X) ** 6, X, domain="QQ").integrate().eval(-1))
    # consistency with the audited reference weight intervals for this case
    case = next(c for c in cases_out if c["alpha"] == "0/1" and c["beta"] == "6/1" and c["n"] == 2)
    in_ref = all(F(case["reference_weights"][j][0]) * mu0 <= weights[j] <= F(case["reference_weights"][j][1]) * mu0
                 for j in range(2))
    in_br = all(F(case["brackets"][j][0]) <= nodes[j] <= F(case["brackets"][j][1]) for j in range(2))
    ok = nodes_ok and w_ok and in_ref and in_br
    ex_ok &= ok
    examples["(0,6) n=2"] = {"nodes": [fstr(t) for t in nodes], "weights": [fstr(w) for w in weights],
                             "mu0": fstr(mu0), "nodes_are_indexed_zeros": nodes_ok,
                             "weights_by_direct_integration": w_ok,
                             "inside_reference_brackets_and_weights": in_ref and in_br, "ok": ok}
    if not ex_ok:
        fail("exact examples")

    wall = time.perf_counter() - t_start
    env = {
        "python": sys.version.split()[0], "python_full": sys.version,
        "platform": platform.platform(), "sympy": sympy.__version__,
        "mpmath": mpmath.__version__, "mpmath_backend": mpmath.libmp.BACKEND,
    }
    doc = {
        "format": "JacobiRoots S1 formulation witnesses",
        "format_version": 1,
        "rational_encoding": "strings p/q in lowest terms; integers as decimal strings",
        "index_convention": "index 0 is the largest zero",
        "parameters": {"B": B, "S": "2^256", "bracket_eps": "1/10^200", "bracket_eps_spec_max": "1/10^90", "d_round": D_ROUND,
                       "mp_dps": MP_DPS, "orders": ORDERS,
                       "pairs": [[a_, b_] for (a_, b_) in PAIRS]},
        "environment": env,
        "counts": counts,
        "largest_rho": fstr(stats["largest_rho"]),
        "largest_rho_case": stats["largest_rho_case"],
        "max_bracket_width": fstr(stats["max_bracket_width"]),
        "bound54_active": stats["bound54_active"],
        "exact_examples": examples,
        "exact_examples_ok": ex_ok,
        "failures": failures,
        "cases": cases_out,
    }
    raw = json.dumps(doc, indent=1, sort_keys=False).encode("utf-8")
    path = os.path.join(outdir, "formulation_witnesses.json.gz")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="formulation_witnesses.json", mode="wb", fileobj=buf, mtime=0) as gz:
        gz.write(raw)
    with open(path, "wb") as fh:
        fh.write(buf.getvalue())

    def sci(q):
        if q == 0:
            return "0"
        e = math.floor(math.log10(q.numerator) - math.log10(q.denominator))
        mant = q / F(10) ** e
        return f"{float(mant):.4f}e{e}"

    print()
    print("Supplement S1 formulation audit")
    print(f"  Python {env['python']}, SymPy {env['sympy']}, mpmath {env['mpmath']} ({env['mpmath_backend']})")
    for k_, v_ in counts.items():
        print(f"  {k_:34s} {v_}")
    print(f"  largest rho                        {sci(stats['largest_rho'])}  [{stats['largest_rho_case']}]")
    print(f"  max reference bracket width        {sci(stats['max_bracket_width'])}")
    print(f"  (54) bound active                  {stats['bound54_active']}")
    print(f"  exact examples                     {'ok' if ex_ok else 'FAILED'}")
    print(f"  wall time                          {wall:.2f} s")
    print(f"  witnesses                          {path}")
    return 1 if counts["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
