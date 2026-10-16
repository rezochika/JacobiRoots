#!/usr/bin/env python3
"""Independent exact checker for Supplement S1 witnesses (formulation_witnesses.json.gz).

Written without reading audit_formulation.py or replay_formulation_witnesses.py.
Standard library only: fractions, gzip, json, math (isqrt), sys.

Usage: python -X utf8 -I check.py <path/to/formulation_witnesses.json.gz> [summary.json]
"""
import gzip
import json
import math
import sys
from fractions import Fraction as F

S = 2 ** 256
TEN200 = F(1, 10 ** 200)

RESULTS = []          # (name, passed, count, detail)
DETAILS = {}          # extra info


def record(name, passed, count, detail):
    RESULTS.append({"name": name, "passed": bool(passed), "count": int(count), "detail": detail})
    print(("PASS" if passed else "FAIL"), f"[{count}]", name, "-", detail)


# ---------------------------------------------------------------- helpers
def R(s):
    return F(s)


def parse_pow_expr(s):
    """Parse the metadata forms 'a/b^c' or 'b^c' (no eval)."""
    s = s.strip()
    if "/" in s:
        num, den = s.split("/", 1)
        return parse_pow_expr(num) / parse_pow_expr(den)
    if "^" in s:
        b, e = s.split("^", 1)
        return F(int(b)) ** int(e)
    return F(s)


def sci(q, digits=5):
    """Decimal scientific representation of a Fraction, `digits` significant digits (truncated)."""
    q = F(q)
    if q == 0:
        return "0"
    sign = "-" if q < 0 else ""
    a = abs(q)
    e = len(str(a.numerator)) - len(str(a.denominator))
    # adjust so that 10^e <= a < 10^(e+1)
    while a < F(10) ** e:
        e -= 1
    while a >= F(10) ** (e + 1):
        e += 1
    m = a / F(10) ** e * 10 ** (digits - 1)
    mi = m.numerator // m.denominator  # truncation
    s = str(mi)
    return f"{sign}{s[0]}.{s[1:]}e{e:+d}"


# polynomials: ascending coefficient lists of Fractions
def padd(p, q):
    n = max(len(p), len(q))
    r = [F(0)] * n
    for i, c in enumerate(p):
        r[i] += c
    for i, c in enumerate(q):
        r[i] += c
    return trim(r)


def pscale(p, s):
    return trim([c * s for c in p])


def pmul(p, q):
    if not p or not q:
        return []
    r = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            r[i + j] += a * b
    return trim(r)


def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def ppow(p, k):
    r = [F(1)]
    for _ in range(k):
        r = pmul(r, p)
    return r


def pderiv(p):
    return trim([i * p[i] for i in range(1, len(p))])


def prem(a, b):
    """Remainder of a divided by b (exact)."""
    a = list(a)
    db = len(b) - 1
    lb = b[-1]
    while len(a) - 1 >= db and a:
        coef = a[-1] / lb
        shift = len(a) - 1 - db
        for i in range(len(b)):
            a[shift + i] -= coef * b[i]
        a = trim(a)
        if not a:
            break
    return a


def peval(p, x):
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def to_int_poly(p):
    """Positive integer multiple of p (same signs everywhere)."""
    L = 1
    for c in p:
        L = L * c.denominator // math.gcd(L, c.denominator)
    return [int(c * L) for c in p]


def sign_int_poly_at(pi, x):
    """sign of integer polynomial at rational x = u/v, v > 0, via homogeneous evaluation."""
    u, v = x.numerator, x.denominator
    d = len(pi) - 1
    acc = 0
    for i, c in enumerate(pi):
        acc += c * u ** i * v ** (d - i)
    return (acc > 0) - (acc < 0)


def gbinom(z, k):
    """Generalized binomial C(z, k) for rational z, integer k >= 0."""
    if k < 0:
        return F(0)
    r = F(1)
    for i in range(k):
        r *= (z - i)
    return r / math.factorial(k)


def jacobi_binomial_sum(n, al, be):
    """P_n^(al,be)(x) = sum_m C(n+al, n-m) C(n+be, m) ((x-1)/2)^m ((x+1)/2)^(n-m)."""
    xm = [F(-1, 2), F(1, 2)]
    xp = [F(1, 2), F(1, 2)]
    P = []
    for m in range(n + 1):
        coef = gbinom(n + al, n - m) * gbinom(n + be, m)
        P = padd(P, pscale(pmul(ppow(xm, m), ppow(xp, n - m)), coef))
    return P


def poch(a, i):
    r = F(1)
    for j in range(i):
        r *= (a + j)
    return r


def moments_beta(al, be, rmax):
    """Normalized moments m_r = E[x^r], x = 2t - 1, t ~ Beta(be+1, al+1); E[t^i] = (be+1)_i/(al+be+2)_i."""
    Et = [poch(be + 1, i) / poch(al + be + 2, i) for i in range(rmax + 1)]
    out = []
    for r in range(rmax + 1):
        s = F(0)
        for i in range(r + 1):
            s += math.comb(r, i) * F(2) ** i * (-1) ** (r - i) * Et[i]
        out.append(s)
    return out


def moments_pearson(al, be, rmax):
    """Normalized moments from the Pearson relation (1-x^2) w' = ((be-al) - (al+be) x) w:
       (r + 2 + al + be) m_{r+1} = (be - al) m_r + r m_{r-1},  m_0 = 1."""
    m = [F(1)]
    for r in range(0, rmax):
        prev = m[r - 1] if r >= 1 else F(0)
        m.append(((be - al) * m[r] + r * prev) / (r + 2 + al + be))
    return m


def inner(p, q, mom):
    s = F(0)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            if b == 0:
                continue
            s += a * b * mom[i + j]
    return s


def stieltjes(mom, n):
    """Monic orthogonal polys pi_0..pi_n, recurrence a_0..a_{n-1}, beta_1..beta_n, norms h_0..h_n."""
    pis = [[F(1)]]
    h = [inner(pis[0], pis[0], mom)]
    a = []
    bet = []
    for k in range(n):
        xp = [F(0)] + pis[k]
        ak = inner(xp, pis[k], mom) / h[k]
        a.append(ak)
        nxt = padd(xp, pscale(pis[k], -ak))
        if k >= 1:
            bk = h[k] / h[k - 1]
            nxt = padd(nxt, pscale(pis[k - 1], -bk))
        pis.append(nxt)
        h.append(inner(nxt, nxt, mom))
    for k in range(1, n + 1):
        bet.append(h[k] / h[k - 1])
    return pis, a, bet, h


# interval arithmetic on Fractions
def imul(x, y):
    ps = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(ps), max(ps))


def iadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ipow(x, r):
    out = (F(1), F(1))
    for _ in range(r):
        out = imul(out, x)
    return out


def isq(x):
    lo, hi = x
    if lo >= 0:
        return (lo * lo, hi * hi)
    if hi <= 0:
        return (hi * hi, lo * lo)
    return (F(0), max(lo * lo, hi * hi))


def ihorner(p, X):
    acc = (p[-1], p[-1])
    for c in reversed(p[:-1]):
        acc = imul(acc, X)
        acc = (acc[0] + c, acc[1] + c)
    return acc


def contains(outer, inner_):
    return outer[0] <= inner_[0] and inner_[1] <= outer[1]


def round_half_away(q, d):
    """Integer N with N/10^d = q rounded to d places, half away from zero."""
    s = F(q) * 10 ** d
    a = abs(s)
    N = (2 * a.numerator + a.denominator) // (2 * a.denominator)  # floor(a + 1/2)
    return -N if s < 0 else N


def sqrt_enclosure(beta, T=2 ** 800):
    """Rational lo <= sqrt(beta) <= hi; exact when beta is a rational square."""
    p, q = beta.numerator, beta.denominator
    rp, rq = math.isqrt(p), math.isqrt(q)
    if rp * rp == p and rq * rq == q:
        v = F(rp, rq)
        return (v, v)
    x = beta * T * T
    fl = x.numerator // x.denominator
    s = math.isqrt(fl)
    return (F(s, T), F(s + 1, T))


# ---------------------------------------------------------------- Sturm
class Sturm:
    def __init__(self, P):
        seq = [P, pderiv(P)]
        while True:
            r = prem(seq[-2], seq[-1])
            if not r:
                break
            seq.append(pscale(r, -1))
        self.seq = seq
        self.squarefree = (len(seq[-1]) == 1)   # last nonzero remainder is a nonzero constant
        self.ints = [to_int_poly(p) for p in seq]

    @staticmethod
    def _var(signs):
        s = [x for x in signs if x != 0]
        return sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])

    def V(self, x):
        return self._var([sign_int_poly_at(pi, x) for pi in self.ints])

    def V_inf(self, plus=True):
        signs = []
        for p in self.seq:
            lc = p[-1]
            sg = (lc > 0) - (lc < 0)
            if not plus and (len(p) - 1) % 2 == 1:
                sg = -sg
            signs.append(sg)
        return self._var(signs)

    def N_above(self, x):
        """number of distinct zeros strictly greater than x."""
        return self.V(x) - self.V_inf(True)


# ---------------------------------------------------------------- main
def main():
    path = sys.argv[1]
    out_json = sys.argv[2] if len(sys.argv) > 2 else None
    with gzip.open(path, "rt", encoding="utf-8") as f:
        D = json.load(f)

    params = D["parameters"]
    cases = D["cases"]

    # ---------------- check 10: metadata (reported, plus the two claims of interest)
    DETAILS["parameters"] = params
    DETAILS["environment"] = D["environment"]
    DETAILS["counts_stored"] = D["counts"]
    print("parameters:", json.dumps(params))
    print("environment:", json.dumps(D["environment"]))
    print("counts (stored):", json.dumps(D["counts"]))
    print("failures (stored):", D["failures"], " exact_examples_ok:", D["exact_examples_ok"],
          " bound54_active:", D["bound54_active"])

    env_ok = (D["environment"].get("python") == "3.14.0"
              and D["environment"].get("python_full", "").startswith("3.14.0")
              and parse_pow_expr(params["bracket_eps"]) == TEN200 and parse_pow_expr(params["bracket_eps_spec_max"]) == F(1, 10**90) and parse_pow_expr(params["S"]) == S
              and params["B"] == 256 and params["S"] == "2^256" and params["d_round"] == 30)
    record("10. metadata: python 3.14.0, bracket_eps = 1/10^200, B = 256, S = 2^256, d_round = 30",
           env_ok, 1,
           f"python={D['environment'].get('python')!r}; python_full={D['environment'].get('python_full')!r}; "
           f"platform={D['environment'].get('platform')!r}; sympy={D['environment'].get('sympy')!r}; "
           f"mpmath={D['environment'].get('mpmath')!r} backend={D['environment'].get('mpmath_backend')!r}; "
           f"bracket_eps={params['bracket_eps']}; spec max={params['bracket_eps_spec_max']}; "
           f"mp_dps={params['mp_dps']}; d_round={params['d_round']}; B={params['B']}")

    # ---------------- check 1: grid
    orders = [2, 3, 5, 8]
    pairs_expected = [("0", "0"), ("-1/2", "-1/2"), ("1/2", "1/2"), ("3", "1"), ("0", "6"),
                      ("7/3", "-1/4"), ("-99/100", "1/2"), ("7/10", "-1/2"), ("-1/2", "7/10"),
                      ("-3/4", "-1/4"), ("1/3", "-1/3"), ("20", "0")]
    pe = [(R(a), R(b)) for a, b in pairs_expected]
    ps = [(R(a), R(b)) for a, b in params["pairs"]]
    keys = [(R(c["alpha"]), R(c["beta"]), int(c["n"])) for c in cases]
    expected_keys = {(a, b, n) for (a, b) in pe for n in orders}
    total_nodes = sum(int(c["n"]) for c in cases)
    per_case_lengths_ok = True
    for c in cases:
        n = int(c["n"])
        for fld in ("brackets", "M", "V", "rho", "rounding_d30", "reference_weights",
                    "product_weights", "selected_weights", "delta", "sturm_counts", "S_r", "S_v"):
            if len(c[fld]) != n:
                per_case_lengths_ok = False
        if len(c["moments"]) != 2 * n or len(c["monic_coefficients_ascending"]) != n + 1:
            per_case_lengths_ok = False
        for v in c["V"]:
            if len(v) != n:
                per_case_lengths_ok = False
    ok1 = (len(cases) == 48 and set(keys) == expected_keys and len(set(keys)) == 48
           and ps == pe and sorted(params["orders"]) == orders and total_nodes == 216
           and per_case_lengths_ok)
    record("1. grid: 48 cases = {2,3,5,8} x 12 pairs, 216 nodes", ok1, len(cases),
           f"cases={len(cases)}, distinct keys={len(set(keys))}, keys==expected grid: {set(keys)==expected_keys}, "
           f"stored pairs==README pairs: {ps==pe}, nodes={total_nodes}, per-case array lengths consistent: {per_case_lengths_ok}")

    # accumulators
    c2_ok = 0
    c3_width_ok = 0
    c3_sturm_ok = 0
    c3_stored_counts_ok = 0
    c3_order_ok = 0
    c3_sqfree = 0
    max_width = F(0)
    max_width_where = None
    degenerate = []
    c4_contain = 0
    c4_disjoint_cases = 0
    max_rho = F(-1)
    max_rho_where = None
    min_rho = None
    min_rho_where = None
    c5_dyadic = 0
    c5_V0 = 0
    c6_ref_endpoint_decided = 0
    c6_ref_match = 0
    c6_res_endpoint_decided = 0
    c6_res_match = 0
    c6_methods = {}
    c7_beta_vs_pearson = 0
    c7_stored_match = 0
    c7_orth_ok = 0
    c7_stieltjes_eq_binomial = 0
    c7_rule_stored = 0
    c7_rule_mine = 0
    c7_ab_stored_match = 0
    c8_prod = 0
    c8_sel = 0
    c8_mine_in_ref = 0
    c8_mine_inter_ref = 0
    c8_mine_in_prod = 0
    c8_mine_in_sel = 0
    x_bf_ok = 0
    x_delta_ok = 0
    x_delta_gt_rho = 0
    bf_ratio_min = None
    widths_ref_w = []
    widths_my_w = []
    fails = []

    for ci, c in enumerate(cases):
        al, be, n = R(c["alpha"]), R(c["beta"]), int(c["n"])
        tag = f"(alpha,beta)=({c['alpha']},{c['beta']}) n={n}"

        # ---- check 2: monic Jacobi from the explicit binomial sum
        P = jacobi_binomial_sum(n, al, be)
        lead = P[-1]
        Pm = [x / lead for x in P]
        stored_monic = [R(s) for s in c["monic_coefficients_ascending"]]
        if Pm == stored_monic:
            c2_ok += 1
        else:
            fails.append(f"2 {tag}: monic mismatch")

        # ---- moments (check 7, first part)
        mb = moments_beta(al, be, 2 * n)
        mp = moments_pearson(al, be, 2 * n)
        if mb == mp:
            c7_beta_vs_pearson += 1
        else:
            fails.append(f"7 {tag}: beta-ratio vs Pearson moments differ")
        stored_m = [R(s) for s in c["moments"]]
        for r in range(2 * n):
            if stored_m[r] == mb[r]:
                c7_stored_match += 1
            else:
                fails.append(f"7 {tag}: moment r={r} mismatch")
        # orthogonality of my P_n against x^k, k < n
        orth = all(sum(Pm[i] * mb[i + k] for i in range(n + 1)) == 0 for k in range(n))
        # and non-degenerate: <P_n, x^n> != 0
        orth = orth and sum(Pm[i] * mb[i + n] for i in range(n + 1)) != 0
        if orth:
            c7_orth_ok += 1
        else:
            fails.append(f"7 {tag}: P_n not orthogonal under the moments")
        pis, a_my, bet_my, h = stieltjes(mb, n)
        if pis[n] == Pm:
            c7_stieltjes_eq_binomial += 1
        else:
            fails.append(f"7 {tag}: Stieltjes pi_n != binomial monic P_n")
        if [R(s) for s in c["a"]] == a_my and [R(s) for s in c["b2"]] == bet_my:
            c7_ab_stored_match += 1
        else:
            fails.append(f"x {tag}: stored a/b2 != Stieltjes-from-moments coefficients")

        # ---- check 3: brackets
        st = Sturm(Pm)
        if st.squarefree and st.V_inf(False) - st.V_inf(True) == n:
            c3_sqfree += 1
        else:
            fails.append(f"3 {tag}: not squarefree / not n real zeros")
        br = [(R(lo), R(hi)) for lo, hi in c["brackets"]]
        for k, (lo, hi) in enumerate(br):
            w = hi - lo
            if 0 <= w <= TEN200:
                c3_width_ok += 1
            else:
                fails.append(f"3 {tag} k={k}: width {sci(w)}")
            if w > max_width:
                max_width, max_width_where = w, f"{tag} k={k}"
            if lo == hi:
                degenerate.append(f"{tag} k={k} zero={lo}")
            n_hi = st.N_above(hi)
            p_lo_zero = (peval(Pm, lo) == 0)
            n_lo = st.N_above(lo) + (1 if p_lo_zero else 0)
            okk = (n_hi == k and n_lo == k + 1)
            if lo == hi:
                okk = okk and p_lo_zero
            if okk:
                c3_sturm_ok += 1
            else:
                fails.append(f"3 {tag} k={k}: Sturm counts {n_hi},{n_lo}")
            if list(c["sturm_counts"][k]) == [n_hi, n_lo]:
                c3_stored_counts_ok += 1
            else:
                fails.append(f"3 {tag} k={k}: stored sturm_counts {c['sturm_counts'][k]} vs mine {[n_hi, n_lo]}")
        if all(br[k + 1][1] < br[k][0] for k in range(n - 1)):
            c3_order_ok += 1
        else:
            fails.append(f"3 {tag}: brackets not strictly decreasing")

        # ---- check 4/5: residual intervals
        cs = []
        rhos = [R(s) for s in c["rho"]]
        for k in range(n):
            M = int(c["M"][k])
            cc = F(M, S)
            cs.append(cc)
            den = cc.denominator
            if den & (den - 1) == 0 and S % den == 0 and str(M) == c["M"][k].strip():
                c5_dyadic += 1
            else:
                fails.append(f"5 {tag} k={k}: center not dyadic/2^256")
            if int(c["V"][k][0]) == S:
                c5_V0 += 1
            rho = rhos[k]
            if rho > max_rho:
                max_rho, max_rho_where = rho, f"(alpha,beta)=({c['alpha']},{c['beta']}) n={n} k={k}"
            if min_rho is None or rho < min_rho:
                min_rho, min_rho_where = rho, f"{tag} k={k}"
            lo, hi = br[k]
            if rho > 0 and cc - rho <= lo and hi <= cc + rho:
                c4_contain += 1
            else:
                fails.append(f"4 {tag} k={k}: bracket not inside [c-rho, c+rho]")
        if all(cs[k] - rhos[k] > cs[k + 1] + rhos[k + 1] for k in range(n - 1)):
            c4_disjoint_cases += 1
        else:
            fails.append(f"4 {tag}: residual intervals overlap or misordered")

        # ---- extra: independent residual (Bauer-Fike / Weyl) bound with my own recurrence coefficients
        # J: diag a_0..a_{n-1}, off-diag b_i = sqrt(beta_i), i = 1..n-1 (from moments, not from (30)).
        benc = [None] + [sqrt_enclosure(bet_my[i - 1]) for i in range(1, n)]
        for k in range(n):
            V = [F(int(s)) for s in c["V"][k]]
            cc = cs[k]
            R2 = F(0)
            for i in range(n):
                ri = (a_my[i] * V[i] - cc * V[i], a_my[i] * V[i] - cc * V[i])
                if i >= 1:
                    ri = iadd(ri, imul(benc[i], (V[i - 1], V[i - 1])))
                if i + 1 <= n - 1:
                    ri = iadd(ri, imul(benc[i + 1], (V[i + 1], V[i + 1])))
                m = max(abs(ri[0]), abs(ri[1]))
                R2 += m * m
            Vn2 = sum(v * v for v in V)
            rho = rhos[k]
            if rho * rho * Vn2 >= R2:
                x_bf_ok += 1
            else:
                fails.append(f"x {tag} k={k}: stored rho smaller than my residual bound")
            if R2 > 0:
                ratio2 = rho * rho * Vn2 / R2
                if bf_ratio_min is None or ratio2 < bf_ratio_min[0]:
                    bf_ratio_min = (ratio2, f"{tag} k={k}")
        # extra: delta = distance from c_k to nearest other residual interval
        for k in range(n):
            dk = min(abs(cs[k] - cs[j]) - rhos[j] for j in range(n) if j != k) if n > 1 else None
            if dk == R(c["delta"][k]):
                x_delta_ok += 1
            if R(c["delta"][k]) > rhos[k]:
                x_delta_gt_rho += 1

        # ---- check 6: rounding at d = 30
        d = 30
        for k in range(n):
            lo, hi = br[k]
            rl, rh = round_half_away(lo, d), round_half_away(hi, d)
            rec = c["rounding_d30"][k]
            c6_methods[(rec["residual_method"], rec["reference_method"])] = \
                c6_methods.get((rec["residual_method"], rec["reference_method"]), 0) + 1
            if rl == rh:
                c6_ref_endpoint_decided += 1
                if int(rec["reference"]) == rl:
                    c6_ref_match += 1
                else:
                    fails.append(f"6 {tag} k={k}: reference rounding mismatch")
            else:
                fails.append(f"6 {tag} k={k}: bracket endpoints round differently")
            ql, qh = round_half_away(cs[k] - rhos[k], d), round_half_away(cs[k] + rhos[k], d)
            if ql == qh:
                c6_res_endpoint_decided += 1
                if int(rec["residual"]) == ql and ql == rl:
                    c6_res_match += 1
                else:
                    fails.append(f"6 {tag} k={k}: residual rounding mismatch")

        # ---- check 7 (interval rule) and 8 (weights)
        Wst = [(R(a), R(b)) for a, b in c["reference_weights"]]
        Wpr = [(R(a), R(b)) for a, b in c["product_weights"]]
        Wse = [(R(a), R(b)) for a, b in c["selected_weights"]]
        # my own Christoffel-function enclosure: w_j/mu0 = 1 / sum_{k<n} pi_k(xi_j)^2 / h_k (h_0 = 1)
        Wmy = []
        for j in range(n):
            X = br[j]
            ssum = (F(0), F(0))
            for k in range(n):
                v = isq(ihorner(pis[k], X)) if len(pis[k]) > 1 else (F(1), F(1))
                ssum = iadd(ssum, (v[0] / h[k], v[1] / h[k]))
            Wmy.append((1 / ssum[1], 1 / ssum[0]))
        for j in range(n):
            widths_ref_w.append(Wst[j][1] - Wst[j][0])
            widths_my_w.append(Wmy[j][1] - Wmy[j][0])
            if contains(Wpr[j], Wst[j]):
                c8_prod += 1
            else:
                fails.append(f"8 {tag} j={j}: reference weight not in product enclosure")
            if contains(Wse[j], Wst[j]):
                c8_sel += 1
            else:
                fails.append(f"8 {tag} j={j}: reference weight not in selected enclosure")
            if contains(Wst[j], Wmy[j]):
                c8_mine_in_ref += 1
            if max(Wst[j][0], Wmy[j][0]) <= min(Wst[j][1], Wmy[j][1]):
                c8_mine_inter_ref += 1
            else:
                fails.append(f"8 {tag} j={j}: my weight enclosure disjoint from stored reference")
            if contains(Wpr[j], Wmy[j]):
                c8_mine_in_prod += 1
            if contains(Wse[j], Wmy[j]):
                c8_mine_in_sel += 1
        for r in range(2 * n):
            acc = (F(0), F(0))
            acc2 = (F(0), F(0))
            for j in range(n):
                xr = ipow(br[j], r)
                acc = iadd(acc, imul(Wst[j], xr))
                acc2 = iadd(acc2, imul(Wmy[j], xr))
            if acc[0] <= mb[r] <= acc[1]:
                c7_rule_stored += 1
            else:
                fails.append(f"7 {tag} r={r}: stored-weight interval rule misses m_r")
            if acc2[0] <= mb[r] <= acc2[1]:
                c7_rule_mine += 1

    N = 216
    record("2. monic P_n from explicit binomial sum equals stored monic coefficients", c2_ok == 48, c2_ok,
           f"{c2_ok}/48 exact coefficient-list equality")
    record("3a. bracket width hi - lo <= 1/10^200", c3_width_ok == N, c3_width_ok,
           f"{c3_width_ok}/216; exact max width = {max_width} (= {sci(max_width, 6)}) at {max_width_where}; "
           f"equals stored max_bracket_width: {max_width == R(D['max_bracket_width'])}; "
           f"max width <= 1e-200: {max_width <= TEN200}; degenerate (lo == hi): {len(degenerate)}")
    record("3b. each bracket holds exactly the k-th largest zero (own Sturm sequence, exact)",
           c3_sturm_ok == N and c3_sqfree == 48, c3_sturm_ok,
           f"{c3_sturm_ok}/216 brackets with N(hi)=k and N(lo)+[P(lo)=0]=k+1 (degenerate: P(lo)=0); "
           f"{c3_sqfree}/48 P_n squarefree with n real zeros; stored sturm_counts equal mine: {c3_stored_counts_ok}/216")
    record("3c. brackets strictly decreasing (index 0 largest)", c3_order_ok == 48, c3_order_ok,
           f"{c3_order_ok}/48 cases with hi_(k+1) < lo_k")
    record("4a. reference bracket inside [c - rho, c + rho], c = M/2^256", c4_contain == N, c4_contain,
           f"{c4_contain}/216")
    record("4b. residual intervals pairwise disjoint and ordered within each case", c4_disjoint_cases == 48,
           c4_disjoint_cases, f"{c4_disjoint_cases}/48 cases with c_k - rho_k > c_(k+1) + rho_(k+1)")
    record("4c. largest rho", max_rho == R(D["largest_rho"]) and max_rho_where == D["largest_rho_case"], 216,
           f"largest rho = {sci(max_rho, 6)} at {max_rho_where}; exact = {max_rho}; "
           f"equals stored largest_rho: {max_rho == R(D['largest_rho'])}; stored case string {D['largest_rho_case']!r}; "
           f"smallest rho = {sci(min_rho, 4)} at {min_rho_where}")
    record("5. centers dyadic with denominator dividing 2^256 (M integer); V_0 = 2^256",
           c5_dyadic == N and c5_V0 == N, c5_dyadic, f"dyadic {c5_dyadic}/216; V[k][0] == 2^256 for {c5_V0}/216")
    record("6. rounding at d=30 (half away from zero) decided by bracket endpoints, matches stored",
           c6_ref_endpoint_decided == N and c6_ref_match == N and c6_res_endpoint_decided == N and c6_res_match == N,
           c6_ref_match,
           f"reference bracket endpoints agree: {c6_ref_endpoint_decided}/216, equal stored 'reference': {c6_ref_match}/216; "
           f"residual [c-rho,c+rho] endpoints agree: {c6_res_endpoint_decided}/216, equal stored 'residual' and reference: "
           f"{c6_res_match}/216; stored methods: { {f'{a}/{b}': v for (a, b), v in c6_methods.items()} }")
    record("7a. normalized moments (beta ratio) == Pearson recurrence == stored (r = 0..2n-1)",
           c7_stored_match == 432 and c7_beta_vs_pearson == 48, c7_stored_match,
           f"stored moments equal mine: {c7_stored_match}/432; beta-ratio == Pearson: {c7_beta_vs_pearson}/48 cases")
    record("7b. my P_n orthogonal to x^k (k<n) under the moments; Stieltjes pi_n == binomial P_n",
           c7_orth_ok == 48 and c7_stieltjes_eq_binomial == 48, c7_orth_ok,
           f"orthogonal: {c7_orth_ok}/48; Stieltjes-from-moments pi_n equals binomial monic P_n: {c7_stieltjes_eq_binomial}/48")
    record("7c. interval rule sum_j W_j X_j^r with stored reference weights encloses m_r",
           c7_rule_stored == 432, c7_rule_stored,
           f"stored weights: {c7_rule_stored}/432; with my Christoffel weights: {c7_rule_mine}/432")
    record("8. stored reference weights inside product (51) and selected (58) enclosures",
           c8_prod == N and c8_sel == N, c8_prod + c8_sel,
           f"product: {c8_prod}/216; selected: {c8_sel}/216; my independent Christoffel enclosure: "
           f"inside stored reference {c8_mine_in_ref}/216, intersects it {c8_mine_inter_ref}/216, "
           f"inside product {c8_mine_in_prod}/216, inside selected {c8_mine_in_sel}/216; "
           f"max stored ref-weight width {sci(max(widths_ref_w), 4)}, max my width {sci(max(widths_my_w), 4)}")
    record("x1. stored a, b2 equal recurrence coefficients from my moments (Stieltjes)",
           c7_ab_stored_match == 48, c7_ab_stored_match, f"{c7_ab_stored_match}/48")
    if bf_ratio_min is not None:
        r2 = bf_ratio_min[0] * 10 ** 12
        ratio_txt = sci(F(math.isqrt(r2.numerator // r2.denominator), 10 ** 6), 6) + " at " + bf_ratio_min[1]
    else:
        ratio_txt = "n/a"
    record("x2. stored rho >= ||J V - c V|| / ||V|| (own J from moments, rigorous sqrt enclosures)",
           x_bf_ok == N, x_bf_ok,
           f"{x_bf_ok}/216; min over nonzero residuals of rho / (my residual bound) = {ratio_txt}")
    record("x3. stored delta = min_j (|c_k - c_j| - rho_j); delta > rho", x_delta_ok == N and x_delta_gt_rho == N,
           x_delta_ok, f"delta matches my definition {x_delta_ok}/216; delta > rho {x_delta_gt_rho}/216")

    # ---------------- check 9: exact examples
    ex = D["exact_examples"]
    ex_ok = True
    exd = []

    def find_case(a, b, n):
        for c in cases:
            if R(c["alpha"]) == R(a) and R(c["beta"]) == R(b) and int(c["n"]) == n:
                return c
        return None

    # eq (47): P_2^(7/10,-1/2) = (3/200)(4x-1)(28x+23)
    P47 = jacobi_binomial_sum(2, F(7, 10), F(-1, 2))
    f47 = pscale(pmul([F(-1), F(4)], [F(23), F(28)]), F(3, 200))
    ok47 = (P47 == f47)
    exd.append(f"eq47 factorization exact: {ok47} (stored {ex['eq47_binomial_factorization']})")
    ex_ok &= ok47 and ex["eq47_binomial_factorization"] is True

    for (a, b, z, idx, key) in [("7/10", "-1/2", F(1, 4), 0, "(7/10,-1/2) n=2"),
                                ("-1/2", "7/10", F(-1, 4), 1, "(-1/2,7/10) n=2")]:
        c = find_case(a, b, 2)
        P = jacobi_binomial_sum(2, R(a), R(b))
        Pm = [x / P[-1] for x in P]
        st = Sturm(Pm)
        is_zero = peval(Pm, z) == 0
        index = st.N_above(z)
        r1 = round_half_away(z, 1)
        lo, hi = R(c["brackets"][idx][0]), R(c["brackets"][idx][1])
        in_br = lo <= z <= hi
        cc = F(int(c["M"][idx]), S)
        rho = R(c["rho"][idx])
        e_lo, e_hi = round_half_away(cc - rho, 1), round_half_away(cc + rho, 1)
        midpoint = F(2 * min(e_lo, e_hi) + 1, 20)  # midpoint between e_lo/10 and e_hi/10
        crossed = (cc - rho < midpoint < cc + rho)
        e = ex[key]
        okx = (is_zero and index == idx and F(r1, 10) == R(e["R1_direct"]) and F(r1, 10) == R(e["R1_decision"])
               and R(e["zero"]) == z and e["index"] == idx and e["is_exact_zero"] is True
               and cc == R(e["residual_center"]) == z and rho == R(e["residual_rho"])
               and [str(e_lo), str(e_hi)] == e["residual_endpoint_R1"] and e_lo != e_hi
               and crossed and midpoint == z and in_br and e["ok"] is True)
        exd.append(f"{key}: P(z)=0 {is_zero}, index {index} (expect {idx}), round_1({z}) = {F(r1, 10)} "
                   f"(stored direct {e['R1_direct']}, decision {e['R1_decision']}), residual center {cc} == stored "
                   f"{e['residual_center']}, residual endpoints round to {e_lo},{e_hi} (stored {e['residual_endpoint_R1']}), "
                   f"midpoint {midpoint} crossed {crossed}, z in bracket {in_br}, method stored {e['decision_method']!r}: ok={okx}")
        ex_ok &= okx

    # (0,6) n = 2
    c = find_case("0", "6", 2)
    P = jacobi_binomial_sum(2, F(0), F(6))
    Pm = [x / P[-1] for x in P]
    # quadratic x^2 + p x + q: roots (-p +- sqrt(p^2 - 4q))/2
    p_, q_ = Pm[1], Pm[0]
    disc = p_ * p_ - 4 * q_
    sd = sqrt_enclosure(disc)
    rational_roots = sd[0] == sd[1]
    r0 = (-p_ + sd[0]) / 2
    r1_ = (-p_ - sd[0]) / 2
    roots_ok = rational_roots and r0 == F(13, 15) and r1_ == F(1, 3) and peval(Pm, r0) == 0 and peval(Pm, r1_) == 0

    def integ_poly_weight6(poly):
        # integral_{-1}^{1} poly(x) (1+x)^6 dx
        prod = pmul(poly, ppow([F(1), F(1)], 6))
        s = F(0)
        for k, cf in enumerate(prod):
            s += cf * (F(2, k + 1) if k % 2 == 0 else F(0))
        return s

    l0 = pscale([-r1_, F(1)], 1 / (r0 - r1_))
    l1 = pscale([-r0, F(1)], 1 / (r1_ - r0))
    w0, w1 = integ_poly_weight6(l0), integ_poly_weight6(l1)
    mu0 = integ_poly_weight6([F(1)])
    # Gauss exactness check of the 2-point rule for degrees 0..3
    gauss_exact = all(integ_poly_weight6([F(0)] * r + [F(1)]) == w0 * r0 ** r + w1 * r1_ ** r for r in range(4))
    e = ex["(0,6) n=2"]
    br = [(R(lo), R(hi)) for lo, hi in c["brackets"]]
    Wst = [(R(lo), R(hi)) for lo, hi in c["reference_weights"]]
    in_br = br[0][0] <= r0 <= br[0][1] and br[1][0] <= r1_ <= br[1][1]
    in_w = Wst[0][0] * mu0 <= w0 <= Wst[0][1] * mu0 and Wst[1][0] * mu0 <= w1 <= Wst[1][1] * mu0
    ok06 = (roots_ok and w0 == F(100, 7) and w1 == F(4) and mu0 == F(128, 7) and gauss_exact and in_br and in_w
            and [R(s) for s in e["nodes"]] == [r0, r1_] and [R(s) for s in e["weights"]] == [w0, w1]
            and R(e["mu0"]) == mu0 and e["ok"] is True)
    exd.append(f"(0,6) n=2: monic P_2 = x^2 + ({p_})x + ({q_}); disc={disc} rational sqrt {rational_roots}; "
               f"zeros {r0}, {r1_}; weights by integrating Lagrange cardinals against (1+x)^6: {w0}, {w1}; mu0 = {mu0}; "
               f"2-point rule exact for x^0..x^3: {gauss_exact}; zeros in stored brackets {in_br}; "
               f"weights in stored ref intervals x mu0 {in_w}: ok={ok06}")
    ex_ok &= ok06
    record("9. exact examples", ex_ok and D["exact_examples_ok"] is True, 3, " | ".join(exd))

    DETAILS["degenerate_brackets"] = degenerate
    DETAILS["largest_rho_exact"] = str(max_rho)
    DETAILS["largest_rho_decimal"] = sci(max_rho, 6)
    DETAILS["largest_rho_case"] = max_rho_where
    DETAILS["max_bracket_width_exact"] = str(max_width)
    DETAILS["max_bracket_width_decimal"] = sci(max_width, 6)
    DETAILS["max_bracket_width_where"] = max_width_where
    DETAILS["fails"] = fails
    print("degenerate brackets:", degenerate)
    print("failures:", len(fails))
    for f_ in fails[:50]:
        print("  ", f_)
    allpass = all(r["passed"] for r in RESULTS)
    print("ALL PASS" if allpass else "SOME CHECKS FAILED")
    if out_json:
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({"results": RESULTS, "details": DETAILS, "all_pass": allpass}, f, indent=1, default=str)
    return 0 if allpass else 1


if __name__ == "__main__":
    sys.exit(main())
